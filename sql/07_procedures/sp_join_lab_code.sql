-- Client joins a lab using lab code
CREATE OR REPLACE PROCEDURE lab_core.sp_join_lab_code (
  p_lab_code IN VARCHAR2
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_lab_code VARCHAR2(32) := UPPER(TRIM(p_lab_code));
  l_code_exists NUMBER;
  l_code_active NUMBER;
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);
  
  -- Validate lab code exists and is active
  SELECT COUNT(*)
  INTO l_code_exists
  FROM lab_core.lab_codes
  WHERE lab_code = l_lab_code;
  
  IF l_code_exists = 0 THEN
    RAISE_APPLICATION_ERROR(-20001, 'Lab code not found: ' || l_lab_code);
  END IF;
  
  SELECT COUNT(*)
  INTO l_code_active
  FROM lab_core.lab_codes
  WHERE lab_code = l_lab_code
    AND status = 'ACTIVE'
    AND (expires_at IS NULL OR expires_at > SYSTIMESTAMP);
  
  IF l_code_active = 0 THEN
    RAISE_APPLICATION_ERROR(-20002, 'Lab code is not active or has expired: ' || l_lab_code);
  END IF;
  
  -- Update client with lab code
  UPDATE lab_core.lab_client_status
  SET lab_code = l_lab_code,
      updated_at = SYSTIMESTAMP
  WHERE client_id = l_client_id;
  
  IF SQL%ROWCOUNT = 0 THEN
    -- Client not registered yet, insert new record
    INSERT INTO lab_core.lab_client_status (
      client_id,
      oracle_username,
      lab_code,
      status,
      session_status,
      created_at,
      updated_at
    ) VALUES (
      l_client_id,
      l_client_id,
      l_lab_code,
      'OFFLINE',
      'DISCONNECTED',
      SYSTIMESTAMP,
      SYSTIMESTAMP
    );
  END IF;
  
  -- Log join
  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'LAB_CODE_JOINED',
    p_description   => 'Client joined lab code: ' || l_lab_code
  );
  
  COMMIT;
  
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_join_lab_code;
/
