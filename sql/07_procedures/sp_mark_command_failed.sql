-- RECEIVED -> FAILED (or PENDING if claim never completed).
CREATE OR REPLACE PROCEDURE lab_core.sp_mark_command_failed (
  p_command_id    IN NUMBER,
  p_error_message IN VARCHAR2
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_target    VARCHAR2(128);
  l_status    VARCHAR2(32);
  l_safe_msg  VARCHAR2(4000) := SUBSTR(p_error_message, 1, 4000);
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  SELECT target_client, command_status
    INTO l_target, l_status
    FROM lab_core.lab_command_queue
   WHERE command_id = p_command_id
     FOR UPDATE;

  IF l_target <> l_client_id THEN
    RAISE_APPLICATION_ERROR(-20014, 'Command does not belong to this client.');
  END IF;

  IF l_status IN ('EXECUTED', 'FAILED') THEN
    RAISE_APPLICATION_ERROR(
      -20017,
      'Command already finalized: ' || l_status
    );
  END IF;

  IF l_status NOT IN ('PENDING', 'RECEIVED') THEN
    RAISE_APPLICATION_ERROR(
      -20016,
      'Invalid transition to FAILED from ' || l_status
    );
  END IF;

  UPDATE lab_core.lab_command_queue
     SET command_status = 'FAILED',
         error_message  = l_safe_msg,
         received_at    = NVL(received_at, SYSTIMESTAMP),
         executed_at    = SYSTIMESTAMP
   WHERE command_id = p_command_id
     AND command_status IN ('PENDING', 'RECEIVED');

  IF SQL%ROWCOUNT <> 1 THEN
    RAISE_APPLICATION_ERROR(-20019, 'Command failure finalize failed.');
  END IF;

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'COMMAND_FAILED',
    p_description   => 'Command id=' || p_command_id || ': ' || l_safe_msg
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_mark_command_failed;
/
