from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import oracledb

from shared.config.settings import AppSettings, get_settings
from shared.logging.logger import get_logger

logger = get_logger(__name__)

_PASSWORD_PATTERN = re.compile(r"(password\s*=\s*)(\S+)", re.IGNORECASE)


class OracleConnectionError(Exception):
    """Raised when Oracle rejects or cannot establish a connection."""


@dataclass(frozen=True)
class OracleCredentials:
    """Oracle USER credentials for a single isolated application session."""

    username: str
    password: str

    @property
    def normalized_username(self) -> str:
        return self.username.strip().upper()


@dataclass(frozen=True)
class OracleSession:
    """Authenticated Oracle DBMS session (one per Oracle USER login)."""

    username: str
    connection: oracledb.Connection

    def close(self) -> None:
        close_connection(self.connection, self.username)


@dataclass(frozen=True)
class OracleHealthStatus:
    healthy: bool
    oracle_user: str | None
    server_timestamp: str | None
    detail: str | None = None


def sanitize_error_message(message: str) -> str:
    """Remove password-like fragments before writing errors to logs."""
    return _PASSWORD_PATTERN.sub(r"\1***", message)


def log_oracle_error(
    action: str,
    username: str | None,
    exc: BaseException,
    *,
    sql: str | None = None,
) -> None:
    safe_message = sanitize_error_message(str(exc))
    if sql:
        logger.error(
            "Oracle %s failed for user=%s sql=%r error=%s",
            action,
            username or "<unknown>",
            sql.strip().splitlines()[0][:200],
            safe_message,
        )
    else:
        logger.error(
            "Oracle %s failed for user=%s error=%s",
            action,
            username or "<unknown>",
            safe_message,
        )


def _connect_params(settings: AppSettings) -> dict[str, Any]:
    return {
        "host": settings.db_host,
        "port": settings.db_port,
        "service_name": settings.db_service,
    }


def open_connection(credentials: OracleCredentials) -> oracledb.Connection:
    """
    Open a thin-mode connection authenticated as the given Oracle USER.

    Each call creates a distinct Oracle session; connections are not shared
    across users at the application level.
    """
    settings = get_settings()
    username = credentials.normalized_username
    try:
        connection = oracledb.connect(
            user=username,
            password=credentials.password,
            **_connect_params(settings),
        )
    except oracledb.Error as exc:
        log_oracle_error("connect", username, exc)
        raise OracleConnectionError(sanitize_error_message(str(exc))) from exc

    connection.autocommit = False
    logger.info("Oracle connection opened for user %s via %s", username, settings.dsn)
    return connection


def close_connection(connection: oracledb.Connection, username: str) -> None:
    try:
        connection.close()
        logger.info("Oracle disconnect event for user %s", username)
    except oracledb.Error as exc:
        log_oracle_error("disconnect", username, exc)


def validate_connection(connection: oracledb.Connection) -> bool:
    """Lightweight transport/session check."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM DUAL")
            row = cursor.fetchone()
        return row is not None and row[0] == 1
    except oracledb.Error as exc:
        logger.debug("Connection validation failed: %s", sanitize_error_message(str(exc)))
        return False


def fetch_session_user(connection: oracledb.Connection) -> str | None:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT USER FROM DUAL")
            row = cursor.fetchone()
        return str(row[0]).upper() if row else None
    except oracledb.Error as exc:
        log_oracle_error("session_user_lookup", None, exc)
        return None


def validate_oracle_session(connection: oracledb.Connection, expected_username: str) -> bool:
    """
    Confirm the live Oracle session identity matches the authenticated USER.
    """
    actual = fetch_session_user(connection)
    expected = expected_username.strip().upper()
    if actual != expected:
        logger.warning(
            "Oracle session identity mismatch: expected=%s actual=%s",
            expected,
            actual,
        )
        return False
    return True


def health_check(connection: oracledb.Connection) -> OracleHealthStatus:
    """Lightweight server and session health probe."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT USER, TO_CHAR(SYSTIMESTAMP, 'YYYY-MM-DD HH24:MI:SS.FF3 TZR') FROM DUAL"
            )
            row = cursor.fetchone()
        if not row:
            return OracleHealthStatus(False, None, None, "Empty health check result")
        return OracleHealthStatus(
            healthy=True,
            oracle_user=str(row[0]).upper(),
            server_timestamp=str(row[1]),
        )
    except oracledb.Error as exc:
        log_oracle_error("health_check", None, exc)
        return OracleHealthStatus(
            healthy=False,
            oracle_user=None,
            server_timestamp=None,
            detail=sanitize_error_message(str(exc)),
        )


def establish_session(credentials: OracleCredentials) -> OracleSession:
    """
    Connect and verify Oracle USER session identity (DBMS authentication).
    """
    connection = open_connection(credentials)
    username = credentials.normalized_username

    if not validate_connection(connection):
        close_connection(connection, username)
        raise OracleConnectionError("Connection validation failed after connect.")

    if not validate_oracle_session(connection, username):
        close_connection(connection, username)
        raise OracleConnectionError("Oracle session identity validation failed.")

    health = health_check(connection)
    if not health.healthy:
        close_connection(connection, username)
        raise OracleConnectionError(health.detail or "Oracle health check failed.")

    logger.info(
        "Oracle session validated for user=%s server_time=%s",
        health.oracle_user,
        health.server_timestamp,
    )
    return OracleSession(username=username, connection=connection)
