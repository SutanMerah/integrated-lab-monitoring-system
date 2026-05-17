from __future__ import annotations

from shared.database.connection import OracleConnectionError, OracleSession
from shared.database.query_executor import QueryExecutor
from shared.database.reconnect_handler import ReconnectHandler
from shared.database.session_manager import SessionManager
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class AdminConnectionService:
    """Oracle USER session stack for the admin desktop client."""

    def __init__(self) -> None:
        self.session_manager = SessionManager()
        self.reconnect_handler = ReconnectHandler(self.session_manager)
        self.query_executor = QueryExecutor(self.session_manager)

    def connect(self, username: str, password: str) -> OracleSession:
        try:
            return self.session_manager.connect(username, password)
        except OracleConnectionError:
            raise
        except Exception as exc:
            logger.exception("Unexpected error during admin connect")
            raise OracleConnectionError(str(exc)) from exc

    def disconnect(self) -> None:
        self.session_manager.disconnect()

    @property
    def pool(self) -> SessionManager:
        """Backward-compatible alias used by legacy code paths."""
        return self.session_manager
