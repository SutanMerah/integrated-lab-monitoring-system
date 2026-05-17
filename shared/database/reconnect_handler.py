from __future__ import annotations

import threading
import time

from shared.config.settings import get_settings
from shared.database.oracle_connection import (
    OracleConnectionError,
    OracleCredentials,
    establish_session,
    log_oracle_error,
)
from shared.database.session_manager import SessionManager
from shared.logging.logger import get_logger

logger = get_logger(__name__)


class ReconnectHandler:
    """
    Reconnect using the same Oracle USER credentials (no shared/global sessions).
    Intended for background worker threads (heartbeat / polling).
    """

    def __init__(self, session_manager: SessionManager) -> None:
        self._session_manager = session_manager
        self._reconnect_lock = threading.Lock()

    @property
    def interval_seconds(self) -> int:
        return get_settings().reconnect_interval_seconds

    def ensure_connected(self) -> bool:
        if self._session_manager.validate_active_session():
            return True
        return self.try_reconnect()

    def try_reconnect(self) -> bool:
        with self._reconnect_lock:
            credentials = self._session_manager.get_credentials()
            if credentials is None:
                logger.debug("Reconnect skipped: no stored Oracle USER credentials.")
                return False

            username = credentials.normalized_username
            logger.info("Oracle reconnect attempt for user %s", username)

            try:
                session = establish_session(
                    OracleCredentials(username=username, password=credentials.password)
                )
            except OracleConnectionError as exc:
                logger.warning(
                    "Oracle reconnect failed for user %s: %s",
                    username,
                    exc,
                )
                return False
            except Exception as exc:
                log_oracle_error("reconnect", username, exc)
                return False

            self._session_manager.replace_session(session)
            logger.info("Oracle reconnect succeeded for user %s", username)
            return True

    def run_until_stopped(self, stop_event: threading.Event) -> None:
        """Background loop: retry reconnect on interval while disconnected."""
        while not stop_event.is_set():
            if not self._session_manager.is_connected:
                self.try_reconnect()
            stop_event.wait(self.interval_seconds)

    def wait_and_reconnect(self, stop_event: threading.Event | None = None) -> bool:
        """Block for one interval (or until stop) then attempt reconnect."""
        if stop_event is not None and stop_event.wait(self.interval_seconds):
            return False
        else:
            time.sleep(self.interval_seconds)
        return self.try_reconnect()
