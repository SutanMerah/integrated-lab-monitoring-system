CREATE OR REPLACE TRIGGER lab_core.trg_lab_sessions
  AFTER INSERT OR UPDATE OF session_status ON lab_core.lab_sessions
  FOR EACH ROW
BEGIN
  IF INSERTING THEN
    lab_core.sp_log_activity(
      p_client_id     => :NEW.client_id,
      p_activity_type => 'LAB_SESSION_ROW_INSERT',
      p_description   => 'Session ' || :NEW.session_code || ' id=' || :NEW.session_id
    );
  ELSIF UPDATING AND :OLD.session_status <> :NEW.session_status THEN
    lab_core.sp_log_activity(
      p_client_id     => :NEW.client_id,
      p_activity_type => 'LAB_SESSION_STATUS_CHANGE',
      p_description   => 'Session id=' || :NEW.session_id || ' '
        || :OLD.session_status || ' -> ' || :NEW.session_status
    );
  END IF;
END;
/
