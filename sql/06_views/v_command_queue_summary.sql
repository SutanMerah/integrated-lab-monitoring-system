CREATE OR REPLACE VIEW lab_core.v_command_queue_summary AS
SELECT
  q.command_id,
  q.target_client,
  c.client_name,
  q.issued_by,
  q.command_type,
  q.command_status,
  q.error_message,
  q.created_at,
  q.received_at,
  q.executed_at,
  ROUND(
    (CAST(NVL(q.executed_at, SYSTIMESTAMP) AS DATE)
     - CAST(q.created_at AS DATE)) * 24 * 60 * 60,
    2
  ) AS processing_seconds
FROM lab_core.lab_command_queue q
LEFT JOIN lab_core.lab_client_status c ON c.client_id = q.target_client;
