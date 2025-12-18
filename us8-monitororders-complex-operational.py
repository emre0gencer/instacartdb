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

def monitor_orders(store_id, start_date, end_date, status_filter=None,
                   min_fulfill=None, max_fulfill=None):

    print("\n==============================")
    print("US8 — Monitor Orders (Complex Operational + Window Functions)")
    print("==============================")
    print(f"Store ID: {store_id}")
    print(f"Period: {start_date} → {end_date}")
    print(f"Status Filter: {status_filter}")
    print(f"Fulfillment Time Range: {min_fulfill} to {max_fulfill}\n")

    conn = get_connection()
    cur = conn.cursor()

    show_table(cur, "Orders")
    show_table(cur, "Store")
    conditions = ["o.store_id = %s", "o.order_date BETWEEN %s AND %s"]
    params = [store_id, start_date, end_date]

    if status_filter:
        conditions.append("o.order_status = %s")
        params.append(status_filter)

    if min_fulfill is not None:
        conditions.append("o.fulfillment_time >= %s")
        params.append(min_fulfill)

    if max_fulfill is not None:
        conditions.append("o.fulfillment_time <= %s")
        params.append(max_fulfill)

    where_clause = " AND ".join(conditions)

    detail_sql = f"""
        SELECT 
            o.order_id,
            o.customer_id,
            o.order_status,
            o.order_date,
            o.fulfillment_time,
            o.total_base_cost,
            o.total_tip
        FROM Orders o
        WHERE {where_clause}
        ORDER BY o.order_date, o.order_id;
    """

    print("\nExecuting ORDER DETAIL SQL:\n")
    print(detail_sql)
    cur.execute(detail_sql, params)
    detail_rows = cur.fetchall()

    agg_sql = f"""
        SELECT 
            COUNT(*) AS total_orders,
            AVG(o.fulfillment_time) AS avg_fulfill
        FROM Orders o
        WHERE {where_clause};
    """

    print("\nExecuting METRICS SQL:\n")
    print(agg_sql)
    cur.execute(agg_sql, params)
    total_orders, avg_fulfill = cur.fetchone()

    window_sql = f"""
        SELECT
            DATE(o.order_date) AS order_day,
            COUNT(*) AS num_orders,

            -- Rank busiest days
            RANK() OVER (
                ORDER BY COUNT(*) DESC
            ) AS day_rank,

            -- Running total of orders across the entire range
            SUM(COUNT(*)) OVER (
                ORDER BY DATE(o.order_date)
            ) AS running_total,

            -- Percentage of total orders this day represents
            COUNT(*) * 100.0
            / SUM(COUNT(*)) OVER () AS pct_of_total

        FROM Orders o
        WHERE {where_clause}
        GROUP BY order_day
        ORDER BY order_day;
    """ 


    print("\nExecuting WINDOW FUNCTION SQL:\n")
    print(window_sql)
    cur.execute(window_sql, params)
    window_rows = cur.fetchall()

    print("\n============== ORDER DETAILS ==============\n")
    if not detail_rows:
        print("No matching orders.\n")
    else:
        for row in detail_rows:
            print(row)

    print("\n============== METRICS ==============\n")
    print(f"Total Orders: {total_orders}")
    print(f"Average Fulfillment Time: {avg_fulfill}")

    print("\n============== WINDOW FUNCTION ANALYTICS ==============\n")
    if window_rows:
        for day, count, rank, running, pct in window_rows:
            print(f"\n--- {day} ---")
            print(
                f"Orders: {count} | "
                f"Rank (Busiest Day): {rank} | "
                f"Running Total: {running} | "
                f"{pct:.1f}% of total period volume"
            )
    else:
        print("No window-function analytic data.")


    cur.close()
    conn.close()
    print("\nUS8 execution complete.\n")


# Demo call
if __name__ == "__main__":
    monitor_orders(
        store_id=101,
        start_date="2025-11-01",
        end_date="2025-12-31",
        status_filter="completed",
        min_fulfill=20,
        max_fulfill=60
    )
