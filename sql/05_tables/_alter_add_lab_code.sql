-- Add LAB_CODE column to existing tables for filtering

-- Add to client status
ALTER TABLE lab_core.lab_client_status 
  ADD (lab_code VARCHAR2(32));

ALTER TABLE lab_core.lab_client_status
  ADD CONSTRAINT fk_lab_client_status_code
  FOREIGN KEY (lab_code) REFERENCES lab_core.lab_codes (lab_code);

-- Add to command queue
ALTER TABLE lab_core.lab_command_queue
  ADD (lab_code VARCHAR2(32));

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT fk_lab_command_queue_code
  FOREIGN KEY (lab_code) REFERENCES lab_core.lab_codes (lab_code);

-- Add to lab sessions
ALTER TABLE lab_core.lab_sessions
  ADD (lab_code VARCHAR2(32));

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT fk_lab_sessions_code
  FOREIGN KEY (lab_code) REFERENCES lab_core.lab_codes (lab_code);

COMMENT ON COLUMN lab_core.lab_client_status.lab_code IS 'Lab code client joined with';
COMMENT ON COLUMN lab_core.lab_command_queue.lab_code IS 'Lab code for command filtering';
COMMENT ON COLUMN lab_core.lab_sessions.lab_code IS 'Lab code for session grouping';
