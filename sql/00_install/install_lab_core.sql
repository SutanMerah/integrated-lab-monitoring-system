-- =============================================================================
-- Integrated Lab Monitoring System — Oracle foundation install
--
-- Usage (SQL*Plus / SQLcl):
--   sqlplus sys@//host:port/service as sysdba
--   @sql/00_install/install_lab_core.sql
--
-- Order: DBA objects → LAB_CORE DDL → grants → scheduler
-- Authentication: Oracle USER only (no tbl_users).
-- =============================================================================

WHENEVER SQLERROR EXIT SQL.SQLCODE
SET ECHO ON
SET DEFINE OFF

PROMPT ===== [1/10] LAB_CORE schema owner (SYSDBA) =====
@@../01_schema/lab_core_owner.sql

PROMPT ===== [2/10] Roles (SYSDBA) =====
@@../02_roles/admin_role.sql
@@../02_roles/client_role.sql

PROMPT ===== [3/10] DBA grants for monitoring views =====
@@../09_grants/dba_grants.sql

CONNECT lab_core/"ChangeMe_LabCore_Owner_1"

PROMPT ===== [4/10] Sequences =====
@@../04_sequences/seq_lab_command_queue.sql
@@../04_sequences/seq_lab_activity_logs.sql
@@../04_sequences/seq_lab_sessions.sql

PROMPT ===== [5/10] Tables =====
@@../05_tables/lab_client_status.sql
@@../05_tables/lab_command_queue.sql
@@../05_tables/lab_activity_logs.sql
@@../05_tables/lab_sessions.sql

PROMPT ===== [5b/11] Indexes & integrity constraints =====
@@../11_indexes/install_indexes.sql

PROMPT ===== [6/11] Views =====
@@../06_views/v_client_monitoring_dashboard.sql
@@../06_views/v_active_lab_sessions.sql
@@../06_views/v_command_queue_summary.sql
@@../06_views/v_recent_activity_logs.sql
@@../06_views/v_oracle_db_sessions.sql

PROMPT ===== [7/11] Procedures & packages =====
@@../07_procedures/types_command.sql
@@../07_procedures/pkg_lab_security.sql
@@../07_procedures/sp_log_activity.sql
@@../07_procedures/sp_register_client_status.sql
@@../07_procedures/sp_update_client_heartbeat.sql
@@../07_procedures/sp_enqueue_client_command.sql
@@../07_procedures/sp_poll_client_commands.sql
@@../07_procedures/sp_mark_command_received.sql
@@../07_procedures/sp_mark_command_executed.sql
@@../07_procedures/sp_mark_command_failed.sql
@@../07_procedures/sp_start_lab_session.sql
@@../07_procedures/sp_end_lab_session.sql
@@../07_procedures/sp_client_disconnect.sql
@@../07_procedures/sp_detect_offline_clients.sql

PROMPT ===== [8/11] Triggers =====
@@../08_triggers/trg_lab_client_status.sql
@@../08_triggers/trg_lab_command_queue.sql
@@../08_triggers/trg_lab_sessions.sql

PROMPT ===== [9/11] VPD & role privileges =====
@@../09_grants/vpd_policies.sql
@@../09_grants/privileges.sql

PROMPT ===== [10/11] Scheduler jobs =====
@@../10_scheduler/job_detect_offline_clients.sql
@@../10_scheduler/job_purge_activity_logs.sql

PROMPT ===== Install complete =====
PROMPT Next: run sql/03_users/oracle_users.example.sql as SYSDBA
PROMPT Then:  EXEC DBMS_SCHEDULER.ENABLE('LAB_CORE.JOB_DETECT_OFFLINE_CLIENTS');
