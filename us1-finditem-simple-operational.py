import psycopg2

def connect():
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

def find_item(search_term, store_id):
    """
    US1:
    Search for item_name containing <search_term> inside a specific store's active inventory.
    """

    print("\n==============================")
    print("US1 — Find Item (Simple Operational)")
    print("==============================")
    print(f"Searching for items containing: '{search_term}' in store {store_id}\n")

    conn = connect()
    cur = conn.cursor()

    show_table(cur, "Item")
    show_table(cur, "Inventory")

    sql = """
        SELECT 
            i.item_id,
            i.item_name,
            i.category,
            inv.price,
            inv.quantity_available
        FROM Item i
        JOIN Inventory inv ON i.item_id = inv.item_id
        WHERE inv.store_id = %s
          AND LOWER(i.item_name) LIKE LOWER(%s)
        ORDER BY i.item_name;
    """

    print("\nExecuting SQL:\n")
    print(sql)

    cur.execute(sql, (store_id, "%" + search_term + "%"))
    results = cur.fetchall()

    print("\n---- Search Results ----")
    if len(results) == 0:
        print("No matching items found.")
    else:
        for row in results:
            item_id, name, category, price, qty = row
            print(f"Item #{item_id} | {name} | Category: {category} | Price: ${price} | Qty: {qty}")

    cur.close()
    conn.close()
    print(f"\nUS1 execution complete. Search results yielding {search_term} in store {store_id} have been printed. \n")

if __name__ == "__main__":
    # Example: customer searches “oil” in store_id = 202
    find_item("oil", 202)