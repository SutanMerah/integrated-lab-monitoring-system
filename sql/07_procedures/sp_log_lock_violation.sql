-- Log lock violation and create activity log entry
CREATE OR REPLACE PROCEDURE lab_core.sp_log_lock_violation (
  p_client_id     IN VARCHAR2,
  p_command_id    IN NUMBER DEFAULT NULL,
  p_violation_type IN VARCHAR2,
  p_description   IN VARCHAR2 DEFAULT NULL,
  p_severity      IN VARCHAR2 DEFAULT 'WARNING'
) AUTHID DEFINER
AS
  l_violation_id NUMBER;
  l_client_id VARCHAR2(128) := UPPER(TRIM(p_client_id));
BEGIN
  -- Validate inputs
  IF l_client_id IS NULL THEN
    RAISE_APPLICATION_ERROR(-20001, 'Client ID is required');
  END IF;
  
  IF p_violation_type NOT IN ('FOCUS_LOSS', 'ALT_TAB', 'TASK_SWITCH', 'ESCAPE_ATTEMPT', 'CLOSE_ATTEMPT') THEN
    RAISE_APPLICATION_ERROR(-20002, 'Invalid violation type: ' || p_violation_type);
  END IF;
  
  IF p_severity NOT IN ('INFO', 'WARNING', 'CRITICAL') THEN
    RAISE_APPLICATION_ERROR(-20003, 'Invalid severity: ' || p_severity);
  END IF;
  
  -- Insert violation record
  INSERT INTO lab_core.lab_lock_violations (
    violation_id,
    client_id,
    command_id,
    violation_type,
    description,
    severity,
    created_at
  ) VALUES (
    lab_core.seq_lab_lock_violations.NEXTVAL,
    l_client_id,
    p_command_id,
    p_violation_type,
    p_description,
    p_severity,
    SYSTIMESTAMP
  ) RETURNING violation_id INTO l_violation_id;
  
  -- Create activity log entry
  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'LOCK_VIOLATION',
    p_description   => p_violation_type || ' - ' || 
                       COALESCE(p_description, 'Lock screen violation detected') ||
                       ' (violation_id=' || l_violation_id || ', severity=' || p_severity || ')'
  );
  
  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_log_lock_violation;
/
