from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from shared.database.oracle_connection import sanitize_error_message
from shared.database.oracle_messages import friendly_oracle_message
from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from student_client.constants import (
    APP_ACTION_COMMAND_EXEC,
    APP_ACTION_POLLING,
    APP_MODULE,
    PROC_MARK_EXECUTED,
    PROC_MARK_FAILED,
    PROC_POLL,
)

logger = get_logger(__name__)

CommandHandler = Callable[["ClaimedCommand"], None]
CommandStatusCallback = Callable[[str, bool], None]

# CommandHandler implementations must complete the UI transition before returning
# so sp_mark_command_executed runs only after a successful state change.


@dataclass(frozen=True)
class ClaimedCommand:
    """Command row after atomic PENDING -> RECEIVED claim by Oracle poll procedure."""

    command_id: int
    target_client: str
    command_type: str
    command_status: str
    created_at: Any


class CommandPollingService:
    """
    Operational command executor — Oracle procedures own lifecycle authority.

    Flow per command: poll (claim) -> execute locally -> EXECUTED | FAILED.
    """

    def __init__(
        self,
        query_executor: QueryExecutor,
        *,
        on_lock: CommandHandler,
        on_unlock: CommandHandler,
        on_status: CommandStatusCallback | None = None,
    ) -> None:
        self._executor = query_executor
        self._on_lock = on_lock
        self._on_unlock = on_unlock
        self._on_status = on_status
        self._processing_lock = threading.Lock()
        self._processing_ids: set[int] = set()

    def claim_commands(self) -> list[ClaimedCommand]:
        """Atomically claim pending commands via sp_poll_client_commands."""
        self._executor.set_application_info(APP_MODULE, APP_ACTION_POLLING)
        rows = self._executor.fetch_ref_cursor_procedure(PROC_POLL, [])
        logger.info("Rows from poll: %s", rows)
        claimed: list[ClaimedCommand] = []
        for row in rows:
            if row[0] is None:
                continue
            command = ClaimedCommand(
                command_id=int(row[0]),
                target_client=str(row[1]),
                command_type=str(row[2]),
                command_status=str(row[3]),
                created_at=row[4],
            )
            if command.command_status != "RECEIVED":
                logger.warning(
                    "Skipping command %s with unexpected status %s after poll",
                    command.command_id,
                    command.command_status,
                )
                continue
            claimed.append(command)
        if claimed:
            logger.info(
                "Claimed %s command(s) for execution: %s",
                len(claimed),
                [c.command_id for c in claimed],
            )
        return claimed

    def process_cycle(self) -> int:
        logger.info("Polling cycle triggered")
        """Poll (claim) and execute commands; returns successfully finalized count."""
        try:
            commands = self.claim_commands()
            logger.info("Processing commands: %s", commands)
        except OracleQueryError as exc:
            logger.warning("Command poll/claim failed: %s", exc)
            self._notify_status(str(exc), False)
            return 0

        completed = 0
        for command in commands:
            if self._is_processing(command.command_id):
                logger.info(
                    "Command %s already processing locally; skip duplicate execution",
                    command.command_id,
                )
                continue
            if self._process_command(command):
                completed += 1
        return completed

    def _process_command(self, command: ClaimedCommand) -> bool:
        command_id = command.command_id
        self._mark_processing(command_id)
        try:
            self._executor.set_application_info(APP_MODULE, APP_ACTION_COMMAND_EXEC)
            logger.info(
                "Executing command id=%s type=%s (status=%s)",
                command_id,
                command.command_type,
                command.command_status,
            )
            self._execute_command(command)
            self._executor.call_procedure(PROC_MARK_EXECUTED, [command_id])
            logger.info("Command id=%s marked EXECUTED", command_id)
            self._notify_status(
                f"Command {command.command_type} completed (id={command_id}).",
                True,
            )
            return True
        except OracleQueryError as exc:
            self._finalize_failed(command_id, str(exc))
            return False
        except Exception as exc:
            safe_error = sanitize_error_message(str(exc))
            logger.exception(
                "Command execution failed: id=%s type=%s",
                command_id,
                command.command_type,
            )
            self._finalize_failed(command_id, safe_error)
            return False
        finally:
            self._unmark_processing(command_id)

    def _finalize_failed(self, command_id: int, raw_error: str) -> None:
        friendly = friendly_oracle_message(raw_error)
        try:
            self._executor.call_procedure(
                PROC_MARK_FAILED,
                [command_id, friendly[:4000]],
            )
            logger.warning("Command id=%s marked FAILED: %s", command_id, friendly)
            self._notify_status(
                f"Command failed (id={command_id}): {friendly}",
                False,
            )
        except OracleQueryError as mark_exc:
            logger.error(
                "Unable to mark command %s as FAILED: %s",
                command_id,
                mark_exc,
            )
            self._notify_status(str(mark_exc), False)

    def _execute_command(self, command: ClaimedCommand) -> None:
        command_type = command.command_type.upper()
        if command_type == "LOCK":
            self._on_lock(command)
        elif command_type == "UNLOCK":
            self._on_unlock(command)
        elif command_type in ("START_SESSION", "END_SESSION"):
            logger.info("Session command acknowledged: %s", command_type)
        else:
            raise ValueError(f"Unsupported command type: {command_type}")

    def _is_processing(self, command_id: int) -> bool:
        with self._processing_lock:
            return command_id in self._processing_ids

    def _mark_processing(self, command_id: int) -> None:
        with self._processing_lock:
            self._processing_ids.add(command_id)

    def _unmark_processing(self, command_id: int) -> None:
        with self._processing_lock:
            self._processing_ids.discard(command_id)

    def clear_processing_state(self) -> None:
        """Reset in-memory guards after reconnect or logout."""
        with self._processing_lock:
            self._processing_ids.clear()

    def _notify_status(self, message: str, success: bool) -> None:
        if self._on_status is not None:
            self._on_status(message, success)
