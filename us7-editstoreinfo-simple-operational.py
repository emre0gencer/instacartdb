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

def edit_store_info(store_id, new_address=None, new_hours=None, new_contact=None):
    """
    US7 — Edit Store Information (Simple Operational)

    Retailer updates store attributes such as:
        - address
        - open_hours
        - contact_info

    Only updates values that are provided (not None).
    """

    print("\n==============================")
    print("US7 — Edit Store Information (Simple Operational)")
    print("==============================")
    print(f"Store ID: {store_id}\n")

    conn = get_connection()
    cur = conn.cursor()
    show_table(cur, "Store")
    updates = []
    params = []

    if new_address is not None:
        updates.append("address = %s")
        params.append(new_address)

    if new_hours is not None:
        updates.append("open_hours = %s")
        params.append(new_hours)

    if new_contact is not None:
        updates.append("contact_info = %s")
        params.append(new_contact)

    if not updates:
        print("No fields to update. Exiting...\n")
        return

    sql = f"""
        UPDATE Store
        SET {", ".join(updates)}
        WHERE store_id = %s;
    """

    params.append(store_id)

    print("\nExecuting SQL:\n")
    print(sql)

    cur.execute(sql, params)
    conn.commit()

    print("\nStore information successfully updated!\n")
    show_table(cur, "Store")

    cur.close()
    conn.close()
    print("\nUS7 execution complete.\n")

if __name__ == "__main__":
    edit_store_info(
        store_id=101,
        new_hours="9am-11pm",
        new_contact="412-555-5555"
    )
