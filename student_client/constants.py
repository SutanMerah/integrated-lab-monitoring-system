"""Operational timing for the student desktop client."""

HEARTBEAT_INTERVAL_SECONDS = 5.0
POLLING_INTERVAL_SECONDS = 3.0
RECONNECT_INTERVAL_SECONDS = 5.0

WORKER_HEARTBEAT = "student-heartbeat"
WORKER_POLLING = "student-polling"
WORKER_RECONNECT = "student-reconnect"

APP_MODULE = "STUDENT_CLIENT"
APP_ACTION_MAIN = "MAIN_UI"
APP_ACTION_HEARTBEAT = "HEARTBEAT_WORKER"
APP_ACTION_POLLING = "POLLING_WORKER"
APP_ACTION_COMMAND_EXEC = "COMMAND_EXEC_WORKER"
APP_ACTION_RECONNECT = "RECONNECT_MONITOR"

PROC_REGISTER = "lab_core.sp_register_client_status"
PROC_HEARTBEAT = "lab_core.sp_update_client_heartbeat"
PROC_POLL = "lab_core.sp_poll_client_commands"
PROC_MARK_RECEIVED = "lab_core.sp_mark_command_received"
PROC_MARK_EXECUTED = "lab_core.sp_mark_command_executed"
PROC_MARK_FAILED = "lab_core.sp_mark_command_failed"
PROC_DISCONNECT = "lab_core.sp_client_disconnect"
