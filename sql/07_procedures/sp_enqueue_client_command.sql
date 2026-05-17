-- Admin enqueues a command (PENDING). Duplicate pending LOCK/UNLOCK prevented.
CREATE OR REPLACE PROCEDURE lab_core.sp_enqueue_client_command (
  p_target_client IN VARCHAR2,
  p_command_type  IN VARCHAR2,
  p_command_id    OUT NUMBER
) AUTHID CURRENT_USER
AS
  l_target VARCHAR2(128) := UPPER(p_target_client);
  l_type   VARCHAR2(32)  := UPPER(p_command_type);
BEGIN
  lab_core.pkg_lab_security.pr_assert_admin;
  lab_core.pkg_lab_security.pr_assert_client_exists(l_target);

  IF l_type IN ('LOCK', 'UNLOCK') THEN
    DECLARE
      l_pending NUMBER;
    BEGIN
      SELECT COUNT(*)
        INTO l_pending
        FROM lab_core.lab_command_queue
       WHERE target_client = l_target
         AND command_type = l_type
         AND command_status IN ('PENDING', 'RECEIVED');

      IF l_pending > 0 THEN
        RAISE_APPLICATION_ERROR(
          -20020,
          'Duplicate pending ' || l_type || ' command for client ' || l_target
        );
      END IF;
    END;
  END IF;

  p_command_id := lab_core.seq_lab_command_queue.NEXTVAL;

  INSERT INTO lab_core.lab_command_queue (
    command_id,
    target_client,
    issued_by,
    command_type,
    command_status
  ) VALUES (
    p_command_id,
    l_target,
    lab_core.pkg_lab_security.fn_session_user,
    l_type,
    'PENDING'
  );

  lab_core.sp_log_activity(
    p_client_id     => l_target,
    p_activity_type => 'COMMAND_CREATED',
    p_description   => 'Command ' || l_type || ' created (id=' || p_command_id || ', PENDING).'
  );

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_enqueue_client_command;
/
