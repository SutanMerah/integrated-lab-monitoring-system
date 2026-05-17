CREATE OR REPLACE VIEW lab_core.v_active_lab_sessions AS
SELECT
  s.session_id,
  s.session_code,
  s.client_id,
  c.client_name,
  s.session_status,
  s.started_by,
  s.started_at,
  s.ended_at,
  ROUND(
    (CAST(SYSTIMESTAMP AS DATE) - CAST(s.started_at AS DATE)) * 24 * 60,
    2
  ) AS elapsed_minutes
FROM lab_core.lab_sessions s
LEFT JOIN lab_core.lab_client_status c ON c.client_id = s.client_id
WHERE s.session_status = 'ACTIVE';
