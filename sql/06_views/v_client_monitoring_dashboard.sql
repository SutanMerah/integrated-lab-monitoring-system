CREATE OR REPLACE VIEW lab_core.v_client_monitoring_dashboard AS
SELECT
  c.client_id,
  c.client_name,
  c.status,
  c.session_status,
  c.last_heartbeat,
  c.ip_address,
  c.oracle_username,
  CASE
    WHEN c.last_heartbeat IS NULL THEN 'NEVER'
    WHEN c.last_heartbeat < SYSTIMESTAMP - INTERVAL '15' SECOND THEN 'STALE'
    ELSE 'FRESH'
  END AS heartbeat_health,
  (SELECT COUNT(*)
     FROM lab_core.lab_command_queue q
    WHERE q.target_client = c.client_id
      AND q.command_status IN ('PENDING', 'RECEIVED')) AS pending_command_count,
  c.updated_at
FROM lab_core.lab_client_status c;

COMMENT ON VIEW lab_core.v_client_monitoring_dashboard IS
  'Admin dashboard: terminal status, heartbeat freshness, pending commands.';
