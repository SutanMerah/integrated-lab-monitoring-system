-- Simple lab code system for grouping sessions
CREATE TABLE lab_core.lab_codes (
  code_id           NUMBER          NOT NULL,
  lab_code          VARCHAR2(32)    NOT NULL,
  description       VARCHAR2(256),
  created_by        VARCHAR2(128)   NOT NULL,
  created_at        TIMESTAMP(6) WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  expires_at        TIMESTAMP(6) WITH TIME ZONE,
  status            VARCHAR2(32)    DEFAULT 'ACTIVE' NOT NULL,
  CONSTRAINT pk_lab_codes PRIMARY KEY (code_id),
  CONSTRAINT uk_lab_codes_code UNIQUE (lab_code),
  CONSTRAINT ck_lab_codes_status CHECK (status IN ('ACTIVE', 'EXPIRED', 'DISABLED'))
);

COMMENT ON TABLE lab_core.lab_codes IS
  'Lab session codes for grouping client connections';
