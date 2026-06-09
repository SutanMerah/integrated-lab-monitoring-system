SET DEFINE OFF;

ALTER TABLE lab_core.lab_activity_logs
  MODIFY (
    log_id          CONSTRAINT nn_lab_activity_logs_log_id NOT NULL,
    oracle_username CONSTRAINT nn_lab_activity_logs_oracle_user NOT NULL,
    activity_type   CONSTRAINT nn_lab_activity_logs_activity_type NOT NULL,
    created_at      CONSTRAINT nn_lab_activity_logs_created_at NOT NULL
  );

ALTER TABLE lab_core.lab_activity_logs
  ADD CONSTRAINT ck_lab_activity_logs_oracle_user_upper
    CHECK (oracle_username = UPPER(oracle_username));

ALTER TABLE lab_core.lab_activity_logs
  ADD CONSTRAINT ck_lab_activity_logs_client_id_upper
    CHECK (client_id IS NULL OR client_id = UPPER(client_id));

ALTER TABLE lab_core.lab_activity_logs
  ADD CONSTRAINT ck_lab_activity_logs_activity_type_upper
    CHECK (activity_type = UPPER(activity_type));

ALTER TABLE lab_core.lab_activity_logs
  DROP CONSTRAINT fk_lab_activity_logs_client;

ALTER TABLE lab_core.lab_activity_logs
  ADD CONSTRAINT fk_lab_activity_logs_client
    FOREIGN KEY (client_id)
    REFERENCES lab_core.lab_client_status (client_id)
    ON DELETE SET NULL;
