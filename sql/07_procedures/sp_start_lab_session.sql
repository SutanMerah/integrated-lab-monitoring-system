CREATE OR REPLACE PROCEDURE lab_core.sp_start_lab_session (
  p_session_code IN VARCHAR2,
  p_client_id    IN VARCHAR2 DEFAULT NULL,
  p_session_id   OUT NUMBER
) AUTHID CURRENT_USER
AS
  l_code VARCHAR2(64) := UPPER(TRIM(p_session_code));
BEGIN
  lab_core.pkg_lab_security.pr_assert_admin;

  IF p_client_id IS NOT NULL THEN
    lab_core.pkg_lab_security.pr_assert_client_exists(p_client_id);
  END IF;

  p_session_id := lab_core.seq_lab_sessions.NEXTVAL;

  INSERT INTO lab_core.lab_sessions (
    session_id,
    session_code,
    client_id,
    session_status,
    started_by
  ) VALUES (
    p_session_id,
    l_code,
    CASE WHEN p_client_id IS NULL THEN NULL ELSE UPPER(p_client_id) END,
    'ACTIVE',
    lab_core.pkg_lab_security.fn_session_user
  );

  IF p_client_id IS NOT NULL THEN
    UPDATE lab_core.lab_client_status
       SET session_status = 'LAB_SESSION_ACTIVE',
           updated_at     = SYSTIMESTAMP
     WHERE client_id = UPPER(p_client_id);
  END IF;

  lab_core.sp_log_activity(
    p_client_id     => p_client_id,
    p_activity_type => 'LAB_SESSION_START',
    p_description   => 'Lab session started: ' || l_code
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_start_lab_session;
/
