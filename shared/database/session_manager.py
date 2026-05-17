from __future__ import annotations

import threading
from collections.abc import Callable
from typing import TypeVar

import oracledb

from shared.database.oracle_connection import (
    OracleConnectionError,
    OracleCredentials,
    OracleSession,
    close_connection,
    establish_session,
    health_check,
    validate_connection,
    validate_oracle_session,
)
from shared.logging.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class SessionManager:
    """
    Thread-safe holder for one Oracle USER session per desktop client instance.

    Not a global pool: each logged-in user gets an isolated connection. Credentials
    are retained in-memory only for reconnect of the same Oracle USER.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._credentials: OracleCredentials | None = None
        self._session: OracleSession | None = None

    @property
    def username(self) -> str | None:
        with self._lock:
            return self._session.username if self._session else None

    @property
    def is_connected(self) -> bool:
        with self._lock:
            return self._is_connected_unlocked()

    def connect(self, username: str, password: str) -> OracleSession:
        credentials = OracleCredentials(username=username.strip(), password=password)
        with self._lock:
            self.disconnect_unlocked(log_event=False)
            try:
                session = establish_session(credentials)
            except OracleConnectionError:
                raise
            except Exception as exc:
                logger.exception(
                    "Unexpected error opening Oracle session for user %s",
                    credentials.normalized_username,
                )
                raise OracleConnectionError(str(exc)) from exc

            self._credentials = credentials
            self._session = session
            return session

    def disconnect(self) -> None:
        with self._lock:
            self.disconnect_unlocked()

    def disconnect_unlocked(self, *, log_event: bool = True) -> None:
        if self._session is not None:
            if log_event:
                logger.info(
                    "Closing application Oracle session for user %s",
                    self._session.username,
                )
            close_connection(self._session.connection, self._session.username)
            self._session = None
        self._credentials = None

    def get_session(self) -> OracleSession | None:
        with self._lock:
            return self._session

    def get_connection(self) -> oracledb.Connection:
        with self._lock:
            if self._session is None:
                raise OracleConnectionError("No active Oracle session.")
            return self._session.connection

    def get_credentials(self) -> OracleCredentials | None:
        """Return stored credentials for reconnect (same Oracle USER only)."""
        with self._lock:
            return self._credentials

    def replace_session(self, session: OracleSession) -> None:
        """Used by reconnect logic after a successful re-authentication."""
        with self._lock:
            if self._session is not None:
                close_connection(self._session.connection, self._session.username)
            self._session = session

    def validate_active_session(self) -> bool:
        with self._lock:
            if not self._is_connected_unlocked():
                return False
            assert self._session is not None
            connection = self._session.connection
            username = self._session.username
            if not validate_connection(connection):
                return False
            if not validate_oracle_session(connection, username):
                return False
            return health_check(connection).healthy

    def run_with_connection(self, callback: Callable[[oracledb.Connection], T]) -> T:
        with self._lock:
            if self._session is None:
                raise OracleConnectionError("No active Oracle session.")
            return callback(self._session.connection)

    def _is_connected_unlocked(self) -> bool:
        if self._session is None:
            return False
        return validate_connection(self._session.connection)
