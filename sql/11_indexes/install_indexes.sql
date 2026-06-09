-- =============================================================================
-- Indexes & supplemental integrity constraints (run as LAB_CORE)
-- Invoked from install_lab_core.sql after base tables, before views.
-- =============================================================================

SET DEFINE OFF;

PROMPT ===== Dropping legacy indexes (upgrade-safe) =====
@@indexes/_drop_legacy_indexes.sql

PROMPT ===== Indexes and constraints: lab_client_status =====
@@constraints/lab_client_status.sql
@@indexes/lab_client_status.sql

PROMPT ===== Indexes and constraints: lab_command_queue =====
@@constraints/lab_command_queue.sql
@@indexes/lab_command_queue.sql

PROMPT ===== Indexes and constraints: lab_activity_logs =====
@@constraints/lab_activity_logs.sql
@@indexes/lab_activity_logs.sql

PROMPT ===== Indexes and constraints: lab_sessions =====
@@constraints/lab_sessions.sql
@@indexes/lab_sessions.sql

PROMPT ===== Index and constraint install complete =====
