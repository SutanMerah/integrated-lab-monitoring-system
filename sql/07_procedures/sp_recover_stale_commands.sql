-- =============================================================================
-- Procedure: sp_recover_stale_commands
-- Description: Scans LAB_COMMAND_QUEUE for commands that are stuck in the
--              RECEIVED state longer than a configurable threshold and marks
--              them as FAILED with a standard recovery message.
--
-- Parameters:
--   p_threshold_minutes IN NUMBER DEFAULT 10
--       The age (in minutes) a command may remain in RECEIVED before being
--       considered stale.
--
-- Idempotent: The procedure only updates rows whose status is still
--             RECEIVED and whose received_at is older than the threshold.
--
-- Concurrency: The UPDATE uses a WHERE clause that includes the current
--              status, ensuring that concurrent executions will not clash.
--
-- Logging: Calls sp_log_activity for each recovered command.
-- =============================================================================

CREATE OR REPLACE PROCEDURE lab_core.sp_recover_stale_commands (
    p_threshold_minutes IN NUMBER DEFAULT 10
) AUTHID CURRENT_USER
AS
    CURSOR c_stale IS
        SELECT command_id,
               command_status,
               received_at
          FROM lab_core.lab_command_queue
         WHERE command_status = 'RECEIVED'
           AND received_at < SYSTIMESTAMP - NUMTODSINTERVAL(p_threshold_minutes, 'MINUTE')
         FOR UPDATE SKIP LOCKED;
    l_cmd_id        lab_core.lab_command_queue.command_id%TYPE;
    l_prev_status   lab_core.lab_command_queue.command_status%TYPE;
    l_received_at   lab_core.lab_command_queue.received_at%TYPE;
    l_error_msg     VARCHAR2(4000) := 'Recovered automatically: command exceeded RECEIVED timeout.';
BEGIN
    FOR rec IN c_stale LOOP
        l_cmd_id      := rec.command_id;
        l_prev_status := rec.command_status;
        l_received_at := rec.received_at;

        UPDATE lab_core.lab_command_queue
           SET command_status = 'FAILED',
               error_message  = l_error_msg,
               executed_at    = SYSTIMESTAMP
         WHERE command_id = l_cmd_id
           AND command_status = 'RECEIVED';

        IF SQL%ROWCOUNT = 1 THEN
            -- Log the recovery action
            lab_core.sp_log_activity(
                p_client_id     => NULL,
                p_activity_type => 'COMMAND_RECOVERED',
                p_description   => 'Command id='||l_cmd_id||' recovered from RECEIVED (age='||
                                   TO_CHAR(SYSTIMESTAMP - l_received_at,'DD HH24:MI:SS')||')'
            );
        END IF;
    END LOOP;

    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END sp_recover_stale_commands;
/