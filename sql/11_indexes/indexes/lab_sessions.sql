-- v_active_lab_sessions: WHERE session_status = 'ACTIVE'
SET DEFINE OFF;

CREATE INDEX lab_core.idx_lab_sessions_active
  ON lab_core.lab_sessions (session_status, started_at DESC, session_id)
  COMPRESS 1
  TABLESPACE users;

-- sp_end_lab_session / per-client active session lookup
CREATE INDEX lab_core.idx_lab_sessions_client
  ON lab_core.lab_sessions (client_id, session_status, started_at DESC)
  TABLESPACE users;

-- Admin lookup by session_code (uk_lab_sessions_code already enforces uniqueness)
CREATE INDEX lab_core.idx_lab_sessions_started_by
  ON lab_core.lab_sessions (started_by, started_at DESC)
  TABLESPACE users;

COMMENT ON INDEX lab_core.idx_lab_sessions_active IS
  'Supports v_active_lab_sessions and lab session monitoring.';
