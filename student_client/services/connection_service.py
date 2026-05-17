from __future__ import annotations

from shared.database.connection import OracleConnectionError, OracleSession
from shared.database.pool_manager import ConnectionPoolManager
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class StudentConnectionService:
    """Manages the student client's Oracle session (authentication via Oracle USER)."""

    def __init__(self) -> None:
        self._pool = ConnectionPoolManager()

    def connect(self, username: str, password: str) -> OracleSession:
        try:
            return self._pool.connect(username.strip(), password)
        except OracleConnectionError:
            raise
        except Exception as exc:
            logger.exception("Unexpected error during student connect")
            raise OracleConnectionError(str(exc)) from exc

    def disconnect(self) -> None:
        self._pool.disconnect()

    @property
    def pool(self) -> ConnectionPoolManager:
        return self._pool
