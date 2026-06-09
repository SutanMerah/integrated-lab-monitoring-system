CREATE SEQUENCE lab_core.seq_lab_lock_violations
  START WITH 1
  INCREMENT BY 1
  NOCACHE
  NOCYCLE;

COMMENT ON SEQUENCE lab_core.seq_lab_lock_violations IS
  'Primary key generator for lab_lock_violations table';
