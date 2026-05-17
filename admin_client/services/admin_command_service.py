from __future__ import annotations

from shared.database.oracle_messages import friendly_oracle_message
from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from admin_client.constants import (
    COMMAND_LOCK,
    COMMAND_UNLOCK,
    PROC_ENQUEUE_COMMAND,
    VIEW_COMMAND_SUMMARY,
)

logger = get_logger(__name__)


class DuplicateCommandError(Exception):
    """Raised when a pending LOCK/UNLOCK already exists for the target client."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.friendly_message = message


class AdminCommandService:
    """Enqueue LOCK/UNLOCK commands through Oracle stored procedures."""

    def __init__(self, query_executor: QueryExecutor) -> None:
        self._executor = query_executor

    def enqueue_lock(self, target_client: str) -> int:
        return self._enqueue(target_client, COMMAND_LOCK)

    def enqueue_unlock(self, target_client: str) -> int:
        return self._enqueue(target_client, COMMAND_UNLOCK)

    def _enqueue(self, target_client: str, command_type: str) -> int:
        target = target_client.strip().upper()
        if not target:
            raise ValueError("Target client is required.")

        self._assert_no_duplicate_pending(target, command_type)

        try:
            command_id = self._executor.call_procedure_with_out_number(
                PROC_ENQUEUE_COMMAND,
                [target, command_type],
            )
        except OracleQueryError as exc:
            friendly = friendly_oracle_message(str(exc))
            if "ORA-20020" in str(exc) or "already exists" in friendly.lower():
                raise DuplicateCommandError(friendly) from exc
            logger.error(
                "Failed to enqueue %s for %s: %s",
                command_type,
                target,
                friendly,
            )
            raise

        if command_id is None:
            raise RuntimeError("Enqueue procedure did not return command_id.")

        logger.info(
            "Admin command created: type=%s target=%s command_id=%s (PENDING)",
            command_type,
            target,
            command_id,
        )
        return command_id

    def _assert_no_duplicate_pending(self, target_client: str, command_type: str) -> None:
        if command_type not in (COMMAND_LOCK, COMMAND_UNLOCK):
            return

        row = self._executor.fetch_one(
            f"""
            SELECT COUNT(*)
              FROM {VIEW_COMMAND_SUMMARY}
             WHERE target_client = :target
               AND command_type = :ctype
               AND command_status IN ('PENDING', 'RECEIVED')
            """,
            {"target": target_client, "ctype": command_type},
        )
        count = int(row[0]) if row else 0
        if count > 0:
            raise DuplicateCommandError(
                f"A pending {command_type} command already exists for {target_client}."
            )
