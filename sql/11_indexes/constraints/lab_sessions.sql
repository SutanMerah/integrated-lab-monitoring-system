SET DEFINE OFF;

ALTER TABLE lab_core.lab_sessions
  MODIFY (
    session_id      CONSTRAINT nn_lab_sessions_session_id NOT NULL,
    session_code    CONSTRAINT nn_lab_sessions_session_code NOT NULL,
    session_status  CONSTRAINT nn_lab_sessions_session_status NOT NULL,
    started_by      CONSTRAINT nn_lab_sessions_started_by NOT NULL,
    started_at      CONSTRAINT nn_lab_sessions_started_at NOT NULL
  );

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT ck_lab_sessions_code_upper
    CHECK (session_code = UPPER(session_code));

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT ck_lab_sessions_started_by_upper
    CHECK (started_by = UPPER(started_by));

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT ck_lab_sessions_client_id_upper
    CHECK (client_id IS NULL OR client_id = UPPER(client_id));

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT ck_lab_sessions_ts_order
    CHECK (ended_at IS NULL OR ended_at >= started_at);

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT ck_lab_sessions_ended_when_closed
    CHECK (
      session_status = 'ACTIVE'
      OR ended_at IS NOT NULL
    );

ALTER TABLE lab_core.lab_sessions
  DROP CONSTRAINT fk_lab_sessions_client;

ALTER TABLE lab_core.lab_sessions
  ADD CONSTRAINT fk_lab_sessions_client
    FOREIGN KEY (client_id)
    REFERENCES lab_core.lab_client_status (client_id)
    ON DELETE SET NULL;
