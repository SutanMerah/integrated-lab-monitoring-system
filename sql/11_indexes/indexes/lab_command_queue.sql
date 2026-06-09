-- sp_poll_client_commands:
--   WHERE target_client = :client AND command_status = 'PENDING' ORDER BY created_at
SET DEFINE OFF;

CREATE INDEX lab_core.idx_lab_command_queue_poll
  ON lab_core.lab_command_queue (target_client, command_status, created_at, command_id)
  COMPRESS 2
  TABLESPACE users;

-- sp_mark_command_* / FOR UPDATE BY command_id (PK covers single-row lock)

-- Admin dashboard: pending/received workload by status
CREATE INDEX lab_core.idx_lab_command_queue_admin_status
  ON lab_core.lab_command_queue (command_status, created_at DESC, target_client)
  COMPRESS 1
  TABLESPACE users;

-- Admin audit: commands issued per administrator
CREATE INDEX lab_core.idx_lab_command_queue_issued_by
  ON lab_core.lab_command_queue (issued_by, created_at DESC, command_id)
  TABLESPACE users;

-- v_command_queue_summary / history per terminal
CREATE INDEX lab_core.idx_lab_command_queue_target_history
  ON lab_core.lab_command_queue (target_client, created_at DESC, command_status)
  TABLESPACE users;

COMMENT ON INDEX lab_core.idx_lab_command_queue_poll IS
  'Primary client polling path (PENDING commands, FIFO by created_at).';

COMMENT ON INDEX lab_core.idx_lab_command_queue_admin_status IS
  'Admin monitoring of open commands by lifecycle status.';
