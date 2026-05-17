-- =============================================================================
-- VPD: enforce row isolation — clients see only their Oracle USER rows.
-- ADMIN_ROLE sessions bypass predicates. Run as LAB_CORE.
-- =============================================================================

CREATE OR REPLACE FUNCTION lab_core.fn_vpd_client_access (
  p_schema IN VARCHAR2,
  p_object IN VARCHAR2
) RETURN VARCHAR2
AS
  l_admin NUMBER;
BEGIN
  SELECT COUNT(*)
    INTO l_admin
    FROM session_roles
   WHERE role = 'ADMIN_ROLE';

  IF l_admin > 0 THEN
    RETURN NULL;
  END IF;

  IF p_object = 'LAB_CLIENT_STATUS' THEN
    RETURN 'client_id = SYS_CONTEXT(''USERENV'', ''SESSION_USER'')';
  ELSIF p_object = 'LAB_COMMAND_QUEUE' THEN
    RETURN 'target_client = SYS_CONTEXT(''USERENV'', ''SESSION_USER'')';
  ELSIF p_object = 'LAB_ACTIVITY_LOGS' THEN
    RETURN 'client_id = SYS_CONTEXT(''USERENV'', ''SESSION_USER'') OR client_id IS NULL';
  ELSIF p_object = 'LAB_SESSIONS' THEN
    RETURN 'client_id = SYS_CONTEXT(''USERENV'', ''SESSION_USER'') OR client_id IS NULL';
  END IF;

  RETURN '1=0';
END fn_vpd_client_access;
/

BEGIN
  DBMS_RLS.ADD_POLICY(
    object_schema   => 'LAB_CORE',
    object_name     => 'LAB_CLIENT_STATUS',
    policy_name     => 'POL_CLIENT_STATUS_ISOLATION',
    function_schema => 'LAB_CORE',
    policy_function => 'FN_VPD_CLIENT_ACCESS',
    statement_types => 'SELECT,INSERT,UPDATE,DELETE',
    update_check    => TRUE
  );

  DBMS_RLS.ADD_POLICY(
    object_schema   => 'LAB_CORE',
    object_name     => 'LAB_COMMAND_QUEUE',
    policy_name     => 'POL_COMMAND_QUEUE_ISOLATION',
    function_schema => 'LAB_CORE',
    policy_function => 'FN_VPD_CLIENT_ACCESS',
    statement_types => 'SELECT,INSERT,UPDATE',
    update_check    => TRUE
  );

  DBMS_RLS.ADD_POLICY(
    object_schema   => 'LAB_CORE',
    object_name     => 'LAB_ACTIVITY_LOGS',
    policy_name     => 'POL_ACTIVITY_LOGS_ISOLATION',
    function_schema => 'LAB_CORE',
    policy_function => 'FN_VPD_CLIENT_ACCESS',
    statement_types => 'SELECT,INSERT'
  );

  DBMS_RLS.ADD_POLICY(
    object_schema   => 'LAB_CORE',
    object_name     => 'LAB_SESSIONS',
    policy_name     => 'POL_LAB_SESSIONS_ISOLATION',
    function_schema => 'LAB_CORE',
    policy_function => 'FN_VPD_CLIENT_ACCESS',
    statement_types => 'SELECT,INSERT,UPDATE'
  );
END;
/

PROMPT VPD policies applied.
