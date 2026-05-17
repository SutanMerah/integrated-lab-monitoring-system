from __future__ import annotations

import socket

from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from student_client.constants import APP_ACTION_HEARTBEAT, APP_MODULE, PROC_HEARTBEAT, PROC_REGISTER

logger = get_logger(__name__)


def _local_ip_address() -> str | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return None


class HeartbeatService:
    """Updates lab_client_status via Oracle stored procedures."""

    def __init__(self, query_executor: QueryExecutor) -> None:
        self._executor = query_executor
        self._registered = False

    def reset_session_state(self) -> None:
        """Clear local state after disconnect or reconnect."""
        self._registered = False

    def send_heartbeat(self) -> None:
        self._executor.set_application_info(APP_MODULE, APP_ACTION_HEARTBEAT)
        ip_address = _local_ip_address()

        if not self._registered:
            self._executor.call_procedure(PROC_REGISTER, [None, ip_address])
            self._registered = True
            logger.debug("Client registered before heartbeat.")

        self._executor.call_procedure(PROC_HEARTBEAT, [ip_address])

    def tick(self) -> bool:
        """Send one heartbeat; returns False when the database call fails."""
        try:
            self.send_heartbeat()
            return True
        except OracleQueryError as exc:
            logger.warning("Heartbeat failed: %s", exc)
            return False
