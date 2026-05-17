from __future__ import annotations

import threading
import tkinter as tk

from shared.logging.logger import get_logger, setup_logging
from shared.threading.ui_dispatcher import UiDispatcher
from student_client.services.connection_service import StudentConnectionService
from student_client.ui.login_window import LoginWindow
from student_client.ui.main_window import MainWindow

CLIENT_NAME = "student_client"
logger = get_logger(__name__)


class StudentApplication:
    def __init__(self) -> None:
        setup_logging(CLIENT_NAME)
        self.root = tk.Tk()
        self.root.title("Lab Monitor — Student Terminal")
        self.root.geometry("480x320")
        self.root.minsize(400, 280)

        self.dispatcher = UiDispatcher(self.root)
        self.dispatcher.schedule_polling()

        self.connection_service = StudentConnectionService()
        self._main_window: MainWindow | None = None

        self.login_window = LoginWindow(
            self.root,
            on_connect=self._handle_connect,
        )
        self.login_window.pack(fill=tk.BOTH, expand=True)

    def _handle_connect(self, username: str, password: str) -> None:
        def work() -> None:
            try:
                session = self.connection_service.connect(username, password)
            except Exception as exc:
                self.dispatcher.dispatch_safe(
                    self.login_window.show_error,
                    str(exc),
                )
                return

            self.dispatcher.dispatch_safe(self._open_main, session.username)

        threading.Thread(target=work, daemon=True).start()

    def _open_main(self, username: str) -> None:
        self.login_window.pack_forget()
        self._main_window = MainWindow(
            self.root,
            username=username,
            on_logout=self._handle_logout,
        )
        self._main_window.pack(fill=tk.BOTH, expand=True)
        logger.info("Student shell opened for %s", username)

    def _handle_logout(self) -> None:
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
        self.connection_service.disconnect()
        self.root.destroy()


def main() -> None:
    StudentApplication().run()
