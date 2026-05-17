-- RECEIVED -> EXECUTED (terminal state — command must not execute twice).
CREATE OR REPLACE PROCEDURE lab_core.sp_mark_command_executed (
  p_command_id IN NUMBER
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_target    VARCHAR2(128);
  l_status    VARCHAR2(32);
  l_type      VARCHAR2(32);
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  SELECT target_client, command_status, command_type
    INTO l_target, l_status, l_type
    FROM lab_core.lab_command_queue
   WHERE command_id = p_command_id
     FOR UPDATE;

  IF l_target <> l_client_id THEN
    RAISE_APPLICATION_ERROR(-20014, 'Command does not belong to this client.');
  END IF;

  IF l_status <> 'RECEIVED' THEN
    RAISE_APPLICATION_ERROR(
      -20016,
      'Invalid transition: expected RECEIVED, got ' || l_status
    );
  END IF;

  UPDATE lab_core.lab_command_queue
     SET command_status = 'EXECUTED',
         executed_at    = SYSTIMESTAMP
   WHERE command_id = p_command_id
     AND command_status = 'RECEIVED';

  IF SQL%ROWCOUNT <> 1 THEN
    RAISE_APPLICATION_ERROR(-20019, 'Command execution finalize failed.');
  END IF;

  IF l_type IN ('LOCK', 'UNLOCK') THEN
    UPDATE lab_core.lab_client_status
       SET status     = CASE l_type WHEN 'LOCK' THEN 'LOCKED' ELSE 'UNLOCKED' END,
           updated_at = SYSTIMESTAMP
     WHERE client_id = l_client_id;
  END IF;

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'COMMAND_EXECUTED',
    p_description   => 'Command id=' || p_command_id || ' executed (' || l_type || ').'
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_mark_command_executed;
/
