-- sp_update_client_heartbeat / sp_register_client_status: UPDATE ... WHERE client_id = :id
-- (uses PK idx on client_id via pk_lab_client_status)

-- sp_detect_offline_clients:
--   WHERE status = 'ONLINE' AND (last_heartbeat IS NULL OR last_heartbeat < :cutoff)
SET DEFINE OFF;

CREATE INDEX lab_core.idx_lab_client_status_offline_detect
  ON lab_core.lab_client_status (status, last_heartbeat)
  COMPRESS 1
  TABLESPACE users;

-- v_client_monitoring_dashboard / admin terminal list
CREATE INDEX lab_core.idx_lab_client_status_monitor
  ON lab_core.lab_client_status (status, session_status, last_heartbeat DESC, client_id)
  COMPRESS 2
  TABLESPACE users;

-- Stale heartbeat scans and sorting by last activity
CREATE INDEX lab_core.idx_lab_client_status_heartbeat
  ON lab_core.lab_client_status (last_heartbeat DESC, client_id)
  TABLESPACE users;

COMMENT ON INDEX lab_core.idx_lab_client_status_offline_detect IS
  'Supports JOB_DETECT_OFFLINE_CLIENTS and sp_detect_offline_clients.';

COMMENT ON INDEX lab_core.idx_lab_client_status_monitor IS
  'Supports admin dashboard client list and status filters.';
