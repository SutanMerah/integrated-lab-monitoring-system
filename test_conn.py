import oracledb

try:
    conn = oracledb.connect(
        user="client_pc01",
        password="ChangeMe_PC01_1",
        host="localhost",
        port=1521,
        service_name="FREEPDB1"
    )

    cursor = conn.cursor()
    cursor.execute("SELECT USER FROM DUAL")

    for row in cursor:
        print("Connected as:", row[0])

    conn.close()

except Exception as e:
    print("ERROR:", e)