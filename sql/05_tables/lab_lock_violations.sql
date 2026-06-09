-- Lock violation tracking for monitoring student behavior during locked sessions
CREATE TABLE lab_core.lab_lock_violations (
  violation_id      NUMBER          NOT NULL,
  client_id         VARCHAR2(128)   NOT NULL,
  command_id        NUMBER,
  violation_type    VARCHAR2(64)    NOT NULL,
  description       VARCHAR2(4000),
  severity          VARCHAR2(32)    DEFAULT 'WARNING' NOT NULL,
  created_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  CONSTRAINT pk_lab_lock_violations PRIMARY KEY (violation_id),
  CONSTRAINT fk_lab_lock_violations_client
    FOREIGN KEY (client_id)
    REFERENCES lab_core.lab_client_status (client_id),
  CONSTRAINT fk_lab_lock_violations_command
    FOREIGN KEY (command_id)
    REFERENCES lab_core.lab_command_queue (command_id),
  CONSTRAINT ck_lab_lock_violations_type
    CHECK (violation_type IN ('FOCUS_LOSS', 'ALT_TAB', 'TASK_SWITCH', 'ESCAPE_ATTEMPT', 'CLOSE_ATTEMPT')),
  CONSTRAINT ck_lab_lock_violations_severity
    CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL'))
);

COMMENT ON TABLE lab_core.lab_lock_violations IS
  'Tracks student violations during locked terminal sessions';
