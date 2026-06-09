import os, sys
sys.path.append(r'e:/Phyton/integrated-lab-monitoring-system')

from shared.database.session_manager import SessionManager
from shared.database.query_executor import QueryExecutor
from student_client.constants import PROC_POLL

# Use environment variables if set, otherwise fallback to placeholder credentials
username = os.getenv('DB_USER') or 'STUDENT_USER'
password = os.getenv('DB_PASSWORD') or 'student_pwd'
dsn = f"{os.getenv('DB_HOST','localhost')}:{os.getenv('DB_PORT','1521')}/{os.getenv('DB_SERVICE','ORCLPDB1')}"

# Initialise SessionManager and open a session for the student user
session_manager = SessionManager()
session_manager.connect(username=username, password=password)
qe = QueryExecutor(session_manager)

# Poll commands via stored procedure
rows = qe.fetch_ref_cursor_procedure(PROC_POLL, [])
print('Poll rows:', rows)

# Show all commands that are in RECEIVED status
sql = "SELECT command_id, target_client, command_status FROM lab_core.lab_command_queue WHERE command_status='RECEIVED'"
rc = qe.fetch_all(sql)
print('Received rows:', rc)
