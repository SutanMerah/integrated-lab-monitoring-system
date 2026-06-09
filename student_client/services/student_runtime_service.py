from __future__ import annotations

import threading
from collections.abc import Callable

from shared.database.oracle_connection import sanitize_error_message
from shared.database.query_executor import OracleQueryError
from shared.logging.logger import get_logger
from shared.threading.ui_dispatcher import UiDispatcher
from shared.threading.worker_manager import WorkerLifecycleManager
from student_client.constants import (
    APP_ACTION_MAIN,
    APP_MODULE,
    HEARTBEAT_INTERVAL_SECONDS,
    POLLING_INTERVAL_SECONDS,
    PROC_DISCONNECT,
    RECONNECT_INTERVAL_SECONDS,
    WORKER_HEARTBEAT,
    WORKER_POLLING,
    WORKER_RECONNECT,
)
from student_client.services.command_polling_service import ClaimedCommand, CommandPollingService
from student_client.services.connection_service import StudentConnectionService
from student_client.services.heartbeat_service import HeartbeatService
from student_client.services.reconnect_monitor_service import ReconnectMonitorService
from student_client.services.violation_monitoring_service import ViolationMonitoringService
from student_client.ui.enhanced_lock_screen import EnhancedLockScreenController

logger = get_logger(__name__)

_UI_SYNC_TIMEOUT_SECONDS = 15.0


class StudentRuntimeService:
    """
    Central lifecycle for student background workers and reconnect coordination.

    Lock/unlock commands block until the main-thread UI transition completes.
    """

    def __init__(
        self,
        connection_service: StudentConnectionService,
        dispatcher: UiDispatcher,
        lock_screen: EnhancedLockScreenController,
        *,
        on_status: Callable[[str], None],
        on_lock_state: Callable[[bool], None],
        on_command_status: Callable[[str, bool], None] | None = None,
    ) -> None:
        self._connection = connection_service
        self._dispatcher = dispatcher
        self._lock_screen = lock_screen
        self._on_status = on_status
        self._on_lock_state = on_lock_state
        self._on_command_status = on_command_status

        self._workers = WorkerLifecycleManager()
        self._operational = threading.Event()
        self._runtime_lock = threading.Lock()
        self._started = False

        executor = connection_service.query_executor
        self._heartbeat = HeartbeatService(executor)
        self._violation_monitor = ViolationMonitoringService(executor)
        self._polling = CommandPollingService(
            executor,
            on_lock=self._handle_lock_command,
            on_unlock=self._handle_unlock_command,
            on_status=self._handle_command_status,
        )
        self._reconnect_monitor = ReconnectMonitorService(
            connection_service.session_manager,
            connection_service.reconnect_handler,
            executor,
            on_disconnected=self._handle_disconnected,
            on_reconnected=self._handle_reconnected,
        )

    @property
    def is_locked(self) -> bool:
        return self._lock_screen.is_locked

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
        self._bootstrap_client()
        self._start_reconnect_monitor()
        self._start_operational_workers()
        self._dispatch_status("Connected — workers running.")
        logger.info("Student runtime started.")

    def stop(self) -> None:
        with self._runtime_lock:
            if not self._started:
                return
            self._started = False
            self._operational.clear()

        self._workers.stop_all(timeout=5.0)
        self._graceful_oracle_disconnect()
        self._connection.disconnect()
        self._heartbeat.reset_session_state()
        self._polling.clear_processing_state()
        self._ui_sync(self._lock_screen.destroy)
        self._ui_sync(lambda: self._on_lock_state(False))
        self._dispatch_status("Disconnected.")
        logger.info("Student runtime stopped.")

    def _bootstrap_client(self) -> None:
        try:
            self._heartbeat.send_heartbeat()
        except OracleQueryError as exc:
            logger.warning("Initial client registration failed: %s", exc)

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
            WORKER_HEARTBEAT,
            self._heartbeat_loop,
            HEARTBEAT_INTERVAL_SECONDS,
        )
        self._workers.start(
            WORKER_POLLING,
            self._polling_loop,
            POLLING_INTERVAL_SECONDS,
        )

    def _stop_operational_workers(self) -> None:
        self._workers.stop(WORKER_HEARTBEAT, timeout=5.0)
        self._workers.stop(WORKER_POLLING, timeout=5.0)

    def _handle_disconnected(self) -> None:
        self._operational.clear()
        self._stop_operational_workers()
        self._heartbeat.reset_session_state()
        self._polling.clear_processing_state()
        self._dispatch_status("Connection lost — reconnecting… (lock state preserved)")

    def _handle_reconnected(self) -> None:
        self._operational.set()
        self._heartbeat.reset_session_state()
        self._polling.clear_processing_state()
        self._bootstrap_client()
        self._ui_sync(self._restore_lock_overlay_after_reconnect)
        self._start_operational_workers()
        self._dispatch_status("Reconnected — workers restored.")

    def _restore_lock_overlay_after_reconnect(self) -> None:
        if not self._lock_screen.is_locked:
            return
        client_id = self._lock_screen.client_id or self._connection.session_manager.username
        if not client_id:
            return
        try:
            self._lock_screen.apply_lock(client_id, self._lock_screen.command_id)
            self._on_lock_state(True)
        except Exception as exc:
            logger.warning("Could not restore lock overlay after reconnect: %s", exc)

    def _heartbeat_loop(self, stop_event: threading.Event) -> None:
        while not stop_event.is_set():
            if self._operational.is_set() and self._connection.session_manager.is_connected:
                if not self._heartbeat.tick():
                    self._operational.clear()
            if stop_event.wait(HEARTBEAT_INTERVAL_SECONDS):
                break

    def _polling_loop(self, stop_event: threading.Event) -> None:
        while not stop_event.is_set():
            if self._operational.is_set() and self._connection.session_manager.is_connected:
                self._polling.process_cycle()
            if stop_event.wait(POLLING_INTERVAL_SECONDS):
                break

    def _handle_command_status(self, message: str, success: bool) -> None:
        self._dispatcher.dispatch_safe(self._dispatch_command_status, message, success)

    def _dispatch_command_status(self, message: str, success: bool) -> None:
        if self._on_command_status is not None:
            self._on_command_status(message, success)

    def _handle_lock_command(self, command: ClaimedCommand) -> None:
        logger.info("LOCK command executing: id=%s client=%s", command.command_id, command.target_client)

        def apply() -> None:
            self._lock_screen.apply_lock(command.target_client, command.command_id)
            self._violation_monitor.set_lock_context(command.command_id)
            self._on_lock_state(True)
            self._dispatch_status(
                f"Terminal locked by administrator (command {command.command_id})."
            )

        self._ui_sync(apply)

    def _handle_unlock_command(self, command: ClaimedCommand) -> None:
        logger.info("UNLOCK command executing: id=%s", command.command_id)

        def apply() -> None:
            self._lock_screen.apply_unlock()
            self._violation_monitor.clear_lock_context()
            self._on_lock_state(False)
            self._dispatch_status(f"Terminal unlocked (command {command.command_id}).")

        self._ui_sync(apply)

    def _ui_sync(self, callback: Callable[[], None]) -> None:
        """Run a UI callback on the main thread and block until it completes."""
        if threading.current_thread() is threading.main_thread():
            callback()
            return

        done = threading.Event()
        errors: list[BaseException] = []

        def wrapped() -> None:
            try:
                callback()
            except BaseException as exc:
                errors.append(exc)
                logger.exception("Lock screen UI operation failed")
            finally:
                done.set()

        self._dispatcher.dispatch(wrapped)
        if not done.wait(timeout=_UI_SYNC_TIMEOUT_SECONDS):
            raise TimeoutError("Timed out waiting for lock screen UI transition.")
        if errors:
            raise errors[0]

    def _graceful_oracle_disconnect(self) -> None:
        if not self._connection.session_manager.is_connected:
            return
        try:
            self._connection.query_executor.call_procedure(PROC_DISCONNECT, [])
        except OracleQueryError as exc:
            logger.warning(
                "Graceful Oracle disconnect procedure failed: %s",
                sanitize_error_message(str(exc)),
            )

    def report_violation(self, violation_type: str, description: str) -> None:
        """Report a lock screen violation to the database."""
        if not self._lock_screen.is_locked:
            return
        
        client_id = self._connection.session_manager.username
        if not client_id:
            logger.warning("Cannot report violation: no client_id available")
            return
        
        def report() -> None:
            success = self._violation_monitor.log_violation(
                client_id,
                violation_type,
                description,
                severity="WARNING",
            )
            if success:
                self._lock_screen.increment_violation_count()
        
        # Run in background thread to not block UI
        threading.Thread(target=report, name="violation-reporter", daemon=True).start()

    def _dispatch_status(self, message: str) -> None:
        self._dispatcher.dispatch_safe(self._on_status, message)
