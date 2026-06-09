import sys, os

# Add project path
sys.path.append(r'e:/Phyton/integrated-lab-monitoring-system')

from shared.database.session_manager import SessionManager
from shared.database.query_executor import QueryExecutor
from shared.database.oracle_connection import fetch_session_user


def main():
    # Connect as client user (CLIENT_PC01)
    sm = SessionManager()
    sm.connect('client_pc01', 'ChangeMe_PC01_1')
    qe = QueryExecutor(sm)

    # Show current session user
    conn = sm.get_connection()
    print('session_user:', fetch_session_user(conn))

    # Query entire command queue
    sql = (
        "SELECT command_id, target_client, command_type, command_status, created_at "
        "FROM lab_core.lab_command_queue ORDER BY command_id"
    )
    rows = qe.fetch_all(sql)
    print('lab_command_queue rows:')
    for row in rows:
        print(row)


if __name__ == '__main__':
    main()
