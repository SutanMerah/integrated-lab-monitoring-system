-- Emergency migration: Add lock violation monitoring and lab code system
-- Run as lab_core owner

SET SERVEROUTPUT ON;

WHENEVER SQLERROR CONTINUE;

PROMPT ===================================
PROMPT  EMERGENCY FEATURE MIGRATION
PROMPT ===================================

PROMPT
PROMPT Creating sequences...
@@../04_sequences/seq_lab_lock_violations.sql
@@../04_sequences/seq_lab_codes.sql

PROMPT
PROMPT Creating tables...
@@../05_tables/lab_lock_violations.sql
@@../05_tables/lab_codes.sql

PROMPT
PROMPT Altering existing tables for lab_code support...
@@../05_tables/_alter_add_lab_code.sql

PROMPT
PROMPT Creating procedures...
@@../07_procedures/sp_log_lock_violation.sql
@@../07_procedures/sp_get_client_violations.sql
@@../07_procedures/sp_create_lab_code.sql
@@../07_procedures/sp_join_lab_code.sql

PROMPT
PROMPT Granting permissions...
-- Grant to admin role
GRANT EXECUTE ON lab_core.sp_log_lock_violation TO lab_admin_role;
GRANT EXECUTE ON lab_core.sp_get_client_violations TO lab_admin_role;
GRANT EXECUTE ON lab_core.sp_create_lab_code TO lab_admin_role;
GRANT EXECUTE ON lab_core.sp_join_lab_code TO lab_admin_role;

GRANT SELECT ON lab_core.lab_lock_violations TO lab_admin_role;
GRANT SELECT ON lab_core.lab_codes TO lab_admin_role;

-- Grant to client role
GRANT EXECUTE ON lab_core.sp_log_lock_violation TO lab_client_role;
GRANT EXECUTE ON lab_core.sp_join_lab_code TO lab_client_role;

PROMPT
PROMPT Creating indexes...
CREATE INDEX lab_core.idx_lock_viol_client ON lab_core.lab_lock_violations(client_id, created_at DESC);
CREATE INDEX lab_core.idx_lock_viol_command ON lab_core.lab_lock_violations(command_id);
CREATE INDEX lab_core.idx_lock_viol_severity ON lab_core.lab_lock_violations(severity, created_at DESC);
CREATE INDEX lab_core.idx_lab_codes_status ON lab_core.lab_codes(status, expires_at);
CREATE INDEX lab_core.idx_client_status_lab_code ON lab_core.lab_client_status(lab_code);
CREATE INDEX lab_core.idx_command_queue_lab_code ON lab_core.lab_command_queue(lab_code);

PROMPT
PROMPT ===================================
PROMPT  MIGRATION COMPLETE
PROMPT ===================================
PROMPT
PROMPT Summary:
PROMPT - Lock violation tracking system installed
PROMPT - Lab code grouping system installed
PROMPT - Procedures and grants configured
PROMPT - Indexes created
PROMPT
PROMPT Next steps:
PROMPT 1. Restart Python clients to use new features
PROMPT 2. Create lab codes using sp_create_lab_code
PROMPT 3. Monitor violations in admin dashboard
PROMPT
