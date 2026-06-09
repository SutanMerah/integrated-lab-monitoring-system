"""Lock violation monitoring service for detecting student behavior during locked sessions."""
from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger

logger = get_logger(__name__)

PROC_LOG_VIOLATION = "lab_core.sp_log_lock_violation"


class ViolationMonitoringService:
    """Records lock screen violations to database and activity logs."""

    def __init__(
        self,
        query_executor: QueryExecutor,
        *,
        on_violation: Callable[[str, str], None] | None = None,
    ) -> None:
        self._executor = query_executor
        self._on_violation = on_violation
        self._lock = threading.Lock()
        self._current_command_id: int | None = None
        self._violation_count = 0

    def set_lock_context(self, command_id: int | None) -> None:
        """Set the command context for violation logging."""
        with self._lock:
            self._current_command_id = command_id
            self._violation_count = 0

    def clear_lock_context(self) -> None:
        """Clear lock context when unlocked."""
        with self._lock:
            self._current_command_id = None
            self._violation_count = 0

    def log_violation(
        self,
        client_id: str,
        violation_type: str,
        description: str | None = None,
        severity: str = "WARNING",
    ) -> bool:
        """
        Log a violation to database and notify callback.
        
        Returns True if successful, False otherwise.
        """
        with self._lock:
            command_id = self._current_command_id
            self._violation_count += 1
            count = self._violation_count

        try:
            self._executor.call_procedure(
                PROC_LOG_VIOLATION,
                [
                    client_id,
                    command_id,
                    violation_type,
                    description,
                    severity,
                ],
            )
            logger.warning(
                "Lock violation logged: type=%s severity=%s count=%d client=%s",
                violation_type,
                severity,
                count,
                client_id,
            )
            
            if self._on_violation:
                self._on_violation(violation_type, description or violation_type)
            
            return True
        except OracleQueryError as exc:
            logger.error("Failed to log lock violation: %s", exc)
            return False
        except Exception as exc:
            logger.exception("Unexpected error logging violation")
            return False

    def get_violation_count(self) -> int:
        """Get current violation count for this lock session."""
        with self._lock:
            return self._violation_count
