-- v_recent_activity_logs / admin activity tail
SET DEFINE OFF;

CREATE INDEX lab_core.idx_lab_activity_logs_recent
  ON lab_core.lab_activity_logs (created_at DESC, log_id)
  TABLESPACE users;

-- Per-client activity history
CREATE INDEX lab_core.idx_lab_activity_logs_client
  ON lab_core.lab_activity_logs (client_id, created_at DESC, log_id)
  TABLESPACE users;

-- Filter by event type (audit / troubleshooting)
CREATE INDEX lab_core.idx_lab_activity_logs_type
  ON lab_core.lab_activity_logs (activity_type, created_at DESC)
  TABLESPACE users;

-- Session identity correlation
CREATE INDEX lab_core.idx_lab_activity_logs_oracle_user
  ON lab_core.lab_activity_logs (oracle_username, created_at DESC)
  TABLESPACE users;
