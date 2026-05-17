-- Client logout: mark terminal offline (Oracle session ends separately).
CREATE OR REPLACE PROCEDURE lab_core.sp_client_disconnect
AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  UPDATE lab_core.lab_client_status
     SET status         = 'OFFLINE',
         session_status = 'DISCONNECTED',
         updated_at     = SYSTIMESTAMP
   WHERE client_id = l_client_id;

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'CLIENT_DISCONNECT',
    p_description   => 'Client disconnected gracefully.'
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_client_disconnect;
/
