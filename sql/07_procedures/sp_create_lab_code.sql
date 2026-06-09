-- Create a new lab code
CREATE OR REPLACE PROCEDURE lab_core.sp_create_lab_code (
  p_lab_code      IN VARCHAR2,
  p_description   IN VARCHAR2 DEFAULT NULL,
  p_expires_hours IN NUMBER DEFAULT NULL,
  p_code_id       OUT NUMBER
) AUTHID DEFINER
AS
  l_lab_code VARCHAR2(32) := UPPER(TRIM(p_lab_code));
  l_created_by VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_expires_at TIMESTAMP WITH TIME ZONE;
BEGIN
  -- Validate lab code format
  IF l_lab_code IS NULL OR LENGTH(l_lab_code) < 3 THEN
    RAISE_APPLICATION_ERROR(-20001, 'Lab code must be at least 3 characters');
  END IF;
  
  IF NOT REGEXP_LIKE(l_lab_code, '^[A-Z0-9_-]+$') THEN
    RAISE_APPLICATION_ERROR(-20002, 'Lab code must contain only alphanumeric characters, underscore, and hyphen');
  END IF;
  
  -- Calculate expiration if specified
  IF p_expires_hours IS NOT NULL AND p_expires_hours > 0 THEN
    l_expires_at := SYSTIMESTAMP + NUMTODSINTERVAL(p_expires_hours, 'HOUR');
  END IF;
  
  -- Insert lab code
  INSERT INTO lab_core.lab_codes (
    code_id,
    lab_code,
    description,
    created_by,
    created_at,
    expires_at,
    status
  ) VALUES (
    lab_core.seq_lab_codes.NEXTVAL,
    l_lab_code,
    p_description,
    l_created_by,
    SYSTIMESTAMP,
    l_expires_at,
    'ACTIVE'
  ) RETURNING code_id INTO p_code_id;
  
  -- Log creation
  lab_core.sp_log_activity(
    p_client_id     => NULL,
    p_activity_type => 'LAB_CODE_CREATED',
    p_description   => 'Lab code ' || l_lab_code || ' created (code_id=' || p_code_id || ')'
  );
  
  COMMIT;
  
EXCEPTION
  WHEN DUP_VAL_ON_INDEX THEN
    RAISE_APPLICATION_ERROR(-20003, 'Lab code already exists: ' || l_lab_code);
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_create_lab_code;
/
