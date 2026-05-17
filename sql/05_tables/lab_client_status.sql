-- Terminal registry and heartbeat state (client_id == Oracle USER name)
CREATE TABLE lab_core.lab_client_status (
  client_id         VARCHAR2(128)   NOT NULL,
  client_name       VARCHAR2(256),
  status            VARCHAR2(32)    DEFAULT 'OFFLINE' NOT NULL,
  last_heartbeat    TIMESTAMP(6) WITH TIME ZONE,
  session_status    VARCHAR2(32)    DEFAULT 'DISCONNECTED' NOT NULL,
  ip_address        VARCHAR2(45),
  oracle_username   VARCHAR2(128)   NOT NULL,
  created_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  updated_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  CONSTRAINT pk_lab_client_status PRIMARY KEY (client_id),
  CONSTRAINT ck_lab_client_status_status
    CHECK (status IN ('ONLINE', 'OFFLINE', 'LOCKED', 'UNLOCKED')),
  CONSTRAINT ck_lab_client_status_session_status
    CHECK (session_status IN ('CONNECTED', 'DISCONNECTED', 'LAB_SESSION_ACTIVE')),
  CONSTRAINT ck_lab_client_status_oracle_user
    CHECK (oracle_username = UPPER(oracle_username))
);

COMMENT ON TABLE lab_core.lab_client_status IS
  'Per-terminal status; client_id must match the authenticated Oracle USER.';
