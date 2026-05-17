from __future__ import annotations

import threading
from typing import Callable

import oracledb

from shared.database.connection import OracleSession, connect_oracle_user, ping_connection
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class ConnectionPoolManager:
    """
    Thread-safe holder for a single application Oracle session.

  Prepared for future background workers (heartbeat, polling) that share
  one authenticated connection under a lock.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._session: OracleSession | None = None

    @property
    def is_connected(self) -> bool:
        with self._lock:
            if self._session is None:
                return False
            return ping_connection(self._session.connection)

    def connect(self, username: str, password: str) -> OracleSession:
        with self._lock:
            self.disconnect()
            self._session = connect_oracle_user(username, password)
            return self._session

    def disconnect(self) -> None:
        with self._lock:
            if self._session is not None:
                self._session.close()
                logger.info("Oracle session closed for user %s", self._session.username)
                self._session = None

    def get_session(self) -> OracleSession | None:
        with self._lock:
            return self._session

    def run_with_connection(self, callback: Callable[[oracledb.Connection], None]) -> None:
        """Execute a callback while holding the connection lock."""
        with self._lock:
            if self._session is None:
                raise RuntimeError("No active Oracle session")
            callback(self._session.connection)
