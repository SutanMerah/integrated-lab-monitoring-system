-- Supplemental integrity for lab_client_status
-- Base PK/CK created in sql/05_tables/lab_client_status.sql

SET DEFINE OFF;

ALTER TABLE lab_core.lab_client_status
  MODIFY (
    client_id       CONSTRAINT nn_lab_client_status_client_id NOT NULL,
    status          CONSTRAINT nn_lab_client_status_status NOT NULL,
    session_status  CONSTRAINT nn_lab_client_status_session_status NOT NULL,
    oracle_username CONSTRAINT nn_lab_client_status_oracle_user NOT NULL,
    created_at      CONSTRAINT nn_lab_client_status_created_at NOT NULL,
    updated_at      CONSTRAINT nn_lab_client_status_updated_at NOT NULL
  );

ALTER TABLE lab_core.lab_client_status
  ADD CONSTRAINT ck_lab_client_status_client_id_upper
    CHECK (client_id = UPPER(client_id));

ALTER TABLE lab_core.lab_client_status
  ADD CONSTRAINT ck_lab_client_status_identity
    CHECK (client_id = oracle_username);

ALTER TABLE lab_core.lab_client_status
  ADD CONSTRAINT ck_lab_client_status_hb_when_online
    CHECK (
      status <> 'ONLINE'
      OR last_heartbeat IS NOT NULL
    );

COMMENT ON CONSTRAINT ck_lab_client_status_identity ON lab_core.lab_client_status IS
  'Application identity must match Oracle USER (client_id = oracle_username).';
