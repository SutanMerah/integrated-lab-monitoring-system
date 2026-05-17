from __future__ import annotations

from typing import Callable

import oracledb

from shared.database.oracle_connection import OracleSession
from shared.database.session_manager import SessionManager
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class ConnectionPoolManager(SessionManager):
    """
    Backward-compatible name for SessionManager.

    Despite the name, this is not a multi-user pool — each desktop client holds
    one isolated Oracle USER session.
    """

    def connect(self, username: str, password: str) -> OracleSession:
        return super().connect(username, password)

    def run_with_connection(self, callback: Callable[[oracledb.Connection], None]) -> None:
        super().run_with_connection(callback)
