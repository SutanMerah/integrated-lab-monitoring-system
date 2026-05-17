CREATE OR REPLACE VIEW lab_core.v_recent_activity_logs AS
SELECT
  l.log_id,
  l.client_id,
  l.oracle_username,
  l.activity_type,
  l.description,
  l.created_at
FROM lab_core.lab_activity_logs l
WHERE l.created_at >= SYSTIMESTAMP - INTERVAL '7' DAY;
