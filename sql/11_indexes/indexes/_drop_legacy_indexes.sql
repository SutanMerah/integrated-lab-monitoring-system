-- Idempotent: remove indexes previously created in sql/05_tables (pre-11_indexes layout)
SET DEFINE OFF;

BEGIN
  FOR r IN (
    SELECT column_value AS index_name
      FROM TABLE(sys.odcivarchar2list(
        'IDX_LAB_CLIENT_STATUS_HB',
        'IDX_LAB_CLIENT_STATUS_STATUS',
        'IDX_LAB_COMMAND_QUEUE_TARGET_STATUS',
        'IDX_LAB_COMMAND_QUEUE_ISSUED_BY',
        'IDX_LAB_ACTIVITY_LOGS_CREATED',
        'IDX_LAB_ACTIVITY_LOGS_CLIENT',
        'IDX_LAB_SESSIONS_STATUS'
      ))
  ) LOOP
    BEGIN
      EXECUTE IMMEDIATE 'DROP INDEX lab_core.' || r.index_name;
    EXCEPTION
      WHEN OTHERS THEN
        IF SQLCODE NOT IN (-1418, -942) THEN
          RAISE;
        END IF;
    END;
  END LOOP;
END;
/
