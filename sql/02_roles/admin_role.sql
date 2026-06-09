-- =============================================================================
-- ADMIN_ROLE — administrator desktop client privileges (Oracle ROLE)
-- Run as SYSDBA or LAB_CORE after objects exist; re-run grants after install.
-- =============================================================================

PROMPT Creating role ADMIN_ROLE ...

CREATE ROLE admin_role;

-- Session capability only; object privileges are granted in sql/09_grants/
GRANT CREATE SESSION TO admin_role;

--COMMENT ON ROLE admin_role IS
 -- 'Lab monitoring administrators: monitor clients, enqueue commands, manage lab sessions.';
