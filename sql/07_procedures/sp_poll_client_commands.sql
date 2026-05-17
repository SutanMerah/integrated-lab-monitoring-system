-- Atomically claims PENDING commands (PENDING -> RECEIVED) and returns them for execution.
-- Row-level locking (FOR UPDATE) prevents duplicate claims under concurrent polling.
CREATE OR REPLACE PROCEDURE lab_core.sp_poll_client_commands (
  p_result OUT SYS_REFCURSOR
) AUTHID CURRENT_USER
AS
  l_client_id VARCHAR2(128) := lab_core.pkg_lab_security.fn_session_user;
  l_claimed   lab_core.t_number_table := lab_core.t_number_table();
BEGIN
  lab_core.pkg_lab_security.pr_assert_client_self(l_client_id);

  FOR rec IN (
    SELECT command_id
      FROM lab_core.lab_command_queue
     WHERE target_client = l_client_id
       AND command_status = 'PENDING'
     ORDER BY created_at
       FOR UPDATE
  ) LOOP
    UPDATE lab_core.lab_command_queue
       SET command_status = 'RECEIVED',
           received_at    = SYSTIMESTAMP
     WHERE command_id = rec.command_id
       AND command_status = 'PENDING';

    IF SQL%ROWCOUNT = 1 THEN
      l_claimed.EXTEND;
      l_claimed(l_claimed.COUNT) := rec.command_id;

      lab_core.sp_log_activity(
        p_client_id     => l_client_id,
        p_activity_type => 'COMMAND_RECEIVED',
        p_description   => 'Command id=' || rec.command_id || ' claimed (PENDING->RECEIVED).'
      );
    END IF;
  END LOOP;

  COMMIT;

  IF l_claimed.COUNT = 0 THEN
    OPEN p_result FOR
      SELECT
        CAST(NULL AS NUMBER)         AS command_id,
        CAST(NULL AS VARCHAR2(128))    AS target_client,
        CAST(NULL AS VARCHAR2(32))    AS command_type,
        CAST(NULL AS VARCHAR2(32))    AS command_status,
        CAST(NULL AS TIMESTAMP WITH TIME ZONE) AS created_at
      FROM dual
      WHERE 1 = 0;
  ELSE
    OPEN p_result FOR
      SELECT
        q.command_id,
        q.target_client,
        q.command_type,
        q.command_status,
        q.created_at
      FROM lab_core.lab_command_queue q
     WHERE q.command_id IN (
             SELECT COLUMN_VALUE
               FROM TABLE(CAST(l_claimed AS lab_core.t_number_table))
           )
     ORDER BY q.created_at;
  END IF;
END sp_poll_client_commands;
/
