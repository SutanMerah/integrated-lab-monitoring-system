-- =============================================================================
-- Index to support sp_recover_stale_commands
-- Improves the query that selects commands in RECEIVED state older than a
-- configurable threshold.
-- Columns: command_status, received_at
-- =============================================================================

CREATE INDEX idx_lab_command_queue_status_received ON lab_core.lab_command_queue (
    command_status,
    received_at
);
