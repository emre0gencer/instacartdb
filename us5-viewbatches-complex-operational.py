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
    for r in cur.fetchall():
        print(r)

def view_batches(shopper_id):
    """
    US5 — View Batches (Complex Operational)

    Show all unassigned batches (shopper_id IS NULL),
    with:
        - Order ID
        - Store Name
        - Item Count (via OrderItem)
        - Estimated Payout
        - Distance
    """

    print("\n==============================")
    print("US5 — View Batches (Complex Operational)")
    print("==============================")
    print(f"Shopper {shopper_id} viewing available batches.\n")

    conn = get_connection()
    cur = conn.cursor()

    show_table(cur, "Batch")
    show_table(cur, "Orders")
    show_table(cur, "OrderItem")
    show_table(cur, "Store")

    sql = """
        SELECT 
            b.batch_id,
            b.order_id,
            s.store_name,
            COALESCE(SUM(oi.quantity), 0) AS item_count,
            b.estimated_payout,
            b.distance
        FROM Batch b
        JOIN Orders o ON b.order_id = o.order_id
        JOIN Store s ON o.store_id = s.store_id
        LEFT JOIN OrderItem oi ON b.order_id = oi.order_id
        WHERE b.shopper_id IS NULL
        GROUP BY b.batch_id, b.order_id, s.store_name, b.estimated_payout, b.distance
        ORDER BY b.estimated_payout DESC;
    """

    print("\nExecuting SQL:\n")
    print(sql)

    cur.execute(sql)
    rows = cur.fetchall()

    print("\n---- Available Batches ----")
    if not rows:
        print("No available batches.\n")
    else:
        for batch_id, order_id, store, item_count, payout, distance in rows:
            print(f"\nBatch #{batch_id}")
            print(f"  Order:          {order_id}")
            print(f"  Store:          {store}")
            print(f"  Items:          {item_count}")
            print(f"  Estimated Pay:  ${payout}")
            print(f"  Distance:       {distance} miles")

    print("\nUS5 execution complete.\n")

    cur.close()
    conn.close()

if __name__ == "__main__":
    view_batches(10)
