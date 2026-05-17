-- Requires: GRANT SELECT ON v_$session TO lab_core (run as SYSDBA — see sql/09_grants/dba_grants.sql)
CREATE OR REPLACE VIEW lab_core.v_oracle_db_sessions AS
SELECT
  s.sid,
  s.serial#,
  s.username AS oracle_username,
  s.status,
  s.module,
  s.action,
  s.machine,
  s.program,
  s.logon_time,
  s.last_call_et,
  s.sql_id
FROM v$session s
WHERE s.username IS NOT NULL
  AND s.type = 'USER';

COMMENT ON VIEW lab_core.v_oracle_db_sessions IS
  'Maps live Oracle DB sessions to application monitoring (native Oracle SESSION).';
