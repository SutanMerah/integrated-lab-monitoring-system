from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from admin_client.constants import (
    APP_ACTION_MONITOR,
    APP_MODULE,
    VIEW_ACTIVE_LAB_SESSIONS,
    VIEW_ORACLE_DB_SESSIONS,
)

logger = get_logger(__name__)


@dataclass(frozen=True)
class LabSessionRow:
    session_id: int
    session_code: str
    client_id: str | None
    client_name: str | None
    session_status: str
    started_by: str
    started_at: Any
    ended_at: Any
    elapsed_minutes: float | None


@dataclass(frozen=True)
class OracleSessionRow:
    sid: int
    serial: int
    oracle_username: str
    status: str
    module: str | None
    action: str | None
    machine: str | None
    program: str | None
    logon_time: Any
    last_call_et: int | None


class SessionMonitorService:
    """Lab sessions and live Oracle DB sessions via controlled views."""

    def __init__(self, query_executor: QueryExecutor) -> None:
        self._executor = query_executor

    def fetch_lab_sessions(self) -> list[LabSessionRow]:
        self._executor.set_application_info(APP_MODULE, APP_ACTION_MONITOR)
        sql = f"""
            SELECT
              session_id,
              session_code,
              client_id,
              client_name,
              session_status,
              started_by,
              started_at,
              ended_at,
              elapsed_minutes
            FROM {VIEW_ACTIVE_LAB_SESSIONS}
            ORDER BY started_at DESC
        """
        try:
            rows = self._executor.fetch_all(sql)
        except OracleQueryError as exc:
            logger.warning("Lab session monitoring fetch failed: %s", exc)
            raise

        return [
            LabSessionRow(
                session_id=int(row[0]),
                session_code=str(row[1]),
                client_id=str(row[2]) if row[2] is not None else None,
                client_name=str(row[3]) if row[3] is not None else None,
                session_status=str(row[4]),
                started_by=str(row[5]),
                started_at=row[6],
                ended_at=row[7],
                elapsed_minutes=float(row[8]) if row[8] is not None else None,
            )
            for row in rows
        ]

    def fetch_oracle_sessions(self) -> list[OracleSessionRow]:
        self._executor.set_application_info(APP_MODULE, APP_ACTION_MONITOR)
        sql = f"""
            SELECT
              sid,
              serial#,
              oracle_username,
              status,
              module,
              action,
              machine,
              program,
              logon_time,
              last_call_et
            FROM {VIEW_ORACLE_DB_SESSIONS}
            ORDER BY logon_time DESC
        """
        try:
            rows = self._executor.fetch_all(sql)
        except OracleQueryError as exc:
            logger.warning("Oracle session monitoring fetch failed: %s", exc)
            raise

        return [
            OracleSessionRow(
                sid=int(row[0]),
                serial=int(row[1]),
                oracle_username=str(row[2]),
                status=str(row[3]),
                module=str(row[4]) if row[4] is not None else None,
                action=str(row[5]) if row[5] is not None else None,
                machine=str(row[6]) if row[6] is not None else None,
                program=str(row[7]) if row[7] is not None else None,
                logon_time=row[8],
                last_call_et=int(row[9]) if row[9] is not None else None,
            )
            for row in rows
        ]
