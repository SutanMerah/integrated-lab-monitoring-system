-- Grants for emergency features

-- Lock violations
GRANT SELECT ON lab_core.lab_lock_violations TO lab_admin_role;
GRANT SELECT ON lab_core.lab_lock_violations TO lab_client_role;
GRANT EXECUTE ON lab_core.sp_log_lock_violation TO lab_admin_role;
GRANT EXECUTE ON lab_core.sp_log_lock_violation TO lab_client_role;
GRANT EXECUTE ON lab_core.sp_get_client_violations TO lab_admin_role;

-- Lab codes
GRANT SELECT ON lab_core.lab_codes TO lab_admin_role;
GRANT SELECT ON lab_core.lab_codes TO lab_client_role;
GRANT EXECUTE ON lab_core.sp_create_lab_code TO lab_admin_role;
GRANT EXECUTE ON lab_core.sp_join_lab_code TO lab_client_role;
GRANT SELECT ON lab_core.seq_lab_lock_violations TO lab_admin_role;
GRANT SELECT ON lab_core.seq_lab_codes TO lab_admin_role;
