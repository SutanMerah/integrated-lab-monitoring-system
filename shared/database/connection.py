from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import oracledb

from shared.config.settings import get_settings
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class OracleConnectionError(Exception):
    """Raised when Oracle rejects or cannot establish a connection."""


@dataclass(frozen=True)
class OracleSession:
    """Represents an authenticated Oracle session (USER login validated by DBMS)."""

    username: str
    connection: oracledb.Connection

    def close(self) -> None:
        try:
            self.connection.close()
        except oracledb.Error as exc:
            logger.warning("Error closing Oracle session for %s: %s", self.username, exc)


def connect_oracle_user(username: str, password: str) -> OracleSession:
    """
    Authenticate via Oracle DBMS using USER credentials (thin mode).

    Authentication is performed by Oracle; this function only opens the session.
    """
    settings = get_settings()
    try:
        connection = oracledb.connect(
            user=username,
            password=password,
            host=settings.db_host,
            port=settings.db_port,
            service_name=settings.db_service,
        )
    except oracledb.Error as exc:
        logger.error("Oracle connection failed for user %s: %s", username, exc)
        raise OracleConnectionError(str(exc)) from exc

    logger.info("Oracle session established for user %s", username)
    return OracleSession(username=username, connection=connection)


def ping_connection(connection: oracledb.Connection) -> bool:
    """Lightweight connectivity check for reconnect logic (future phases)."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM DUAL")
            cursor.fetchone()
        return True
    except oracledb.Error:
        return False


def fetch_session_user(session: OracleSession) -> str | None:
    """Return the Oracle-authenticated username for the active session."""
    try:
        with session.connection.cursor() as cursor:
            cursor.execute("SELECT USER FROM DUAL")
            row: tuple[Any, ...] | None = cursor.fetchone()
            return str(row[0]) if row else None
    except oracledb.Error as exc:
        logger.warning("Unable to read session user: %s", exc)
        return None
