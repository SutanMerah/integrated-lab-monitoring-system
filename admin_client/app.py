from __future__ import annotations

import threading
import tkinter as tk

from admin_client.services.admin_runtime_service import AdminRuntimeService, MonitoringSnapshot
from admin_client.services.activity_log_service import ActivityLogRow
from admin_client.services.connection_service import AdminConnectionService
from admin_client.ui.login_window import LoginWindow
from admin_client.ui.main_window import MainWindow
from shared.logging.logger import get_logger, setup_logging
from shared.threading.ui_dispatcher import UiDispatcher

CLIENT_NAME = "admin_client"
logger = get_logger(__name__)


class AdminApplication:
    def __init__(self) -> None:
        setup_logging(CLIENT_NAME)
        self.root = tk.Tk()
        self.root.title("Lab Monitor — Admin")
        self.root.geometry("960x640")
        self.root.minsize(800, 520)

        self.dispatcher = UiDispatcher(self.root)
        self.dispatcher.schedule_polling()

        self.connection_service = AdminConnectionService()
        self._runtime: AdminRuntimeService | None = None
        self._main_window: MainWindow | None = None
        self._connecting = False

        self.login_window = LoginWindow(
            self.root,
            on_connect=self._handle_connect,
        )
        self.login_window.pack(fill=tk.BOTH, expand=True)

    def _handle_connect(self, username: str, password: str) -> None:
        if self._connecting:
            return
        self._connecting = True
        self.dispatcher.dispatch_safe(self.login_window.set_busy, True)

        def work() -> None:
            try:
                session = self.connection_service.connect(username, password)
            except Exception as exc:
                self.dispatcher.dispatch_safe(self._on_connect_failed, str(exc))
                return
            self.dispatcher.dispatch_safe(self._on_connect_succeeded, session.username)

        threading.Thread(target=work, name="admin-oracle-login", daemon=True).start()

    def _on_connect_failed(self, message: str) -> None:
        self._connecting = False
        self.login_window.set_busy(False)
        self.login_window.show_error(message)

    def _on_connect_succeeded(self, username: str) -> None:
        self._connecting = False
        self.login_window.set_busy(False)
        self._open_main(username)

    def _open_main(self, username: str) -> None:
        self.login_window.pack_forget()
        self._main_window = MainWindow(
            self.root,
            username=username,
            on_logout=self._handle_logout,
            on_lock=self._handle_lock,
            on_unlock=self._handle_unlock,
        )
        self._main_window.pack(fill=tk.BOTH, expand=True)

        self._runtime = AdminRuntimeService(
            self.connection_service,
            self.dispatcher,
            on_monitoring=self._update_monitoring,
            on_activity_logs=self._update_activity_logs,
            on_status=self._update_status,
            on_command_message=self._update_command_message,
        )
        self._runtime.start()
        logger.info("Admin shell opened for %s", username)

    def _update_monitoring(self, snapshot: MonitoringSnapshot) -> None:
        if self._main_window is not None:
            self._main_window.update_monitoring(snapshot)

    def _update_activity_logs(self, logs: list[ActivityLogRow]) -> None:
        if self._main_window is not None:
            self._main_window.update_activity_logs(logs)

    def _update_status(self, message: str) -> None:
        if self._main_window is not None:
            self._main_window.set_status(message)

    def _update_command_message(self, message: str, success: bool) -> None:
        if self._main_window is not None:
            self._main_window.set_command_message(message, success)

    def _handle_lock(self) -> None:
        if self._runtime is None or self._main_window is None:
            return
        client_id = self._main_window.get_selected_client_id()
        if not client_id:
            self._main_window.set_command_message("Select a target client first.", False)
            return
        self._runtime.send_lock(client_id)

    def _handle_unlock(self) -> None:
        if self._runtime is None or self._main_window is None:
            return
        client_id = self._main_window.get_selected_client_id()
        if not client_id:
            self._main_window.set_command_message("Select a target client first.", False)
            return
        self._runtime.send_unlock(client_id)

    def _handle_logout(self) -> None:
        if self._runtime is not None:
            self._runtime.stop()
            self._runtime = None
        else:
            self.connection_service.disconnect()

        if self._main_window is not None:
            self._main_window.pack_forget()
            self._main_window = None
        self.login_window.clear_fields()
        self.login_window.pack(fill=tk.BOTH, expand=True)

    def run(self) -> None:
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self) -> None:
        if self._runtime is not None:
            self._runtime.stop()
            self._runtime = None
        elif self.connection_service.session_manager.is_connected:
            self.connection_service.disconnect()
        self.root.destroy()


def main() -> None:
    AdminApplication().run()
