-- Shared security helpers: enforce Oracle USER identity, no shared-session bypass.
CREATE OR REPLACE PACKAGE lab_core.pkg_lab_security AS
  FUNCTION fn_session_user RETURN VARCHAR2;
  FUNCTION fn_is_admin_session RETURN BOOLEAN;
  PROCEDURE pr_assert_admin;
  PROCEDURE pr_assert_client_self(p_client_id IN VARCHAR2);
  PROCEDURE pr_assert_client_exists(p_client_id IN VARCHAR2);
END pkg_lab_security;
/

CREATE OR REPLACE PACKAGE BODY lab_core.pkg_lab_security AS

  FUNCTION fn_session_user RETURN VARCHAR2 IS
  BEGIN
    RETURN UPPER(SYS_CONTEXT('USERENV', 'SESSION_USER'));
  END fn_session_user;

  FUNCTION fn_is_admin_session RETURN BOOLEAN IS
    l_has_admin NUMBER;
  BEGIN
    SELECT COUNT(*)
      INTO l_has_admin
      FROM session_roles
     WHERE role = 'ADMIN_ROLE';
    RETURN l_has_admin > 0;
  END fn_is_admin_session;

  PROCEDURE pr_assert_admin IS
  BEGIN
    IF NOT fn_is_admin_session THEN
      RAISE_APPLICATION_ERROR(
        -20010,
        'ADMIN_ROLE required. Operation denied for Oracle user '
        || fn_session_user
      );
    END IF;
  END pr_assert_admin;

  PROCEDURE pr_assert_client_self(p_client_id IN VARCHAR2) IS
  BEGIN
    IF UPPER(p_client_id) <> fn_session_user THEN
      RAISE_APPLICATION_ERROR(
        -20011,
        'Privilege violation: client may only act as own Oracle USER ('
        || fn_session_user || ').'
      );
    END IF;
  END pr_assert_client_self;

  PROCEDURE pr_assert_client_exists(p_client_id IN VARCHAR2) IS
    l_cnt NUMBER;
  BEGIN
    SELECT COUNT(*)
      INTO l_cnt
      FROM lab_core.lab_client_status
     WHERE client_id = UPPER(p_client_id);
    IF l_cnt = 0 THEN
      RAISE_APPLICATION_ERROR(-20012, 'Unknown client_id: ' || p_client_id);
    END IF;
  END pr_assert_client_exists;

END pkg_lab_security;
/
