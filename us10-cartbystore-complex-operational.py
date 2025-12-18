import psycopg2

def get_connection():
    return psycopg2.connect(
        dbname="project",
        user="isdb",
        password="isdbpass",
        host="localhost"
    )

def show_table(cur, name):
    print(f"\n---- {name} ----")
    cur.execute(f"SELECT * FROM {name} ORDER BY 1;")
    for row in cur.fetchall():
        print(row)

def view_cart_by_store(customer_id):
    """
    US10 — View Cart by Store (Complex Operational)

    Show:
        - All items in the customer's active cart
        - Grouped by store
        - Item quantity, per-item price, extended price
        - Subtotal per store
    """

    print("\n==============================")
    print("US10 — View Cart by Store (Complex Operational)")
    print("==============================")
    print(f"Customer ID: {customer_id}\n")

    conn = get_connection()
    cur = conn.cursor()

    show_table(cur, "Cart")
    show_table(cur, "CartItem")
    show_table(cur, "Item")
    show_table(cur, "Inventory")
    show_table(cur, "Store")

    print("\nFinding active cart...\n")

    find_cart_sql = """
        SELECT cart_id
        FROM Cart
        WHERE customer_id = %s
          AND is_active = TRUE
        LIMIT 1;
    """

    print(find_cart_sql)
    cur.execute(find_cart_sql, (customer_id,))
    row = cur.fetchone()

    if not row:
        print("\nNo active cart found.\n")
        return

    cart_id = row[0]
    print(f"\nActive cart found: Cart #{cart_id}\n")

    sql = """
        SELECT 
            s.store_id,
            s.store_name,
            i.item_id,
            i.item_name,
            ci.quantity,
            inv.price,
            (ci.quantity * inv.price) AS line_total
        FROM CartItem ci
        JOIN Item i ON ci.item_id = i.item_id
        JOIN Store s ON ci.store_id = s.store_id
        JOIN Inventory inv 
            ON ci.store_id = inv.store_id
           AND ci.item_id = inv.item_id
        WHERE ci.cart_id = %s
        ORDER BY s.store_id, i.item_name;
    """

    print("\nExecuting SQL to retrieve cart items:\n")
    print(sql)

    cur.execute(sql, (cart_id,))
    rows = cur.fetchall()

    if not rows:
        print("Cart is empty.\n")
        return

    print("\n================ CART DETAILS BY STORE ================\n")

    current_store = None
    store_subtotal = 0

    for store_id, store_name, item_id, item_name, qty, price, line_total in rows:
        if current_store != store_id:
            if current_store is not None:
                print(f"  ➤ Store Subtotal: ${store_subtotal}\n")

            print(f"STORE: {store_name} (ID {store_id})")
            print("-------------------------------------")
            store_subtotal = 0
            current_store = store_id

        print(f"  {item_name}  x{qty} @ ${price}  →  ${line_total}")
        store_subtotal += line_total

    print(f"  ➤ Store Subtotal: ${store_subtotal}\n")

    cur.close()
    conn.close()

    print("\nUS10 execution complete.\n")

if __name__ == "__main__":
    view_cart_by_store(customer_id=1)
