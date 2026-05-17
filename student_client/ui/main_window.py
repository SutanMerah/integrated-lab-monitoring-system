from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable


class MainWindow(ttk.Frame):
    """Student terminal shell — heartbeat and command polling added in later phases."""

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

        ttk.Label(
            self,
            text="Student terminal placeholder.\n"
            "Heartbeat and command polling will be implemented in Phase 3+.",
            justify=tk.CENTER,
        ).pack(expand=True)
