from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shared.database.query_executor import OracleQueryError, QueryExecutor
from shared.logging.logger import get_logger
from admin_client.constants import APP_ACTION_ACTIVITY, APP_MODULE, VIEW_RECENT_ACTIVITY

logger = get_logger(__name__)


@dataclass(frozen=True)
class ActivityLogRow:
    log_id: int
    client_id: str | None
    oracle_username: str
    activity_type: str
    description: str | None
    created_at: Any


class ActivityLogService:
    """Recent activity from the admin activity log view."""

    def __init__(self, query_executor: QueryExecutor) -> None:
        self._executor = query_executor

    def fetch_recent_logs(self, limit: int = 100) -> list[ActivityLogRow]:
        self._executor.set_application_info(APP_MODULE, APP_ACTION_ACTIVITY)
        sql = f"""
            SELECT
              log_id,
              client_id,
              oracle_username,
              activity_type,
              description,
              created_at
            FROM {VIEW_RECENT_ACTIVITY}
            ORDER BY created_at DESC
            FETCH FIRST :limit ROWS ONLY
        """
        try:
            rows = self._executor.fetch_all(sql, {"limit": limit})
        except OracleQueryError as exc:
            logger.warning("Activity log fetch failed: %s", exc)
            raise

        return [
            ActivityLogRow(
                log_id=int(row[0]),
                client_id=str(row[1]) if row[1] is not None else None,
                oracle_username=str(row[2]),
                activity_type=str(row[3]),
                description=str(row[4]) if row[4] is not None else None,
                created_at=row[5],
            )
            for row in rows
        ]
