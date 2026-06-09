-- =============================================================================
-- Grant EXECUTE on the recovery procedure to the appropriate roles.
-- =============================================================================

GRANT EXECUTE ON lab_core.sp_recover_stale_commands TO admin_role;
GRANT EXECUTE ON lab_core.sp_recover_stale_commands TO client_role;
