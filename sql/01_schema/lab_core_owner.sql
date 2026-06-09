-- =============================================================================
-- LAB_CORE schema owner (run as SYSDBA or privileged DBA)
-- Authentication remains Oracle USER-based; no application user tables.
-- =============================================================================

PROMPT Creating schema owner LAB_CORE ...

CREATE USER lab_core IDENTIFIED BY "ChangeMe_LabCore_Owner_1"
  DEFAULT TABLESPACE users
  TEMPORARY TABLESPACE temp
  QUOTA UNLIMITED ON users;

GRANT CREATE SESSION TO lab_core;
GRANT CREATE TABLE TO lab_core;
GRANT CREATE VIEW TO lab_core;
GRANT CREATE SEQUENCE TO lab_core;
GRANT CREATE PROCEDURE TO lab_core;
GRANT CREATE TRIGGER TO lab_core;
GRANT CREATE JOB TO lab_core;

GRANT CREATE TYPE TO lab_core;

-- Required for DBMS_SCHEDULER jobs owned by LAB_CORE
GRANT CREATE ANY JOB TO lab_core;
GRANT MANAGE SCHEDULER TO lab_core;

-- Required for DBMS_RLS usage in LAB_CORE-owned objects
GRANT EXECUTE ON DBMS_RLS TO lab_core;

ALTER USER lab_core DEFAULT ROLE ALL;
ALTER USER lab_core ACCOUNT UNLOCK;

PROMPT LAB_CORE owner created. Change the default password before deployment.
