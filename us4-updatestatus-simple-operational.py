import psycopg2

def get_connection():
    return psycopg2.connect(
        dbname="project",
        user="isdb",
        password="isdbpass",
        host="localhost"
    )

def show_table(cur, table_name):
    print(f"\n---- {table_name} ----")
    cur.execute(f"SELECT * FROM {table_name} ORDER BY 1;")
    rows = cur.fetchall()
    for r in rows:
        print(r)

def update_shopper_status(shopper_id, new_status):
    """
    US4 — Update Status (Simple Operational)
    Set a shopper's status to 'Offline' or 'Available'.
    """

    print("\n==============================")
    print("US4 — Update Shopper Status (Simple Operational)")
    print("==============================")
    print(f"Shopper ID: {shopper_id}")
    print(f"New Status: {new_status}\n")

    conn = get_connection()
    cur = conn.cursor()
    show_table(cur, "Shopper")
    sql = """
        UPDATE Shopper
        SET status = %s
        WHERE shopper_id = %s;
    """

    print("\nExecuting SQL:\n")
    print(sql)

    cur.execute(sql, (new_status, shopper_id))
    conn.commit()

    print("\nStatus successfully updated!\n")
    show_table(cur, "Shopper")

    cur.close()
    conn.close()
    print("\nUS4 execution complete.\n")

if __name__ == "__main__":
    # Example: Set shopper 10 (John Doe) to Offline
    update_shopper_status(10, "Offline")
