-- Foreign keys and command lifecycle consistency

SET DEFINE OFF;

ALTER TABLE lab_core.lab_command_queue
  MODIFY (
    command_id      CONSTRAINT nn_lab_command_queue_command_id NOT NULL,
    target_client   CONSTRAINT nn_lab_command_queue_target_client NOT NULL,
    issued_by       CONSTRAINT nn_lab_command_queue_issued_by NOT NULL,
    command_type    CONSTRAINT nn_lab_command_queue_command_type NOT NULL,
    command_status  CONSTRAINT nn_lab_command_queue_command_status NOT NULL,
    created_at      CONSTRAINT nn_lab_command_queue_created_at NOT NULL
  );

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_target_upper
    CHECK (target_client = UPPER(target_client));

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_issued_by_upper
    CHECK (issued_by = UPPER(issued_by));

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_ts_received
    CHECK (
      command_status = 'PENDING'
      OR received_at IS NOT NULL
    );

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_ts_finalized
    CHECK (
      command_status NOT IN ('EXECUTED', 'FAILED')
      OR executed_at IS NOT NULL
    );

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_ts_order
    CHECK (
      received_at IS NULL
      OR executed_at IS NULL
      OR executed_at >= received_at
    );

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT ck_lab_command_queue_failed_msg
    CHECK (
      command_status <> 'FAILED'
      OR error_message IS NOT NULL
    );

-- Replace base FK with referential action suited to terminal lifecycle
ALTER TABLE lab_core.lab_command_queue
  DROP CONSTRAINT fk_lab_command_queue_client;

ALTER TABLE lab_core.lab_command_queue
  ADD CONSTRAINT fk_lab_command_queue_client
    FOREIGN KEY (target_client)
    REFERENCES lab_core.lab_client_status (client_id)
    ON DELETE CASCADE;
