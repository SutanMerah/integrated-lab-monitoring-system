"""Enhanced lock screen with violation monitoring and warning system."""
from __future__ import annotations

import logging
import tkinter as tk
from tkinter import ttk
from typing import Callable

logger = logging.getLogger(__name__)

_ADMIN_MESSAGE = (
    "This workstation has been locked by the laboratory administrator.\n"
    "Please remain at your station. The terminal will unlock automatically\n"
    "when an UNLOCK command is received from the server."
)

_VIOLATION_WARNING = (
    "⚠️ WARNING: Lock screen violations are being monitored and recorded.\n"
    "Attempting to bypass or minimize this window will be logged."
)


class EnhancedLockScreenController:
    """
    Fullscreen lock overlay with violation monitoring.
    
    Detects and reports:
    - Window focus loss
    - Alt+Tab attempts
    - Escape key attempts
    - Close attempts
    """

    def __init__(
        self,
        root: tk.Misc,
        *,
        on_violation: Callable[[str, str], None] | None = None,
    ) -> None:
        self._root = root
        self._window: tk.Toplevel | None = None
        self._client_id: str | None = None
        self._command_id: int | None = None
        self._is_locked = False
        self._root_close_handler: str | None = None
        self._on_violation = on_violation
        self._violation_count = 0
        self._warning_label: tk.Label | None = None
        self._focus_check_after_id: str | None = None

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
        """Show lock overlay with monitoring (idempotent)."""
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
        self._violation_count = 0

        try:
            self._create_overlay(client_id, command_id)
        except tk.TclError as exc:
            self._is_locked = False
            self._client_id = None
            self._command_id = None
            raise RuntimeError(f"Unable to create lock overlay: {exc}") from exc

        self._is_locked = True
        self._block_root_close()
        self._start_focus_monitoring()
        logger.info(
            "Enhanced lock overlay shown for client=%s command_id=%s",
            client_id,
            command_id,
        )

    def apply_unlock(self) -> None:
        """Hide lock overlay (idempotent)."""
        if not self._is_locked and not self._overlay_alive():
            logger.debug("UNLOCK idempotent: already unlocked")
            return

        self._stop_focus_monitoring()
        self._destroy_overlay()
        self._is_locked = False
        self._client_id = None
        self._command_id = None
        self._violation_count = 0
        self._restore_root_close()
        logger.info("Lock overlay hidden")

    def destroy(self) -> None:
        """Remove overlay and reset state (logout / shutdown)."""
        self.apply_unlock()

    def increment_violation_count(self) -> None:
        """Update violation count display."""
        self._violation_count += 1
        if self._warning_label and self._warning_label.winfo_exists():
            self._update_warning_display()

    def _overlay_alive(self) -> bool:
        return self._window is not None and self._window.winfo_exists()

    def _create_overlay(self, client_id: str, command_id: int | None) -> None:
        self._window = tk.Toplevel(self._root)
        self._window.title("Lab Terminal Locked")
        self._window.configure(bg="#14141f")
        self._window.attributes("-topmost", True)
        self._window.protocol("WM_DELETE_WINDOW", lambda: self._on_violation_attempt("CLOSE_ATTEMPT", "Close button clicked"))
        
        # Bind violation detection events
        self._window.bind("<Escape>", lambda e: self._on_violation_attempt("ESCAPE_ATTEMPT", "Escape key pressed"))
        self._window.bind("<Alt-F4>", lambda e: self._on_violation_attempt("CLOSE_ATTEMPT", "Alt+F4 pressed"))
        self._window.bind("<Alt-Tab>", lambda e: self._on_violation_attempt("ALT_TAB", "Alt+Tab pressed"))
        self._window.bind("<FocusOut>", lambda e: self._on_focus_lost())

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
            text="🔒 TERMINAL LOCKED",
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

        # Warning section
        warning_frame = ttk.LabelFrame(container, text="⚠️ Violation Monitoring Active", padding=16)
        warning_frame.pack(fill=tk.X, pady=(12, 0))
        
        self._warning_label = ttk.Label(
            warning_frame,
            text=_VIOLATION_WARNING,
            justify=tk.CENTER,
            wraplength=560,
            font=("Segoe UI", 10),
            foreground="#ff6b6b",
        )
        self._warning_label.pack()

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
        self._warning_label = None

    def _block_root_close(self) -> None:
        if self._root_close_handler is not None:
            return
        self._root_close_handler = self._root.protocol(
            "WM_DELETE_WINDOW",
            lambda: self._on_violation_attempt("CLOSE_ATTEMPT", "Main window close clicked"),
        )

    def _restore_root_close(self) -> None:
        if self._root_close_handler is None:
            return
        self._root_close_handler = None

    def _on_violation_attempt(self, violation_type: str, description: str) -> None:
        """Handle violation attempt - log and prevent action."""
        logger.warning("Lock violation detected: %s - %s", violation_type, description)
        self._violation_count += 1
        
        if self._on_violation:
            self._on_violation(violation_type, description)
        
        self._update_warning_display()
        self._refocus_lock_screen()

    def _on_focus_lost(self) -> None:
        """Handle focus loss event."""
        if not self._is_locked:
            return
        self._on_violation_attempt("FOCUS_LOSS", "Lock screen lost focus")

    def _refocus_lock_screen(self) -> None:
        """Force focus back to lock screen."""
        if self._window and self._window.winfo_exists():
            try:
                self._window.lift()
                self._window.focus_force()
                self._window.grab_set()
            except tk.TclError:
                pass

    def _start_focus_monitoring(self) -> None:
        """Start periodic focus monitoring."""
        self._check_focus()

    def _stop_focus_monitoring(self) -> None:
        """Stop focus monitoring."""
        if self._focus_check_after_id:
            try:
                self._root.after_cancel(self._focus_check_after_id)
            except tk.TclError:
                pass
            self._focus_check_after_id = None

    def _check_focus(self) -> None:
        """Periodically check if lock screen has focus."""
        if not self._is_locked or not self._overlay_alive():
            return

        try:
            focused = self._root.focus_get()
            if focused is None or (self._window and not str(focused).startswith(str(self._window))):
                # Focus is not on lock screen
                self._refocus_lock_screen()
        except tk.TclError:
            pass

        # Schedule next check
        self._focus_check_after_id = self._root.after(1000, self._check_focus)

    def _update_warning_display(self) -> None:
        """Update warning display with violation count."""
        if not self._warning_label or not self._warning_label.winfo_exists():
            return
        
        warning_text = _VIOLATION_WARNING
        if self._violation_count > 0:
            warning_text += f"\n\n🚨 Violations detected: {self._violation_count}"
        
        self._warning_label.config(text=warning_text)
