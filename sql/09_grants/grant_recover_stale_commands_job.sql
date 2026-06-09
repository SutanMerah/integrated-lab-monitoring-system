-- =============================================================================
-- Migration script: create DBMS_SCHEDULER job to run sp_recover_stale_commands
-- Job name: RECOVER_STALE_COMMANDS_JOB
-- Executes every 1 minute, enabled immediately.
-- =============================================================================

BEGIN
   DBMS_SCHEDULER.CREATE_JOB(
      job_name        => 'RECOVER_STALE_COMMANDS_JOB',
      job_type        => 'STORED_PROCEDURE',
      job_action      => 'lab_core.sp_recover_stale_commands',
      start_date      => SYSTIMESTAMP,
      repeat_interval => 'FREQ=MINUTELY;INTERVAL=1',
      enabled         => TRUE,
      comments        => 'Automatically recovers stale commands in RECEIVED state.'
   );
EXCEPTION
   WHEN OTHERS THEN
      -- ORA-27475: job already exists – drop and recreate to ensure idempotency
      IF SQLCODE = -27475 THEN
         DBMS_SCHEDULER.DROP_JOB('RECOVER_STALE_COMMANDS_JOB', FORCE => TRUE);
         DBMS_SCHEDULER.CREATE_JOB(
            job_name        => 'RECOVER_STALE_COMMANDS_JOB',
            job_type        => 'STORED_PROCEDURE',
            job_action      => 'lab_core.sp_recover_stale_commands',
            start_date      => SYSTIMESTAMP,
            repeat_interval => 'FREQ=MINUTELY;INTERVAL=1',
            enabled         => TRUE,
            comments        => 'Automatically recovers stale commands in RECEIVED state.'
         );
      ELSE
         RAISE;
      END IF;
END;
/ 