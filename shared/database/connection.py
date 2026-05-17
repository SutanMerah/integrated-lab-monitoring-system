"""Backward-compatible re-exports; prefer oracle_connection and session_manager."""

from __future__ import annotations

import oracledb

from shared.database.oracle_connection import (
    OracleConnectionError,
    OracleCredentials,
    OracleHealthStatus,
    OracleSession,
    close_connection,
    establish_session,
    fetch_session_user,
    health_check,
    log_oracle_error,
    open_connection,
    sanitize_error_message,
    validate_connection,
    validate_oracle_session,
)

__all__ = [
    "OracleConnectionError",
    "OracleCredentials",
    "OracleHealthStatus",
    "OracleSession",
    "close_connection",
    "connect_oracle_user",
    "establish_session",
    "fetch_session_user",
    "health_check",
    "log_oracle_error",
    "open_connection",
    "ping_connection",
    "sanitize_error_message",
    "validate_connection",
    "validate_oracle_session",
]


def connect_oracle_user(username: str, password: str) -> OracleSession:
    """Legacy helper — opens and validates an Oracle USER session."""
    return establish_session(OracleCredentials(username=username, password=password))


def ping_connection(connection: oracledb.Connection) -> bool:
    return validate_connection(connection)
