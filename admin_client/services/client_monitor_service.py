from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from admin_client.constants import APP_ACTION_MONITOR, APP_MODULE, VIEW_CLIENT_DASHBOARD

logger = get_logger(__name__)


@dataclass(frozen=True)
class ClientStatusRow:
    client_id: str
    client_name: str | None
    status: str
    session_status: str
    last_heartbeat: Any
    ip_address: str | None
    oracle_username: str
    heartbeat_health: str
    pending_command_count: int
    violation_count: int
    updated_at: Any


class ClientMonitorService:
    """Reads terminal status from the admin monitoring view."""

    def __init__(self, query_executor: QueryExecutor) -> None:
        self._executor = query_executor

    def fetch_clients(self) -> list[ClientStatusRow]:
        self._executor.set_application_info(APP_MODULE, APP_ACTION_MONITOR)
        sql = f"""
            SELECT
              cd.client_id,
              cd.client_name,
              cd.status,
              cd.session_status,
              cd.last_heartbeat,
              cd.ip_address,
              cd.oracle_username,
              cd.heartbeat_health,
              cd.pending_command_count,
              cd.updated_at,
              NVL((SELECT COUNT(*) 
                   FROM lab_core.lab_lock_violations lv 
                   WHERE lv.client_id = cd.client_id), 0) AS violation_count
            FROM {VIEW_CLIENT_DASHBOARD} cd
            ORDER BY cd.client_id
        """
        try:
            rows = self._executor.fetch_all(sql)
        except OracleQueryError as exc:
            logger.warning("Client monitoring fetch failed: %s", exc)
            raise

        return [
            ClientStatusRow(
                client_id=str(row[0]),
                client_name=str(row[1]) if row[1] is not None else None,
                status=str(row[2]),
                session_status=str(row[3]),
                last_heartbeat=row[4],
                ip_address=str(row[5]) if row[5] is not None else None,
                oracle_username=str(row[6]),
                heartbeat_health=str(row[7]),
                pending_command_count=int(row[8] or 0),
                violation_count=int(row[10] or 0),
                updated_at=row[9],
            )
            for row in rows
        ]
