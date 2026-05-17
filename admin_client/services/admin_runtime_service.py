from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass

from shared.database.query_executor import OracleQueryError
from shared.logging.logger import get_logger
from shared.threading.ui_dispatcher import UiDispatcher
from shared.threading.worker_manager import WorkerLifecycleManager
from admin_client.constants import (
    ACTIVITY_LOG_REFRESH_INTERVAL_SECONDS,
    APP_ACTION_MAIN,
    APP_MODULE,
    MONITORING_REFRESH_INTERVAL_SECONDS,
    RECONNECT_INTERVAL_SECONDS,
    WORKER_ACTIVITY_LOG,
    WORKER_MONITORING,
    WORKER_RECONNECT,
)
from admin_client.services.activity_log_service import ActivityLogRow, ActivityLogService
from admin_client.services.admin_command_service import (
    AdminCommandService,
    DuplicateCommandError,
)
from admin_client.services.client_monitor_service import ClientMonitorService, ClientStatusRow
from admin_client.services.connection_service import AdminConnectionService
from admin_client.services.reconnect_monitor_service import ReconnectMonitorService
from admin_client.services.session_monitor_service import (
    LabSessionRow,
    OracleSessionRow,
    SessionMonitorService,
)

logger = get_logger(__name__)


@dataclass(frozen=True)
class MonitoringSnapshot:
    clients: list[ClientStatusRow]
    lab_sessions: list[LabSessionRow]
    oracle_sessions: list[OracleSessionRow]


class AdminRuntimeService:
    """Central lifecycle for admin monitoring workers and reconnect coordination."""

    def __init__(
        self,
        connection_service: AdminConnectionService,
        dispatcher: UiDispatcher,
        *,
        on_monitoring: Callable[[MonitoringSnapshot], None],
        on_activity_logs: Callable[[list[ActivityLogRow]], None],
        on_status: Callable[[str], None],
        on_command_message: Callable[[str, bool], None],
    ) -> None:
        self._connection = connection_service
        self._dispatcher = dispatcher
        self._on_monitoring = on_monitoring
        self._on_activity_logs = on_activity_logs
        self._on_status = on_status
        self._on_command_message = on_command_message

        self._workers = WorkerLifecycleManager()
        self._operational = threading.Event()
        self._runtime_lock = threading.Lock()
        self._started = False

        executor = connection_service.query_executor
        self._client_monitor = ClientMonitorService(executor)
        self._session_monitor = SessionMonitorService(executor)
        self._activity_log = ActivityLogService(executor)
        self._commands = AdminCommandService(executor)
        self._reconnect_monitor = ReconnectMonitorService(
            connection_service.session_manager,
            connection_service.reconnect_handler,
            executor,
            on_disconnected=self._handle_disconnected,
            on_reconnected=self._handle_reconnected,
        )

    @property
    def is_running(self) -> bool:
        return self._started

    def start(self) -> None:
        with self._runtime_lock:
            if self._started:
                return
            self._started = True
            self._operational.set()

        self._connection.query_executor.set_application_info(APP_MODULE, APP_ACTION_MAIN)
        self._start_reconnect_monitor()
        self._start_operational_workers()
        self._dispatch_status("Connected — monitoring active.")
        logger.info("Admin runtime started.")

    def stop(self) -> None:
        with self._runtime_lock:
            if not self._started:
                return
            self._started = False
            self._operational.clear()

        self._workers.stop_all(timeout=5.0)
        self._connection.disconnect()
        self._dispatch_status("Disconnected.")
        logger.info("Admin runtime stopped.")

    def send_lock(self, target_client: str) -> None:
        self._send_command(target_client, self._commands.enqueue_lock)

    def send_unlock(self, target_client: str) -> None:
        self._send_command(target_client, self._commands.enqueue_unlock)

    def _send_command(self, target_client: str, enqueue_fn) -> None:
        def work() -> None:
            try:
                command_id = enqueue_fn(target_client)
                self._dispatcher.dispatch_safe(
                    self._on_command_message,
                    f"Command queued (id={command_id}).",
                    True,
                )
            except DuplicateCommandError as exc:
                self._dispatcher.dispatch_safe(
                    self._on_command_message,
                    exc.friendly_message,
                    False,
                )
            except Exception as exc:
                logger.exception("Admin command creation failed for %s", target_client)
                from shared.database.oracle_messages import friendly_oracle_message

                self._dispatcher.dispatch_safe(
                    self._on_command_message,
                    friendly_oracle_message(str(exc)),
                    False,
                )

        threading.Thread(
            target=work,
            name="admin-command",
            daemon=True,
        ).start()

    def _start_reconnect_monitor(self) -> None:
        self._workers.start(
            WORKER_RECONNECT,
            lambda stop: self._reconnect_monitor.run_loop(stop, RECONNECT_INTERVAL_SECONDS),
            RECONNECT_INTERVAL_SECONDS,
        )

    def _start_operational_workers(self) -> None:
        if not self._operational.is_set():
            return
        self._workers.start(
            WORKER_MONITORING,
            self._monitoring_loop,
            MONITORING_REFRESH_INTERVAL_SECONDS,
        )
        self._workers.start(
            WORKER_ACTIVITY_LOG,
            self._activity_log_loop,
            ACTIVITY_LOG_REFRESH_INTERVAL_SECONDS,
        )

    def _stop_operational_workers(self) -> None:
        self._workers.stop(WORKER_MONITORING, timeout=5.0)
        self._workers.stop(WORKER_ACTIVITY_LOG, timeout=5.0)

    def _handle_disconnected(self) -> None:
        self._operational.clear()
        self._stop_operational_workers()
        self._dispatch_status("Connection lost — reconnecting…")

    def _handle_reconnected(self) -> None:
        self._operational.set()
        self._start_operational_workers()
        self._dispatch_status("Reconnected — monitoring restored.")

    def _monitoring_loop(self, stop_event: threading.Event) -> None:
        while not stop_event.is_set():
            if self._operational.is_set() and self._connection.session_manager.is_connected:
                self._refresh_monitoring()
            if stop_event.wait(MONITORING_REFRESH_INTERVAL_SECONDS):
                break

    def _activity_log_loop(self, stop_event: threading.Event) -> None:
        while not stop_event.is_set():
            if self._operational.is_set() and self._connection.session_manager.is_connected:
                self._refresh_activity_logs()
            if stop_event.wait(ACTIVITY_LOG_REFRESH_INTERVAL_SECONDS):
                break

    def _refresh_monitoring(self) -> None:
        try:
            snapshot = MonitoringSnapshot(
                clients=self._client_monitor.fetch_clients(),
                lab_sessions=self._session_monitor.fetch_lab_sessions(),
                oracle_sessions=self._session_monitor.fetch_oracle_sessions(),
            )
            self._dispatcher.dispatch_safe(self._on_monitoring, snapshot)
        except OracleQueryError as exc:
            logger.warning("Monitoring refresh failed: %s", exc)
            self._operational.clear()

    def _refresh_activity_logs(self) -> None:
        try:
            logs = self._activity_log.fetch_recent_logs()
            self._dispatcher.dispatch_safe(self._on_activity_logs, logs)
        except OracleQueryError as exc:
            logger.warning("Activity log refresh failed: %s", exc)

    def _dispatch_status(self, message: str) -> None:
        self._dispatcher.dispatch_safe(self._on_status, message)
