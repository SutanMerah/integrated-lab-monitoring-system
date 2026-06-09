from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import oracledb

from shared.database.oracle_connection import (
    OracleConnectionError,
    log_oracle_error,
    sanitize_error_message,
)
from shared.database.oracle_messages import friendly_oracle_message
from shared.database.session_manager import SessionManager
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class OracleQueryError(Exception):
    """Raised when a SQL operation fails (message is operator-friendly)."""

    @property
    def friendly_message(self) -> str:
        return str(self)


def _safe_bind_summary(params: Mapping[str, Any] | Sequence[Any] | None) -> str:
    if params is None:
        return "none"
    if isinstance(params, Mapping):
        return ", ".join(sorted(params.keys()))
    return f"<{len(params)} positional>"


class QueryExecutor:
    """
    Direct SQL execution against the active Oracle USER session.

    Read operations do not commit. Write operations use explicit commit/rollback.
    """

    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager

    def fetch_all(
        self,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None = None,
    ) -> list[tuple[Any, ...]]:
        return self._session_manager.run_with_connection(
            lambda conn: self._fetch_all(conn, sql, params)
        )

    def fetch_one(
        self,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None = None,
    ) -> tuple[Any, ...] | None:
        return self._session_manager.run_with_connection(
            lambda conn: self._fetch_one(conn, sql, params)
        )

    def execute_write(
        self,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None = None,
    ) -> int:
        """Execute DML/DDL and commit explicitly."""
        return self._session_manager.run_with_connection(
            lambda conn: self._execute_write(conn, sql, params)
        )

    def execute_many_write(
        self,
        sql: str,
        params_seq: Sequence[Mapping[str, Any] | Sequence[Any]],
    ) -> int:
        return self._session_manager.run_with_connection(
            lambda conn: self._execute_many_write(conn, sql, params_seq)
        )

    def execute_plsql(
        self,
        plsql: str,
        params: Mapping[str, Any] | None = None,
    ) -> None:
        """
        Execute an anonymous PL/SQL block (no implicit commit).

        Use for DBMS_APPLICATION_INFO and procedures that manage their own transaction.
        """
        self._session_manager.run_with_connection(
            lambda conn: self._execute_plsql(conn, plsql, params)
        )

    def call_procedure(
        self,
        procedure_name: str,
        parameters: Sequence[Any] | None = None,
    ) -> None:
        """Call a stored procedure; Oracle-side COMMIT is preserved (no client commit)."""
        self._session_manager.run_with_connection(
            lambda conn: self._call_procedure(conn, procedure_name, parameters or [])
        )

    def call_procedure_with_out_number(
        self,
        procedure_name: str,
        in_parameters: Sequence[Any],
    ) -> int | None:
        """Call a procedure whose last parameter is an OUT NUMBER."""
        return self._session_manager.run_with_connection(
            lambda conn: self._call_procedure_with_out_number(
                conn, procedure_name, in_parameters
            )
        )

    def set_application_info(self, module: str, action: str) -> None:
        self.execute_plsql(
            """
            BEGIN
                  DBMS_APPLICATION_INFO.SET_MODULE(
                module_name => :module,
                action_name => :action
              );
            END;
            """,
            {"module": module[:64], "action": action[:64]},
        )
    def fetch_ref_cursor_procedure(
        self,
        procedure_name: str,
        in_parameters: Sequence[Any],
    ) -> list[tuple[Any, ...]]:
        """
        Call a stored procedure that returns a REF CURSOR as its last OUT parameter
        and return the rows as a list of tuples.
        """
        return self._session_manager.run_with_connection(
            lambda conn: self._fetch_ref_cursor_procedure(conn, procedure_name, in_parameters)
        )

    def _fetch_all(
        self,
        connection: oracledb.Connection,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None,
    ) -> list[tuple[Any, ...]]:
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                rows = cursor.fetchall()
            return list(rows) if rows else []
        except oracledb.Error as exc:
            self._log_and_raise("fetch_all", sql, params, exc)

    def _fetch_one(
        self,
        connection: oracledb.Connection,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None,
    ) -> tuple[Any, ...] | None:
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                row = cursor.fetchone()
            return tuple(row) if row is not None else None
        except oracledb.Error as exc:
            self._log_and_raise("fetch_one", sql, params, exc)

    def _execute_write(
        self,
        connection: oracledb.Connection,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None,
    ) -> int:
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                rowcount = cursor.rowcount
            connection.commit()
            logger.debug(
                "Oracle write committed user=%s rows=%s binds=%s",
                self._session_manager.username,
                rowcount,
                _safe_bind_summary(params),
            )
            return rowcount
        except oracledb.Error as exc:
            self._rollback(connection)
            self._log_and_raise("execute_write", sql, params, exc)

    def _execute_many_write(
        self,
        connection: oracledb.Connection,
        sql: str,
        params_seq: Sequence[Mapping[str, Any] | Sequence[Any]],
    ) -> int:
        try:
            with connection.cursor() as cursor:
                cursor.executemany(sql, params_seq)
                rowcount = cursor.rowcount
            connection.commit()
            logger.debug(
                "Oracle batch write committed user=%s batches=%s",
                self._session_manager.username,
                len(params_seq),
            )
            return rowcount
        except oracledb.Error as exc:
            self._rollback(connection)
            self._log_and_raise("execute_many_write", sql, None, exc)

    def _execute_plsql(
        self,
        connection: oracledb.Connection,
        plsql: str,
        params: Mapping[str, Any] | None,
    ) -> None:
        try:
            with connection.cursor() as cursor:
                cursor.execute(plsql, params or {})
        except oracledb.Error as exc:
            self._log_and_raise("execute_plsql", plsql, params, exc)

    def _call_procedure(
        self,
        connection: oracledb.Connection,
        procedure_name: str,
        parameters: Sequence[Any],
    ) -> None:
        try:
            with connection.cursor() as cursor:
                cursor.callproc(procedure_name, list(parameters))
        except oracledb.Error as exc:
            self._log_and_raise("call_procedure", procedure_name, None, exc)

    def _call_procedure_with_out_number(
        self,
        connection: oracledb.Connection,
        procedure_name: str,
        in_parameters: Sequence[Any],
    ) -> int | None:
        try:
            with connection.cursor() as cursor:
                out_var = cursor.var(oracledb.DB_TYPE_NUMBER)
                cursor.callproc(procedure_name, list(in_parameters) + [out_var])
                value = out_var.getvalue()
                return int(value) if value is not None else None
        except oracledb.Error as exc:
            self._log_and_raise("call_procedure_with_out", procedure_name, None, exc)

    def _fetch_ref_cursor_procedure(
        self,
        connection: oracledb.Connection,
        procedure_name: str,
        in_parameters: Sequence[Any],
    ) -> list[tuple[Any, ...]]:
        try:
            with connection.cursor() as cursor:
                ref_cursor_var = cursor.var(oracledb.DB_TYPE_CURSOR)

                params = list(in_parameters) + [ref_cursor_var]
                cursor.callproc(procedure_name, params)

                ref_cursor = ref_cursor_var.getvalue()
                rows = ref_cursor.fetchall()

                return list(rows) if rows else []

        except oracledb.Error as exc:
            self._log_and_raise(
                "fetch_ref_cursor_procedure", procedure_name, None, exc
            )

    @staticmethod
    def _rollback(connection: oracledb.Connection) -> None:
        try:
            connection.rollback()
            logger.debug("Oracle transaction rolled back after write failure.")
        except oracledb.Error as exc:
            log_oracle_error("rollback", None, exc)

    def _log_and_raise(
        self,
        action: str,
        sql: str,
        params: Mapping[str, Any] | Sequence[Any] | None,
        exc: oracledb.Error,
    ) -> None:
        username = self._session_manager.username
        log_oracle_error(action, username, exc, sql=sql)
        logger.debug(
            "Failed query bind summary user=%s binds=%s",
            username,
            _safe_bind_summary(params),
        )
        if not self._session_manager.is_connected:
            logger.warning("Oracle disconnect detected during query for user %s", username)
        raise OracleQueryError(friendly_oracle_message(str(exc))) from exc
