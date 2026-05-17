-- =============================================================================
-- DBMS_SCHEDULER: mark clients OFFLINE when heartbeat is stale
-- Run as LAB_CORE after sp_detect_offline_clients exists.
-- =============================================================================

BEGIN
  DBMS_SCHEDULER.CREATE_JOB(
    job_name        => 'LAB_CORE.JOB_DETECT_OFFLINE_CLIENTS',
    job_type        => 'STORED_PROCEDURE',
    job_action      => 'LAB_CORE.SP_DETECT_OFFLINE_CLIENTS',
    number_of_arguments => 1,
    start_date      => SYSTIMESTAMP,
    repeat_interval => 'FREQ=SECONDLY;INTERVAL=30',
    enabled         => FALSE,
    auto_drop       => FALSE,
    comments        => 'Marks lab clients OFFLINE when last_heartbeat exceeds threshold.'
  );

  DBMS_SCHEDULER.SET_JOB_ARGUMENT_VALUE(
    job_name          => 'LAB_CORE.JOB_DETECT_OFFLINE_CLIENTS',
    argument_position => 1,
    argument_value    => 15
  );
END;
/

-- Enable after validation:
-- EXEC DBMS_SCHEDULER.ENABLE('LAB_CORE.JOB_DETECT_OFFLINE_CLIENTS');

PROMPT Scheduler job JOB_DETECT_OFFLINE_CLIENTS created (disabled by default).
