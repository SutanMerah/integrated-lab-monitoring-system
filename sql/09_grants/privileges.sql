-- =============================================================================
-- Object privileges for ADMIN_ROLE and CLIENT_ROLE (run as LAB_CORE)
-- Prefer EXECUTE on procedures; direct table access minimized for clients.
-- =============================================================================

PROMPT Granting privileges to ADMIN_ROLE ...

-- Monitoring views (admin dashboard abstraction)
GRANT SELECT ON lab_core.v_client_monitoring_dashboard TO admin_role;
GRANT SELECT ON lab_core.v_active_lab_sessions TO admin_role;
GRANT SELECT ON lab_core.v_command_queue_summary TO admin_role;
GRANT SELECT ON lab_core.v_recent_activity_logs TO admin_role;
GRANT SELECT ON lab_core.v_oracle_db_sessions TO admin_role;

-- Admin transactional procedures
GRANT EXECUTE ON lab_core.pkg_lab_security TO admin_role;
GRANT EXECUTE ON lab_core.sp_enqueue_client_command TO admin_role;
GRANT EXECUTE ON lab_core.sp_start_lab_session TO admin_role;
GRANT EXECUTE ON lab_core.sp_end_lab_session TO admin_role;
GRANT EXECUTE ON lab_core.sp_log_activity TO admin_role;

-- Optional direct read for ad-hoc DBA tooling (views are preferred)
GRANT SELECT ON lab_core.lab_client_status TO admin_role;
GRANT SELECT ON lab_core.lab_command_queue TO admin_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON lab_core.lab_command_queue TO admin_role;
GRANT SELECT, INSERT ON lab_core.lab_activity_logs TO admin_role;
GRANT SELECT, INSERT, UPDATE ON lab_core.lab_sessions TO admin_role;

GRANT SELECT ON lab_core.seq_lab_activity_logs TO admin_role;

PROMPT Granting privileges to CLIENT_ROLE ...

GRANT EXECUTE ON lab_core.pkg_lab_security TO client_role;
GRANT EXECUTE ON lab_core.sp_register_client_status TO client_role;
GRANT EXECUTE ON lab_core.sp_update_client_heartbeat TO client_role;
GRANT EXECUTE ON lab_core.sp_poll_client_commands TO client_role;
GRANT EXECUTE ON lab_core.sp_mark_command_received TO client_role;
GRANT EXECUTE ON lab_core.sp_mark_command_executed TO client_role;
GRANT EXECUTE ON lab_core.sp_mark_command_failed TO client_role;
GRANT EXECUTE ON lab_core.sp_client_disconnect TO client_role;
GRANT EXECUTE ON lab_core.sp_log_activity TO client_role;

-- Clients manipulate own rows only via procedures + VPD
GRANT SELECT, UPDATE ON lab_core.lab_client_status TO client_role;
GRANT SELECT, UPDATE ON lab_core.lab_command_queue TO client_role;
GRANT SELECT, INSERT ON lab_core.lab_activity_logs TO client_role;

-- Sequences (if direct insert ever required — prefer procedures)
GRANT SELECT ON lab_core.seq_lab_command_queue TO admin_role;

GRANT SELECT ON lab_core.seq_lab_activity_logs TO client_role;

PROMPT Privileges granted.
