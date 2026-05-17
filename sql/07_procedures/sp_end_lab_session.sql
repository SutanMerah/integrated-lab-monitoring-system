CREATE OR REPLACE PROCEDURE lab_core.sp_end_lab_session (
  p_session_id IN NUMBER
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128);
BEGIN
  lab_core.pkg_lab_security.pr_assert_admin;

  SELECT client_id
    INTO l_client_id
    FROM lab_core.lab_sessions
   WHERE session_id = p_session_id
     AND session_status = 'ACTIVE'
     FOR UPDATE;

  UPDATE lab_core.lab_sessions
     SET session_status = 'CLOSED',
         ended_at       = SYSTIMESTAMP
   WHERE session_id = p_session_id;

  IF l_client_id IS NOT NULL THEN
    UPDATE lab_core.lab_client_status
       SET session_status = 'CONNECTED',
           updated_at     = SYSTIMESTAMP
     WHERE client_id = l_client_id;
  END IF;

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'LAB_SESSION_END',
    p_description   => 'Lab session ended: id=' || p_session_id
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_end_lab_session;
/
