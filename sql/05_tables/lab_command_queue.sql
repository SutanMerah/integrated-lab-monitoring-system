CREATE TABLE lab_core.lab_command_queue (
  command_id        NUMBER          NOT NULL,
  target_client     VARCHAR2(128)   NOT NULL,
  issued_by         VARCHAR2(128)   NOT NULL,
  command_type      VARCHAR2(32)    NOT NULL,
  command_status    VARCHAR2(32)    DEFAULT 'PENDING' NOT NULL,
  error_message     VARCHAR2(4000),
  created_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  received_at       TIMESTAMP(6) WITH TIME ZONE,
  executed_at       TIMESTAMP(6) WITH TIME ZONE,
  CONSTRAINT pk_lab_command_queue PRIMARY KEY (command_id),
  CONSTRAINT fk_lab_command_queue_client
    FOREIGN KEY (target_client)
    REFERENCES lab_core.lab_client_status (client_id),
  CONSTRAINT ck_lab_command_queue_type
    CHECK (command_type IN ('LOCK', 'UNLOCK', 'START_SESSION', 'END_SESSION')),
  CONSTRAINT ck_lab_command_queue_status
    CHECK (command_status IN ('PENDING', 'RECEIVED', 'EXECUTED', 'FAILED'))
);

COMMENT ON TABLE lab_core.lab_command_queue IS
  'Admin-issued commands; lifecycle PENDING → RECEIVED → EXECUTED | FAILED.';
