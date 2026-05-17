CREATE OR REPLACE PROCEDURE lab_core.sp_log_activity (
  p_client_id       IN VARCHAR2 DEFAULT NULL,
  p_activity_type   IN VARCHAR2,
  p_description     IN VARCHAR2 DEFAULT NULL
) AUTHID CURRENT_USER
AS
  PRAGMA AUTONOMOUS_TRANSACTION;
  l_log_id NUMBER;
BEGIN
  l_log_id := lab_core.seq_lab_activity_logs.NEXTVAL;

  INSERT INTO lab_core.lab_activity_logs (
    log_id,
    client_id,
    oracle_username,
    activity_type,
    description
  ) VALUES (
    l_log_id,
    CASE WHEN p_client_id IS NULL THEN NULL ELSE UPPER(p_client_id) END,
    lab_core.pkg_lab_security.fn_session_user,
    UPPER(p_activity_type),
    p_description
  );

  COMMIT;
END sp_log_activity;
/
