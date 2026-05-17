from __future__ import annotations

import threading
from collections.abc import Callable

from shared.database.query_executor import QueryExecutor
from shared.database.reconnect_handler import ReconnectHandler
from shared.database.session_manager import SessionManager
from shared.logging.logger import get_logger
from admin_client.constants import APP_ACTION_RECONNECT, APP_MODULE

logger = get_logger(__name__)


class ReconnectMonitorService:
    """Monitors admin Oracle session health and triggers reconnect attempts."""

    def __init__(
        self,
        session_manager: SessionManager,
        reconnect_handler: ReconnectHandler,
        query_executor: QueryExecutor,
        *,
        on_disconnected: Callable[[], None],
        on_reconnected: Callable[[], None],
    ) -> None:
        self._session_manager = session_manager
        self._reconnect_handler = reconnect_handler
        self._executor = query_executor
        self._on_disconnected = on_disconnected
        self._on_reconnected = on_reconnected
        self._was_connected = False

    def run_cycle(self) -> None:
        if self._session_manager.get_session() is None:
            return

        connected = self._session_manager.validate_active_session()
        if connected:
            self._was_connected = True
            return

        if self._was_connected:
            logger.warning(
                "Admin Oracle session lost for user %s",
                self._session_manager.username,
            )
            self._on_disconnected()

        self._was_connected = False
        self._attempt_reconnect()

    def run_loop(self, stop_event: threading.Event, interval_seconds: float) -> None:
        while not stop_event.is_set():
            try:
                self.run_cycle()
            except Exception:
                logger.exception("Admin reconnect monitor cycle error")
            if stop_event.wait(interval_seconds):
                break

    def _attempt_reconnect(self) -> None:
        try:
            self._executor.set_application_info(APP_MODULE, APP_ACTION_RECONNECT)
        except Exception:
            logger.debug("Unable to set admin reconnect application info.", exc_info=True)

        logger.info(
            "Admin reconnect attempt for user %s",
            self._session_manager.username,
        )
        if self._reconnect_handler.try_reconnect():
            logger.info(
                "Admin Oracle session restored for user %s",
                self._session_manager.username,
            )
            self._was_connected = True
            self._on_reconnected()
