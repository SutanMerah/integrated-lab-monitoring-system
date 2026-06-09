# Emergency Build Deployment Guide

## Features Implemented

### 1. Lock Violation Monitoring ✅
- **Fullscreen lock mode** with focus detection
- **Active window monitoring** detecting Alt+Tab, Escape, close attempts
- **Violation recording** to database with severity levels
- **Real-time violation events** sent to admin dashboard
- **Warning popups** displayed on client screen with violation count
- **Human-readable logs** in activity table

### 2. Admin Dashboard Redesign ✅
- **Client list** with enhanced columns including violation count
- **Online/offline status** indicators (existing)
- **Locked status** display (existing)
- **Violation count** column showing 🚨 count per client
- **Event timeline** in activity log (existing, now includes violations)
- **Human-readable notifications** for all events

### 3. Simple Lab Code System ✅
- **Admin creates LAB_CODE** via `sp_create_lab_code`
- **Client joins using LAB_CODE** via `sp_join_lab_code`
- **LAB_CODE columns** added to client_status, command_queue, lab_sessions
- **Filtering support** infrastructure ready
- **No user registration** - Oracle auth only
- **No RBAC changes** - preserves existing roles

## Database Migration (CRITICAL - RUN FIRST)

### Step 1: Connect as LAB_CORE owner

```sql
sqlplus lab_core/your_password@your_db
```

### Step 2: Run Migration Script

```sql
@sql/00_install/migrate_emergency_features.sql
```

This will:
- Create new sequences (lab_lock_violations, lab_codes)
- Create new tables (lab_lock_violations, lab_codes)  
- Alter existing tables to add lab_code column
- Create new procedures (sp_log_lock_violation, sp_get_client_violations, sp_create_lab_code, sp_join_lab_code)
- Grant permissions to admin/client roles
- Create indexes for performance

### Alternative: Manual Migration

If the script fails, run files in this order:

```sql
@sql/04_sequences/seq_lab_lock_violations.sql
@sql/04_sequences/seq_lab_codes.sql
@sql/05_tables/lab_lock_violations.sql
@sql/05_tables/lab_codes.sql
@sql/05_tables/_alter_add_lab_code.sql
@sql/07_procedures/sp_log_lock_violation.sql
@sql/07_procedures/sp_get_client_violations.sql
@sql/07_procedures/sp_create_lab_code.sql
@sql/07_procedures/sp_join_lab_code.sql
@sql/09_grants/grant_emergency_features.sql
```

## Python Client Updates

### No Additional Dependencies Required

All features use existing dependencies from `requirements.txt`.

### Files Changed/Added:

**Student Client:**
- `student_client/app.py` - Integrated enhanced lock screen
- `student_client/services/violation_monitoring_service.py` - NEW
- `student_client/ui/enhanced_lock_screen.py` - NEW  
- `student_client/services/student_runtime_service.py` - Added violation monitoring

**Admin Client:**
- `admin_client/ui/main_window.py` - Added violations column
- `admin_client/services/client_monitor_service.py` - Query violations

## Demo Workflow

### 1. Start Admin Client

```cmd
python run_admin.py
```

Login as admin user (e.g., LAB_ADMIN)

### 2. Create Lab Code

From SQL or later via UI:
```sql
DECLARE
  v_code_id NUMBER;
BEGIN
  lab_core.sp_create_lab_code(
    p_lab_code => 'DEMO2026',
    p_description => 'Emergency Demo Session',
    p_expires_hours => 4,
    p_code_id => v_code_id
  );
  DBMS_OUTPUT.PUT_LINE('Created code_id: ' || v_code_id);
END;
/
```

### 3. Start Student Client(s)

```cmd
python run_student.py
```

Login as student user (e.g., STUDENT01)

### 4. Demonstrate Features

**Lock Violation Monitoring:**
1. In admin dashboard, select client STUDENT01
2. Click "Lock" button
3. On student screen:
   - Fullscreen lock overlay appears
   - Warning message shows violation monitoring active
   - Try to press Escape, Alt+Tab, or close window
   - Violation count increments on screen
   - Each attempt is logged to database
4. In admin dashboard:
   - Violations column shows count (e.g., "3")
   - Activity log shows "LOCK_VIOLATION" entries
   - Real-time updates every 5 seconds

**Unlock:**
5. Click "Unlock" in admin dashboard
6. Student screen returns to normal
7. Violation count preserved in database for review

### 5. View Violation History

Query all violations:
```sql
SELECT * FROM lab_core.lab_lock_violations ORDER BY created_at DESC;
```

Get violation summary per client:
```sql
DECLARE
  v_cursor SYS_REFCURSOR;
  v_client_id VARCHAR2(128);
  v_total NUMBER;
  v_critical NUMBER;
  v_warning NUMBER;
  v_lastCREATE  TIMESTAMP;
BEGIN
  lab_core.sp_get_client_violations(NULL, v_cursor);
  LOOP
    FETCH v_cursor INTO v_client_id, v_total, v_critical, v_warning, v_last;
    EXIT WHEN v_cursor%NOTFOUND;
    DBMS_OUTPUT.PUT_LINE(v_client_id || ': ' || v_total || ' violations');
  END LOOP;
  CLOSE v_cursor;
END;
/
```

## Testing Checklist

- [ ] Database migration completed without errors
- [ ] Admin client starts and connects
- [ ] Student client starts and connects
- [ ] Admin can see student in client list
- [ ] Lock command works (student screen locks)
- [ ] Violation detection works (Escape, Alt+Tab, close attempts)
- [ ] Violation count increments on student screen
- [ ] Violations appear in admin dashboard
- [ ] Activity log shows LOCK_VIOLATION entries
- [ ] Unlock command works (student screen unlocks)
- [ ] Violation data persists in database

## Troubleshooting

### Migration Errors

**Error: ORA-00942: table or view does not exist**
- Ensure running as lab_core owner
- Check if tables already exist: `SELECT * FROM tab WHERE tname LIKE 'LAB_%';`

**Error: ORA-01430: column being added already exists**
- Tables may have been partially altered
- Check: `DESC lab_core.lab_client_status` to see if lab_code column exists
- If exists, skip `_alter_add_lab_code.sql`

### Python Errors

**ImportError: cannot import name 'EnhancedLockScreenController'**
- Ensure all new files are created
- Check indentation in Python files
- Try restarting the Python process

**Database connection errors**
- Verify .env file configuration
- Test with: `python test_conn.py`
- Ensure lab_client_role/lab_admin_role have correct grants

### Violation Logging Not Working

**Violations don't appear in database:**
- Check grants: `GRANT EXECUTE ON lab_core.sp_log_lock_violation TO lab_client_role;`
- Check client_id matches: Should be uppercase Oracle username
- View logs: Check `logs/student_client.log` for errors

## Performance Notes

- Violations logged asynchronously (non-blocking)
- Focus monitoring checks every 1 second
- Admin  dashboard refreshes every 5 seconds
- Indexes created on high-traffic columns
- No significant performance impact expected

## Known Limitations

1. **UI Lock Only**: Lock screen is tkinter-based, not OS-level
2. **No Historical Filtering**: Lab code filtering not yet implemented in polling
3. **Basic UI**: Lab code management requires SQL, no admin UI yet
4. **English Only**: No internationalization

## Next Steps for Production

1. Add lab code UI in admin dashboard
2. Implement lab_code filtering in sp_poll_client_commands
3. Add violation severity escalation rules
4. Create violation report/export functionality
5. Add lab code session grouping in dashboard
6. Implement automatic code expiration cleanup

## Support

For issues during demo:
1. Check `logs/student_client.log` and `logs/admin_client.log`
2. Query activity log: `SELECT * FROM lab_core.lab_activity_logs ORDER BY created_at DESC FETCH FIRST 50 ROWS ONLY;`
3. Check client status: `SELECT * FROM lab_core.v_client_dashboard;`
4. Verify procedures exist: `SELECT object_name FROM user_objects WHERE object_type='PROCEDURE' AND object_name LIKE '%LOCK%';`
