-- =============================================================================
-- Run as SYSDBA (one-time, before LAB_CORE creates v_oracle_db_sessions)
-- =============================================================================

GRANT SELECT ON v_$session TO lab_core;

PROMPT Granted SELECT ON v_$session to LAB_CORE.
