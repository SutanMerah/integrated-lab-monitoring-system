-- Explicit PENDING -> RECEIVED transition (recovery / manual claim).
-- Normal polling uses sp_poll_client_commands for atomic claim.
CREATE OR REPLACE PROCEDURE lab_core.sp_mark_command_received (
  p_command_id IN NUMBER
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_target    VARCHAR2(128);
  l_status    VARCHAR2(32);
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

  IF l_status <> 'PENDING' THEN
    RAISE_APPLICATION_ERROR(
      -20015,
      'Invalid transition: expected PENDING, got ' || l_status
    );
  END IF;

  UPDATE lab_core.lab_command_queue
     SET command_status = 'RECEIVED',
         received_at    = SYSTIMESTAMP
   WHERE command_id = p_command_id
     AND command_status = 'PENDING';

  IF SQL%ROWCOUNT <> 1 THEN
    RAISE_APPLICATION_ERROR(-20018, 'Command claim failed or already claimed.');
  END IF;

  lab_core.sp_log_activity(
    p_client_id     => l_client_id,
    p_activity_type => 'COMMAND_RECEIVED',
    p_description   => 'Command id=' || p_command_id || ' received (manual claim).'
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_mark_command_received;
/
