import psycopg2
from datetime import datetime, timedelta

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

def track_budget(customer_id, start_date, end_date, budget_target):
    print("\n==============================")
    print("US3 — Track Budget (Complex, Analytical)")
    print("==============================")
    print(f"Customer {customer_id}")
    print(f"Period: {start_date} → {end_date}")
    print(f"Budget Target: ${budget_target}\n")

    conn = get_connection()
    cur = conn.cursor()

    show_table(cur, "Orders")
    show_table(cur, "OrderItem")
    show_table(cur, "Item")
    show_table(cur, "Store")

    d1 = datetime.strptime(start_date, "%Y-%m-%d")
    d2 = datetime.strptime(end_date, "%Y-%m-%d")
    delta = d2 - d1

    prev_start = (d1 - delta).strftime("%Y-%m-%d")
    prev_end = (d1 - timedelta(days=1)).strftime("%Y-%m-%d")

    print(f"\nComparison Period: {prev_start} → {prev_end}")
    total_cost_sql = """
        SELECT 
            COALESCE(SUM(total_base_cost), 0),
            COALESCE(SUM(total_tip), 0)
        FROM Orders
        WHERE customer_id = %s
          AND order_status <> 'cancelled'
          AND order_date BETWEEN %s AND %s;
    """

    print("\nExecuting SQL for total spending:\n")
    print(total_cost_sql)

    cur.execute(total_cost_sql, (customer_id, start_date, end_date))
    curr_base, curr_tip = cur.fetchone()

    cur.execute(total_cost_sql, (customer_id, prev_start, prev_end))
    prev_base, prev_tip = cur.fetchone()
    store_sql = """
        SELECT s.store_name,
               COALESCE(SUM(o.total_base_cost + o.total_tip), 0) AS total_spent
        FROM Orders o
        JOIN Store s ON o.store_id = s.store_id
        WHERE o.customer_id = %s
          AND o.order_status <> 'cancelled'
          AND o.order_date BETWEEN %s AND %s
        GROUP BY s.store_name
        ORDER BY total_spent DESC;
    """

    print("\nExecuting SQL for store breakdown:\n")
    print(store_sql)

    cur.execute(store_sql, (customer_id, start_date, end_date))
    store_rows = cur.fetchall()
    category_sql = """
        SELECT it.category,
               COALESCE(SUM(oi.quantity * oi.final_price), 0) AS category_spending
        FROM Orders o
        JOIN OrderItem oi ON o.order_id = oi.order_id
        JOIN Item it ON oi.item_id = it.item_id
        WHERE o.customer_id = %s
          AND o.order_status <> 'cancelled'
          AND o.order_date BETWEEN %s AND %s
        GROUP BY it.category
        ORDER BY category_spending DESC;
    """

    print("\nExecuting SQL for category breakdown:\n")
    print(category_sql)

    cur.execute(category_sql, (customer_id, start_date, end_date))
    category_rows = cur.fetchall()
    ordertype_sql = """
        SELECT order_status,
               COALESCE(SUM(total_base_cost + total_tip), 0)
        FROM Orders
        WHERE customer_id = %s
          AND order_date BETWEEN %s AND %s
        GROUP BY order_status;
    """

    print("\nExecuting SQL for order-type breakdown:\n")
    print(ordertype_sql)

    cur.execute(ordertype_sql, (customer_id, start_date, end_date))
    ordertype_rows = cur.fetchall()

    print("\n==================== SUMMARY ====================\n")

    curr_total = curr_base + curr_tip
    prev_total = prev_base + prev_tip

    print(f"Total Spending (Base): ${curr_base}")
    print(f"Total Tips:            ${curr_tip}")
    print(f"Total (Base+Tip):      ${curr_total}\n")

    print("---- Store Breakdown ----")
    if store_rows:
        for store, amt in store_rows:
            print(f"{store}: ${amt}")
    else:
        print("No spending this period.\n")

    print("\n---- Category Breakdown ----")
    if category_rows:
        for cat, amt in category_rows:
            print(f"{cat}: ${amt}")
    else:
        print("No category data.\n")

    print("\n---- Order Type Breakdown ----")
    for status, amt in ordertype_rows:
        print(f"{status}: ${amt}")

    diff = curr_total - prev_total
    sign = "+" if diff >= 0 else "-"

    print("\n---- Previous Period Comparison ----")
    print(f"Previous total: ${prev_total}")
    print(f"Change: {sign}${abs(diff)}")

    print("\n---- Budget Evaluation ----")
    if curr_total <= budget_target:
        print(f"Within budget! (${curr_total} ≤ ${budget_target})")
    else:
        print(f"Over budget! (${curr_total} > ${budget_target})")

    cur.close()
    conn.close()
    print("\nUS3 execution complete.\n")

if __name__ == "__main__":
    track_budget(
        customer_id=1,
        start_date="2025-11-01",
        end_date="2025-12-31",
        budget_target=150
    )
