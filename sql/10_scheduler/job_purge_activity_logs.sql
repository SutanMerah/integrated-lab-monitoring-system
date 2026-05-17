-- =============================================================================
-- DBMS_SCHEDULER skeleton: archive/purge old activity logs (maintenance)
-- =============================================================================

BEGIN
  DBMS_SCHEDULER.CREATE_JOB(
    job_name        => 'LAB_CORE.JOB_PURGE_ACTIVITY_LOGS',
    job_type        => 'PLSQL_BLOCK',
    job_action      => q'[
      -- Skeleton: implement retention policy in a future phase.
      -- DELETE FROM lab_core.lab_activity_logs
      --  WHERE created_at < SYSTIMESTAMP - INTERVAL '90' DAY;
      NULL;
    ]',
    start_date      => SYSTIMESTAMP,
    repeat_interval => 'FREQ=DAILY;BYHOUR=2;BYMINUTE=0',
    enabled         => FALSE,
    auto_drop       => FALSE,
    comments        => 'Skeleton job for activity log retention.'
  );
END;
/

PROMPT Scheduler job JOB_PURGE_ACTIVITY_LOGS created (disabled, skeleton).
