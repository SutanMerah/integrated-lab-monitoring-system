from __future__ import annotations

import threading
import tkinter as tk

from shared.logging.logger import get_logger, setup_logging
from shared.threading.ui_dispatcher import UiDispatcher
from student_client.services.connection_service import StudentConnectionService
from student_client.services.student_runtime_service import StudentRuntimeService
from student_client.ui.enhanced_lock_screen import EnhancedLockScreenController
from student_client.ui.login_window import LoginWindow
from student_client.ui.main_window import MainWindow

CLIENT_NAME = "student_client"
logger = get_logger(__name__)


class StudentApplication:
    def __init__(self) -> None:
        setup_logging(CLIENT_NAME)
        self.root = tk.Tk()
        self.root.title("Lab Monitor — Student Terminal")
        self.root.geometry("520x360")
        self.root.minsize(440, 320)

        self.dispatcher = UiDispatcher(self.root)
        self.dispatcher.schedule_polling()

        self.connection_service = StudentConnectionService()
        self.lock_screen = EnhancedLockScreenController(
            self.root,
            on_violation=self._handle_violation,
        )
        self._runtime: StudentRuntimeService | None = None
        self._main_window: MainWindow | None = None
        self._connecting = False
        self._username: str | None = None

        self._root_close_handler = self.root.protocol("WM_DELETE_WINDOW", self._on_close)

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

        threading.Thread(target=work, name="student-oracle-login", daemon=True).start()

    def _on_connect_failed(self, message: str) -> None:
        self._connecting = False
        self.login_window.set_busy(False)
        self.login_window.show_error(message)

    def _on_connect_succeeded(self, username: str) -> None:
        self._connecting = False
        self.login_window.set_busy(False)
        self._username = username
        self._open_main(username)

    def _open_main(self, username: str) -> None:
        self.login_window.pack_forget()
        self._main_window = MainWindow(
            self.root,
            username=username,
            on_logout=self._handle_logout,
        )
        self._main_window.pack(fill=tk.BOTH, expand=True)

        self._runtime = StudentRuntimeService(
            self.connection_service,
            self.dispatcher,
            self.lock_screen,
            on_status=self._update_status,
            on_lock_state=self._update_lock_state,
            on_command_status=self._update_command_message,
        )
        self._runtime.start()
        logger.info("Student shell opened for %s", username)

    def _update_status(self, message: str) -> None:
        if self._main_window is not None:
            self._main_window.set_status(message)

    def _update_command_message(self, message: str, success: bool) -> None:
        if self._main_window is not None:
            self._main_window.set_command_message(message, success)

    def _update_lock_state(self, locked: bool) -> None:
        if self._main_window is not None:
            client_id = self.lock_screen.client_id or self._username
            self._main_window.set_lock_state(locked, client_id=client_id)

    def _handle_logout(self) -> None:
        if self._runtime is not None:
            self._runtime.stop()
            self._runtime = None
        else:
            self.connection_service.disconnect()
            self.lock_screen.destroy()

        if self._main_window is not None:
            self._main_window.pack_forget()
            self._main_window = None
        self.login_window.clear_fields()
        self.login_window.pack(fill=tk.BOTH, expand=True)

    def run(self) -> None:
        self.root.mainloop()

    def _handle_violation(self, violation_type: str, description: str) -> None:
        """Handle lock screen violation callback."""
        if self._runtime is not None:
            self._runtime.report_violation(violation_type, description)

    def _on_close(self) -> None:
        if self.lock_screen.is_locked:
            logger.info("Window close ignored while terminal is locked.")
            return
        if self._runtime is not None:
            self._runtime.stop()
            self._runtime = None
        elif self.connection_service.session_manager.is_connected:
            self.connection_service.disconnect()
        self.root.destroy()

def main():
    app = StudentApplication()
    app.run()


if __name__ == "__main__":
    main()