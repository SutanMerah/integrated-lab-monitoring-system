import sys
import os

# Add project root to sys.path
sys.path.append(r'e:/Phyton/integrated-lab-monitoring-system')

from shared.database.session_manager import SessionManager
from shared.database.query_executor import QueryExecutor
from shared.database.oracle_connection import fetch_session_user

# Credentials that are known to work (from test_conn.py)
USERNAME = 'client_pc01'
PASSWORD = 'ChangeMe_PC01_1'

# Open session
session_manager = SessionManager()
session_manager.connect(USERNAME, PASSWORD)

qe = QueryExecutor(session_manager)

# 1. Show all commands with status RECEIVED
received = qe.fetch_all(
    "SELECT command_id, target_client, command_status FROM lab_core.lab_command_queue WHERE command_status='RECEIVED'"
)
print('Received rows:', received)

# 2. Show the session user as returned by fn_session_user()
conn = session_manager.get_connection()
print('fn_session_user():', fetch_session_user(conn))
