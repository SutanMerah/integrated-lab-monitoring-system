from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from admin_client.services.activity_log_service import ActivityLogRow
from admin_client.services.admin_runtime_service import MonitoringSnapshot
from admin_client.services.client_monitor_service import ClientStatusRow


class MainWindow(ttk.Frame):
    """Admin monitoring dashboard — operational layout, thread-safe data binding."""

    def __init__(
        self,
        master: tk.Misc,
        *,
        username: str,
        on_logout: Callable[[], None],
        on_lock: Callable[[], None],
        on_unlock: Callable[[], None],
    ) -> None:
        super().__init__(master, padding=12)
        self._on_logout = on_logout
        self._on_lock = on_lock
        self._on_unlock = on_unlock
        self._client_rows: list[ClientStatusRow] = []

        header = ttk.Frame(self)
        header.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(header, text=f"Admin: {username}", font=("", 12, "bold")).pack(side=tk.LEFT)
        ttk.Button(header, text="Logout", command=on_logout).pack(side=tk.RIGHT)

        self.status_var = tk.StringVar(value="Starting monitors…")
        ttk.Label(header, textvariable=self.status_var, foreground="gray").pack(
            side=tk.RIGHT, padx=(0, 12)
        )

        self.command_var = tk.StringVar()
        ttk.Label(self, textvariable=self.command_var, foreground="blue").pack(
            anchor=tk.W, pady=(0, 8)
        )

        paned = ttk.PanedWindow(self, orient=tk.VERTICAL)
        paned.pack(fill=tk.BOTH, expand=True)

        notebook = ttk.Notebook(paned)
        paned.add(notebook, weight=3)

        self._clients_tree = self._make_tree(
            notebook,
            "Clients",
            columns=(
                "client_id",
                "status",
                "session",
                "heartbeat",
                "health",
                "pending",
                "violations",
                "ip",
            ),
            headings=(
                "Client",
                "Status",
                "Session",
                "Last heartbeat",
                "HB health",
                "Pending cmds",
                "🚨 Violations",
                "IP",
            ),
        )
        self._lab_sessions_tree = self._make_tree(
            notebook,
            "Lab sessions",
            columns=("code", "client", "status", "started_by", "started_at", "minutes"),
            headings=("Code", "Client", "Status", "Started by", "Started at", "Minutes"),
        )
        self._oracle_sessions_tree = self._make_tree(
            notebook,
            "Oracle sessions",
            columns=("user", "status", "module", "action", "logon", "machine"),
            headings=("User", "Status", "Module", "Action", "Logon", "Machine"),
        )

        activity_frame = ttk.Frame(paned, padding=4)
        paned.add(activity_frame, weight=2)
        ttk.Label(activity_frame, text="Activity log (recent)").pack(anchor=tk.W)
        self._activity_tree = ttk.Treeview(
            activity_frame,
            columns=("time", "user", "client", "type", "description"),
            show="headings",
            height=8,
        )
        for col, heading, width in (
            ("time", "Time", 140),
            ("user", "Oracle user", 100),
            ("client", "Client", 90),
            ("type", "Type", 120),
            ("description", "Description", 320),
        ):
            self._activity_tree.heading(col, text=heading)
            self._activity_tree.column(col, width=width, stretch=col == "description")
        activity_scroll = ttk.Scrollbar(
            activity_frame, orient=tk.VERTICAL, command=self._activity_tree.yview
        )
        self._activity_tree.configure(yscrollcommand=activity_scroll.set)
        self._activity_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        activity_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        cmd_bar = ttk.Frame(self, padding=(0, 8, 0, 0))
        cmd_bar.pack(fill=tk.X)

        ttk.Label(cmd_bar, text="Target client:").pack(side=tk.LEFT)
        self.selected_client_var = tk.StringVar()
        ttk.Entry(cmd_bar, textvariable=self.selected_client_var, width=24).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(cmd_bar, text="Lock", command=on_lock).pack(side=tk.LEFT, padx=4)
        ttk.Button(cmd_bar, text="Unlock", command=on_unlock).pack(side=tk.LEFT, padx=4)

        self._clients_tree.bind("<<TreeviewSelect>>", self._on_client_selected)

        ttk.Label(
            self,
            text="Monitoring refresh: 5s · Activity log: 5s · Reconnect: 5s",
            foreground="gray",
            font=("", 9),
        ).pack(anchor=tk.W, pady=(4, 0))

    def _make_tree(
        self,
        notebook: ttk.Notebook,
        tab_title: str,
        *,
        columns: tuple[str, ...],
        headings: tuple[str, ...],
    ) -> ttk.Treeview:
        frame = ttk.Frame(notebook, padding=4)
        notebook.add(frame, text=tab_title)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        for col, heading in zip(columns, headings, strict=True):
            tree.heading(col, text=heading)
            tree.column(col, width=110, stretch=True)
        scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        return tree

    def set_status(self, message: str) -> None:
        self.status_var.set(message)

    def set_command_message(self, message: str, success: bool) -> None:
        self.command_var.set(message)
        self.command_label.configure(foreground="green" if success else "red")

    def get_selected_client_id(self) -> str | None:
        manual = self.selected_client_var.get().strip().upper()
        if manual:
            return manual
        selection = self._clients_tree.selection()
        if not selection:
            return None
        return str(selection[0]).upper()

    def update_monitoring(self, snapshot: MonitoringSnapshot) -> None:
        self._client_rows = snapshot.clients
        self._fill_tree(
            self._clients_tree,
            (
                (
                    row.client_id,
                    row.status,
                    row.session_status,
                    self._fmt_ts(row.last_heartbeat),
                    row.heartbeat_health,
                    str(row.pending_command_count),
                    str(row.violation_count) if row.violation_count > 0 else "",
                    row.ip_address or "",
                )
                for row in snapshot.clients
            ),
            id_column=0,
        )
        self._fill_tree(
            self._lab_sessions_tree,
            (
                (
                    row.session_code,
                    row.client_id or "",
                    row.session_status,
                    row.started_by,
                    self._fmt_ts(row.started_at),
                    "" if row.elapsed_minutes is None else f"{row.elapsed_minutes:.1f}",
                )
                for row in snapshot.lab_sessions
            ),
        )
        self._fill_tree(
            self._oracle_sessions_tree,
            (
                (
                    row.oracle_username,
                    row.status,
                    row.module or "",
                    row.action or "",
                    self._fmt_ts(row.logon_time),
                    row.machine or "",
                )
                for row in snapshot.oracle_sessions
            ),
        )

    def update_activity_logs(self, logs: list[ActivityLogRow]) -> None:
        self._fill_tree(
            self._activity_tree,
            (
                (
                    self._fmt_ts(row.created_at),
                    row.oracle_username,
                    row.client_id or "",
                    row.activity_type,
                    (row.description or "")[:200],
                )
                for row in logs
            ),
        )

    def _fill_tree(
        self,
        tree: ttk.Treeview,
        rows: tuple[tuple[str, ...], ...],
        *,
        id_column: int | None = None,
    ) -> None:
        tree.delete(*tree.get_children())
        for values in rows:
            iid = values[id_column] if id_column is not None else None
            tree.insert("", tk.END, iid=iid, values=values)

    def _on_client_selected(self, _event: tk.Event) -> None:
        client_id = self.get_selected_client_id()
        if client_id:
            self.selected_client_var.set(client_id)

    @staticmethod
    def _fmt_ts(value: object) -> str:
        if value is None:
            return ""
        return str(value).replace("T", " ")[:26]
