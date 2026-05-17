-- =============================================================================
-- Oracle USER accounts (DBMS authentication — NOT tbl_users)
-- Run as SYSDBA. Replace passwords and usernames per deployment.
-- Application identity == Oracle SESSION_USER (one session per login).
-- =============================================================================

PROMPT Creating example Oracle application users ...

-- Administrator (human operator)
CREATE USER admin_lab IDENTIFIED BY "ChangeMe_Admin_1"
  DEFAULT TABLESPACE users
  TEMPORARY TABLESPACE temp
  QUOTA 0 ON users;

GRANT CREATE SESSION TO admin_lab;
GRANT admin_role TO admin_lab;
ALTER USER admin_lab DEFAULT ROLE admin_role;
ALTER USER admin_lab ACCOUNT UNLOCK;

-- Lab terminal clients (map 1:1 — client_id = Oracle username)
CREATE USER client_pc01 IDENTIFIED BY "ChangeMe_PC01_1"
  DEFAULT TABLESPACE users
  TEMPORARY TABLESPACE temp
  QUOTA 0 ON users;

GRANT CREATE SESSION TO client_pc01;
GRANT client_role TO client_pc01;
ALTER USER client_pc01 DEFAULT ROLE client_role;
ALTER USER client_pc01 ACCOUNT UNLOCK;

CREATE USER client_pc02 IDENTIFIED BY "ChangeMe_PC02_1"
  DEFAULT TABLESPACE users
  TEMPORARY TABLESPACE temp
  QUOTA 0 ON users;

GRANT CREATE SESSION TO client_pc02;
GRANT client_role TO client_pc02;
ALTER USER client_pc02 DEFAULT ROLE client_role;
ALTER USER client_pc02 ACCOUNT UNLOCK;

-- Optional: read-only auditor / lecturer (monitoring views only)
-- CREATE USER dosen_audit IDENTIFIED BY "ChangeMe_Audit_1" ...;
-- GRANT CREATE SESSION TO dosen_audit;
-- GRANT SELECT on monitoring views after install (see sql/09_grants/privileges.sql)

PROMPT Example users created. Each client PC should have a dedicated Oracle USER.
