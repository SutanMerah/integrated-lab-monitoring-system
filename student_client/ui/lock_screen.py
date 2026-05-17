from __future__ import annotations

import logging
import tkinter as tk
from tkinter import ttk

logger = logging.getLogger(__name__)

_ADMIN_MESSAGE = (
    "This workstation has been locked by the laboratory administrator.\n"
    "Please remain at your station. The terminal will unlock automatically\n"
    "when an UNLOCK command is received from the server."
)


class LockScreenController:
    """
    Fullscreen tkinter lock overlay (simulation only — not OS-level lock).

    All methods must run on the tkinter main thread.
    """

    def __init__(self, root: tk.Misc) -> None:
        self._root = root
        self._window: tk.Toplevel | None = None
        self._client_id: str | None = None
        self._command_id: int | None = None
        self._is_locked = False
        self._root_close_handler: str | None = None

    @property
    def is_locked(self) -> bool:
        return self._is_locked

    @property
    def client_id(self) -> str | None:
        return self._client_id

    @property
    def command_id(self) -> int | None:
        return self._command_id

    def apply_lock(self, client_id: str, command_id: int | None = None) -> None:
        """Show lock overlay (idempotent). Raises on UI failure."""
        client_id = client_id.strip().upper()
        if self._is_locked and self._overlay_alive():
            logger.debug(
                "LOCK idempotent: overlay already active for %s (command %s)",
                self._client_id,
                self._command_id,
            )
            return

        self._destroy_overlay()
        self._client_id = client_id
        self._command_id = command_id

        try:
            self._create_overlay(client_id, command_id)
        except tk.TclError as exc:
            self._is_locked = False
            self._client_id = None
            self._command_id = None
            raise RuntimeError(f"Unable to create lock overlay: {exc}") from exc

        self._is_locked = True
        self._block_root_close()
        logger.info(
            "Lock overlay shown for client=%s command_id=%s",
            client_id,
            command_id,
        )

    def apply_unlock(self) -> None:
        """Hide lock overlay (idempotent)."""
        if not self._is_locked and not self._overlay_alive():
            logger.debug("UNLOCK idempotent: already unlocked")
            return

        self._destroy_overlay()
        self._is_locked = False
        self._client_id = None
        self._command_id = None
        self._restore_root_close()
        logger.info("Lock overlay hidden")

    def destroy(self) -> None:
        """Remove overlay and reset state (logout / shutdown)."""
        self.apply_unlock()

    def _overlay_alive(self) -> bool:
        return self._window is not None and self._window.winfo_exists()

    def _create_overlay(self, client_id: str, command_id: int | None) -> None:
        self._window = tk.Toplevel(self._root)
        self._window.title("Lab Terminal Locked")
        self._window.configure(bg="#14141f")
        self._window.attributes("-topmost", True)
        self._window.protocol("WM_DELETE_WINDOW", self._on_close_attempt)
        self._window.bind("<Escape>", self._on_close_attempt)
        self._window.bind("<Alt-F4>", self._on_close_attempt)

        try:
            self._window.attributes("-fullscreen", True)
        except tk.TclError:
            width = self._root.winfo_screenwidth()
            height = self._root.winfo_screenheight()
            self._window.geometry(f"{width}x{height}+0+0")

        self._window.overrideredirect(False)
        self._window.grab_set()
        self._window.focus_force()

        container = ttk.Frame(self._window, padding=40)
        container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        ttk.Label(
            container,
            text="TERMINAL LOCKED",
            font=("Segoe UI", 32, "bold"),
        ).pack(pady=(0, 20))

        ttk.Label(
            container,
            text=_ADMIN_MESSAGE,
            justify=tk.CENTER,
            wraplength=560,
            font=("Segoe UI", 12),
        ).pack(pady=(0, 24))

        details = ttk.LabelFrame(container, text="Session", padding=16)
        details.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(details, text=f"Oracle user: {client_id}", font=("Segoe UI", 11, "bold")).pack(
            anchor=tk.W, pady=2
        )
        if command_id is not None:
            ttk.Label(details, text=f"Command id: {command_id}", font=("Segoe UI", 10)).pack(
                anchor=tk.W, pady=2
            )

        ttk.Label(
            container,
            text="UI simulation only — not an operating-system lock.",
            font=("Segoe UI", 9),
            foreground="#666666",
        ).pack(pady=(16, 0))

        self._window.update_idletasks()

    def _destroy_overlay(self) -> None:
        if self._window is not None:
            try:
                if self._window.winfo_exists():
                    self._window.grab_release()
            except tk.TclError:
                pass
            try:
                if self._window.winfo_exists():
                    self._window.destroy()
            except tk.TclError:
                pass
        self._window = None

    def _block_root_close(self) -> None:
        if self._root_close_handler is not None:
            return
        self._root_close_handler = self._root.protocol("WM_DELETE_WINDOW", self._on_close_attempt)

    def _restore_root_close(self) -> None:
        if self._root_close_handler is None:
            return
        # Restored by application on shutdown via original handler
        self._root_close_handler = None

    def _on_close_attempt(self, *_args: object) -> None:
        logger.debug("Close attempt ignored while terminal is locked.")
