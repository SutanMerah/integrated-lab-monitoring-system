-- =============================================================================
-- Integrated Lab Monitoring System — Oracle foundation install
--
-- Usage (SQL*Plus / SQLcl):
--   sqlplus sys@//host:port/service as sysdba
--   @sql/00_install/install_lab_core.sql
--
-- Order: DBA objects → LAB_CORE DDL → grants → scheduler
-- Authentication: Oracle USER only (no tbl_users).
-- =============================================================================

WHENEVER SQLERROR EXIT SQL.SQLCODE
SET ECHO ON
SET DEFINE OFF

PROMPT ===== [1/10] LAB_CORE schema owner (SYSDBA) =====
@@../01_schema/lab_core_owner.sql

PROMPT ===== [2/10] Roles (SYSDBA) =====
@@../02_roles/admin_role.sql
@@../02_roles/client_role.sql

PROMPT ===== [3/10] DBA grants for monitoring views =====
@@../09_grants/dba_grants.sql

--CONNECT lab_core/"ChangeMe_LabCore_Owner_1"

PROMPT ===== Install complete =====
PROMPT Next: run sql/00_install/install_lab_core_objects.sql as lab_core; Pass:ChangeMe_LabCore_Owner_1;