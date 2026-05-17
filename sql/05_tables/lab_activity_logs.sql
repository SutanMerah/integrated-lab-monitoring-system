CREATE TABLE lab_core.lab_activity_logs (
  log_id            NUMBER          NOT NULL,
  client_id         VARCHAR2(128),
  oracle_username   VARCHAR2(128)   NOT NULL,
  activity_type     VARCHAR2(64)    NOT NULL,
  description       VARCHAR2(4000),
  created_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  CONSTRAINT pk_lab_activity_logs PRIMARY KEY (log_id),
  CONSTRAINT fk_lab_activity_logs_client
    FOREIGN KEY (client_id)
    REFERENCES lab_core.lab_client_status (client_id)
);

COMMENT ON TABLE lab_core.lab_activity_logs IS
  'Immutable-style activity trail; oracle_username records DBMS session identity.';
