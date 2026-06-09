from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class MainWindow(ttk.Frame):
    """Student terminal main shell with live status indicators."""

    def __init__(
        self,
        master: tk.Misc,
        *,
        username: str,
        on_logout: Callable[[], None],
    ) -> None:
        super().__init__(master, padding=24)
        self._on_logout = on_logout

        header = ttk.Frame(self)
        header.pack(fill=tk.X)

        ttk.Label(
            header,
            text=f"Terminal: {username}",
            font=("", 12, "bold"),
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Logout", command=on_logout).pack(side=tk.RIGHT)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=16)

        self.connection_var = tk.StringVar(value="Connected")
        self.status_var = tk.StringVar(value="Starting background workers…")
        self.lock_var = tk.StringVar(value="Unlocked")

        info = ttk.Frame(self)
        info.pack(fill=tk.X, pady=8)

        ttk.Label(info, text="Connection:").grid(row=0, column=0, sticky=tk.W, pady=4)
        ttk.Label(info, textvariable=self.connection_var).grid(
            row=0, column=1, sticky=tk.W, padx=(8, 0), pady=4
        )

        ttk.Label(info, text="Lock state:").grid(row=1, column=0, sticky=tk.W, pady=4)
        ttk.Label(info, textvariable=self.lock_var).grid(
            row=1, column=1, sticky=tk.W, padx=(8, 0), pady=4
        )

        ttk.Label(self, text="Activity:").pack(anchor=tk.W, pady=(16, 4))
        ttk.Label(
            self,
            textvariable=self.status_var,
            wraplength=400,
            justify=tk.LEFT,
        ).pack(fill=tk.X)

        self.command_var = tk.StringVar()
        ttk.Label(self, textvariable=self.command_var, wraplength=400).pack(
            anchor=tk.W, pady=(12, 0)
        )

        ttk.Label(
            self,
            text="Heartbeat (5s) · Command poll (3s) · Reconnect monitor (5s)",
            foreground="gray",
            font=("", 9),
        ).pack(side=tk.BOTTOM, pady=(24, 0))

    def set_command_message(self, message: str, success: bool) -> None:
        self.command_var.set(message)
        self.command_label.configure(foreground="green" if success else "red")

    def set_status(self, message: str) -> None:
        self.status_var.set(message)
        if "lost" in message.lower() or "reconnect" in message.lower():
            self.connection_var.set("Reconnecting")
        elif "connected" in message.lower() or "reconnected" in message.lower():
            self.connection_var.set("Connected")

    def set_lock_state(self, locked: bool, *, client_id: str | None = None) -> None:
        if locked:
            label = "Locked (administrator)"
            if client_id:
                label = f"Locked — {client_id}"
        else:
            label = "Unlocked"
        self.lock_var.set(label)
        if locked:
            self.status_var.set("Administrator lock active — awaiting UNLOCK command.")
