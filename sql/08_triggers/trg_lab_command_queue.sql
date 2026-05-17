-- Audit trail for command_status transitions (complements procedure-level logging).
CREATE OR REPLACE TRIGGER lab_core.trg_lab_command_queue
  AFTER UPDATE OF command_status ON lab_core.lab_command_queue
  FOR EACH ROW
  WHEN (OLD.command_status <> NEW.command_status)
BEGIN
  IF :NEW.command_status IN ('EXECUTED', 'FAILED') THEN
    lab_core.sp_log_activity(
      p_client_id     => :NEW.target_client,
      p_activity_type => 'COMMAND_LIFECYCLE',
      p_description   => 'Command id=' || :NEW.command_id || ' finalized as '
        || :NEW.command_status
    );
  ELSE
    lab_core.sp_log_activity(
      p_client_id     => :NEW.target_client,
      p_activity_type => 'COMMAND_STATUS_CHANGE',
      p_description   => 'Command id=' || :NEW.command_id || ' '
        || :OLD.command_status || ' -> ' || :NEW.command_status
    );
  END IF;
END;
/
