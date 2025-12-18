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

def update_delivery_address(customer_id, new_address):
    """
    US2 — Update Delivery Address (Simple Operational)
    Updates the delivery_address of the customer's active order.
    """

    print("\n==============================")
    print("US2 — Update Delivery Address (Simple Operational)")
    print("==============================")
    print(f"Customer {customer_id} → New address: '{new_address}'\n")

    conn = get_connection()
    cur = conn.cursor()

    show_table(cur, "Orders")

    find_sql = """
        SELECT order_id
        FROM Orders
        WHERE customer_id = %s
          AND order_status = 'in-progress'
        LIMIT 1;
    """

    print("\nExecuting SQL to find active order:\n")
    print(find_sql)

    cur.execute(find_sql, (customer_id,))
    result = cur.fetchone()

    if result is None:
        print("\nNo active order found for this customer — nothing to update.\n")
        cur.close()
        conn.close()
        return

    order_id = result[0]
    print(f"\nActive order found: Order #{order_id}")

    update_sql = """
        UPDATE Orders
        SET delivery_address = %s
        WHERE order_id = %s;
    """

    print("\nExecuting SQL to update delivery address:\n")
    print(update_sql)

    cur.execute(update_sql, (new_address, order_id))
    conn.commit()

    print("\nAddress successfully updated!\n")

    show_table(cur, "Orders")

    cur.close()
    conn.close()
    print(f"\nUS2 execution complete. Address of the active order of customer {customer_id} was updated.")

if __name__ == "__main__":
    # Customer 1 has active order 1015 in my csv, so this should update the delivery address.
    update_delivery_address(1, "5000 Forbes Ave, Pittsburgh PA")
