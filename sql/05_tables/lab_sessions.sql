CREATE TABLE lab_core.lab_sessions (
  session_id        NUMBER          NOT NULL,
  session_code      VARCHAR2(64)    NOT NULL,
  client_id         VARCHAR2(128),
  session_status    VARCHAR2(32)    DEFAULT 'ACTIVE' NOT NULL,
  started_by        VARCHAR2(128)   NOT NULL,
  started_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  ended_at          TIMESTAMP(6) WITH TIME ZONE,
  CONSTRAINT pk_lab_sessions PRIMARY KEY (session_id),
  CONSTRAINT uk_lab_sessions_code UNIQUE (session_code),
  CONSTRAINT fk_lab_sessions_client
    FOREIGN KEY (client_id)
    REFERENCES lab_core.lab_client_status (client_id),
  CONSTRAINT ck_lab_sessions_status
    CHECK (session_status IN ('ACTIVE', 'CLOSED', 'CANCELLED'))
);

COMMENT ON TABLE lab_core.lab_sessions IS
  'Laboratory session windows (class/lab period), distinct from Oracle DB sessions.';
