-- Register or refresh terminal row on client connect (identity = SESSION_USER).
CREATE OR REPLACE PROCEDURE lab_core.sp_register_client_status (
  p_client_name IN VARCHAR2 DEFAULT NULL,
  p_ip_address  IN VARCHAR2 DEFAULT NULL
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  MERGE INTO lab_core.lab_client_status t
  USING (
    SELECT l_client_id AS client_id FROM dual
  ) s
  ON (t.client_id = s.client_id)
  WHEN MATCHED THEN
    UPDATE SET
      client_name     = NVL(p_client_name, t.client_name),
      status          = 'ONLINE',
      session_status  = 'CONNECTED',
      ip_address      = NVL(p_ip_address, t.ip_address),
      oracle_username = l_client_id,
      last_heartbeat  = SYSTIMESTAMP,
      updated_at      = SYSTIMESTAMP
  WHEN NOT MATCHED THEN
    INSERT (
      client_id,
      client_name,
      status,
      last_heartbeat,
      session_status,
      ip_address,
      oracle_username
    ) VALUES (
      l_client_id,
      NVL(p_client_name, l_client_id),
      'ONLINE',
      SYSTIMESTAMP,
      'CONNECTED',
      p_ip_address,
      l_client_id
    );

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'CLIENT_REGISTER',
    p_description   => 'Client registered or reconnected.'
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_register_client_status;
/
