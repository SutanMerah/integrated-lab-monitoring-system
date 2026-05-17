-- Server-side offline detection (invoked by DBMS_SCHEDULER job_job_detect_offline_clients).
-- Heartbeat stale threshold: 15 seconds (align with desktop client interval * 3).
CREATE OR REPLACE PROCEDURE lab_core.sp_detect_offline_clients (
  p_stale_seconds IN NUMBER DEFAULT 15
) AUTHID DEFINER
AS
  l_cutoff TIMESTAMP(6) WITH TIME ZONE;
BEGIN
  l_cutoff := SYSTIMESTAMP - NUMTODSINTERVAL(p_stale_seconds, 'SECOND');

  UPDATE lab_core.lab_client_status
     SET status         = 'OFFLINE',
         session_status = CASE
                            WHEN session_status = 'LAB_SESSION_ACTIVE'
                            THEN session_status
                            ELSE 'DISCONNECTED'
                          END,
         updated_at     = SYSTIMESTAMP
   WHERE status = 'ONLINE'
     AND (last_heartbeat IS NULL OR last_heartbeat < l_cutoff);

  IF SQL%ROWCOUNT > 0 THEN
    lab_core.sp_log_activity(
      p_activity_type => 'OFFLINE_DETECTION',
      p_description   => SQL%ROWCOUNT || ' client(s) marked OFFLINE (stale > '
        || p_stale_seconds || 's).'
    );
  END IF;

  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END sp_detect_offline_clients;
/
