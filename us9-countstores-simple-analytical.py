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
    for row in cur.fetchall():
        print(row)

def count_stores(retailer_id):
    """
    US9 — Count Stores (Simple Analytical)

    Retailer wants to see:
        - Number of stores owned by them
        - All stores listed under their retailer_id

    No updates → analytical only.
    """

    print("\n==============================")
    print("US9 — Count Stores (Simple Analytical)")
    print("==============================")
    print(f"Retailer ID: {retailer_id}\n")

    conn = get_connection()
    cur = conn.cursor()
    show_table(cur, "Retailer")
    show_table(cur, "Store")

    sql = """
        SELECT COUNT(*) AS store_count
        FROM Store
        WHERE retailer_id = %s;
    """

    print("\nExecuting SQL:\n")
    print(sql)

    cur.execute(sql, (retailer_id,))
    (count_result,) = cur.fetchone()
    print("\n================ STORE COUNT RESULT ================\n")
    print(f"Retailer {retailer_id} has {count_result} active store(s) on Instacart.")

    cur.close()
    conn.close()
    print("\nUS9 execution complete.\n")

if __name__ == "__main__":
    count_stores(1)
