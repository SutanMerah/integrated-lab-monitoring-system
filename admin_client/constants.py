"""Operational timing and Oracle identifiers for the admin desktop client."""

MONITORING_REFRESH_INTERVAL_SECONDS = 5.0
ACTIVITY_LOG_REFRESH_INTERVAL_SECONDS = 5.0
RECONNECT_INTERVAL_SECONDS = 5.0

WORKER_MONITORING = "admin-monitoring"
WORKER_ACTIVITY_LOG = "admin-activity-log"
WORKER_RECONNECT = "admin-reconnect"

APP_MODULE = "ADMIN_CLIENT"
APP_ACTION_MAIN = "MAIN_UI"
APP_ACTION_MONITOR = "ADMIN_MONITOR_WORKER"
APP_ACTION_ACTIVITY = "ADMIN_ACTIVITY_WORKER"
APP_ACTION_RECONNECT = "ADMIN_RECONNECT_MONITOR"

VIEW_CLIENT_DASHBOARD = "lab_core.v_client_monitoring_dashboard"
VIEW_ACTIVE_LAB_SESSIONS = "lab_core.v_active_lab_sessions"
VIEW_ORACLE_DB_SESSIONS = "lab_core.v_oracle_db_sessions"
VIEW_RECENT_ACTIVITY = "lab_core.v_recent_activity_logs"
VIEW_COMMAND_SUMMARY = "lab_core.v_command_queue_summary"

PROC_ENQUEUE_COMMAND = "lab_core.sp_enqueue_client_command"

COMMAND_LOCK = "LOCK"
COMMAND_UNLOCK = "UNLOCK"
