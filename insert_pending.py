import sys, os

# Add project path
sys.path.append(r'e:/Phyton/integrated-lab-monitoring-system')

from shared.database.session_manager import SessionManager
from shared.database.query_executor import QueryExecutor

def main():
    # Connect as client user
    sm = SessionManager()
    sm.connect('client_pc01', 'ChangeMe_PC01_1')
    qe = QueryExecutor(sm)

    # Insert a pending command
    insert_sql = """
    INSERT INTO lab_core.lab_command_queue
      (command_id, target_client, command_status, command_payload)
    VALUES
      (lab_core.seq_command_id.NEXTVAL, 'CLIENT_PC01', 'PENDING', 'test payload')
    """
    # Use the QueryExecutor's write method which handles commit internally
    qe.execute_write(insert_sql)

    # Verify insertion
    rows = qe.fetch_all("SELECT command_id, command_status FROM lab_core.lab_command_queue WHERE command_status='PENDING'")
    print('Pending rows after insert:', rows)

if __name__ == '__main__':
    main()
