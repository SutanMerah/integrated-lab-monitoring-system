-- Run as SYSDBA after install_lab_core.sql
WHENEVER SQLERROR EXIT SQL.SQLCODE
@@../03_users/oracle_users.example.sql
