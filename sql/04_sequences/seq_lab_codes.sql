CREATE SEQUENCE lab_core.seq_lab_codes
  START WITH 1
  INCREMENT BY 1
  NOCACHE
  NOCYCLE;

COMMENT ON SEQUENCE lab_core.seq_lab_codes IS
  'Primary key generator for lab_codes table';
