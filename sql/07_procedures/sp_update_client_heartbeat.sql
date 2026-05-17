CREATE OR REPLACE PROCEDURE lab_core.sp_update_client_heartbeat (
  p_ip_address IN VARCHAR2 DEFAULT NULL
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  UPDATE lab_core.lab_client_status
     SET last_heartbeat = SYSTIMESTAMP,
         status         = 'ONLINE',
         ip_address     = NVL(p_ip_address, ip_address),
         updated_at     = SYSTIMESTAMP
   WHERE client_id = l_client_id;

  IF SQL%ROWCOUNT = 0 THEN
    RAISE_APPLICATION_ERROR(
      -20013,
      'Client not registered. Call sp_register_client_status first.'
    );
  END IF;

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_update_client_heartbeat;
/
