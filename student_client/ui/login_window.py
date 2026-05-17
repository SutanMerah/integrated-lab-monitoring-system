from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from shared.config.settings import get_settings


class LoginWindow(ttk.Frame):
    """Oracle USER login shell — credentials validated by Oracle DBMS."""

    def __init__(
        self,
        master: tk.Misc,
        *,
        on_connect: Callable[[str, str], None],
    ) -> None:
        super().__init__(master, padding=24)
        self._on_connect = on_connect
        settings = get_settings()

        ttk.Label(self, text="Student Terminal — Oracle Login", font=("", 14, "bold")).pack(
            anchor=tk.W, pady=(0, 16)
        )
        ttk.Label(
            self,
            text=f"Server: {settings.dsn}",
            foreground="gray",
        ).pack(anchor=tk.W, pady=(0, 12))

        form = ttk.Frame(self)
        form.pack(fill=tk.X)

        ttk.Label(form, text="Oracle Username").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.username_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.username_var, width=32).grid(
            row=0, column=1, sticky=tk.EW, padx=(8, 0), pady=4
        )

        ttk.Label(form, text="Oracle Password").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.password_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.password_var, show="*", width=32).grid(
            row=1, column=1, sticky=tk.EW, padx=(8, 0), pady=4
        )
        form.columnconfigure(1, weight=1)

        self.status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.status_var, foreground="red").pack(
            anchor=tk.W, pady=(8, 0)
        )

        self._connect_button = ttk.Button(self, text="Connect", command=self._submit)
        self._connect_button.pack(anchor=tk.E, pady=(16, 0))
        self.bind("<Return>", lambda _event: self._submit())

    def _submit(self) -> None:
        self.status_var.set("")
        username = self.username_var.get().strip()
        password = self.password_var.get()
        if not username:
            self.show_error("Oracle username is required.")
            return
        self._on_connect(username, password)

    def show_error(self, message: str) -> None:
        self.status_var.set(message)

    def set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        self._connect_button.configure(state=state)

    def clear_fields(self) -> None:
        self.password_var.set("")
        self.status_var.set("")
        self.set_busy(False)
