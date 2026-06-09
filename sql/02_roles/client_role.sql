-- =============================================================================
-- CLIENT_ROLE — student / lab terminal desktop client privileges (Oracle ROLE)
-- Run as SYSDBA or LAB_CORE after objects exist; re-run grants after install.
-- =============================================================================

PROMPT Creating role CLIENT_ROLE ...

CREATE ROLE client_role;

GRANT CREATE SESSION TO client_role;

--COMMENT ON ROLE client_role IS
 -- 'Lab terminal clients: heartbeat, poll own commands, update own client status.';
