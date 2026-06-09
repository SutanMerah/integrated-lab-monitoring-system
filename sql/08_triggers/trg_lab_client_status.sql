CREATE OR REPLACE TRIGGER lab_core.trg_lab_client_status
  BEFORE UPDATE ON lab_core.lab_client_status
  FOR EACH ROW
BEGIN
  :NEW.updated_at := SYSTIMESTAMP;
  :NEW.oracle_username := UPPER(:NEW.oracle_username);
  :NEW.client_id := UPPER(:NEW.client_id);
END;
/

CREATE OR REPLACE TRIGGER lab_core.trg_lab_client_status_audit
  AFTER UPDATE OF status, session_status, last_heartbeat
  ON lab_core.lab_client_status
  FOR EACH ROW
BEGIN
  IF NVL(:OLD.status, '§') <> NVL(:NEW.status, '§')
     OR NVL(:OLD.session_status, '§') <> NVL(:NEW.session_status, '§')
  THEN
    lab_core.sp_log_activity(
      p_client_id     => :NEW.client_id,
      p_activity_type => 'CLIENT_STATUS_CHANGE',
      p_description   => 'status ' || :OLD.status || '->' || :NEW.status
        || '; session_status ' || :OLD.session_status || '->' || :NEW.session_status
    );
  END IF;
END;
/
/
