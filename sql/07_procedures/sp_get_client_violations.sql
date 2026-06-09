-- Get violation summary for all clients or a specific client
CREATE OR REPLACE PROCEDURE lab_core.sp_get_client_violations (
  p_client_id IN VARCHAR2 DEFAULT NULL,
  p_result OUT SYS_REFCURSOR
) AUTHID DEFINER
AS
BEGIN
  IF p_client_id IS NULL THEN
    -- Get violation counts for all clients
    OPEN p_result FOR
      SELECT 
        cs.client_id,
        COUNT(lv.violation_id) AS total_violations,
        SUM(CASE WHEN lv.severity = 'CRITICAL' THEN 1 ELSE 0 END) AS critical_count,
        SUM(CASE WHEN lv.severity = 'WARNING' THEN 1 ELSE 0 END) AS warning_count,
        MAX(lv.created_at) AS last_violation_at
      FROM lab_core.lab_client_status cs
      LEFT JOIN lab_core.lab_lock_violations lv ON cs.client_id = lv.client_id
      GROUP BY cs.client_id
      ORDER BY COUNT(lv.violation_id) DESC, cs.client_id;
  ELSE
    -- Get detailed violations for specific client
    OPEN p_result FOR
      SELECT 
        violation_id,
        client_id,
        command_id,
        violation_type,
        description,
        severity,
        created_at
      FROM lab_core.lab_lock_violations
      WHERE client_id = UPPER(TRIM(p_client_id))
      ORDER BY created_at DESC;
  END IF;
END sp_get_client_violations;
/
