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
    for r in cur.fetchall():
        print(r)

def track_earnings_demo(order_id, shopper_id, earning_month):
    """
    US6 — Track Earnings (Trigger Demonstration + Analytical Summary)

    This function demonstrates:
        1. The triggering event:
              UPDATE Orders SET order_status='completed'
        2. BEFORE and AFTER output
        3. Automatic insertion of a row into Earnings by trigger
        4. Analytical summary + ranking (as required by US6)
    """

    print("\n======================================")
    print("US6 — Track Earnings (Trigger + Analytics)")
    print("======================================")
    print(f"Running trigger demo: Completing order {order_id}\n")

    conn = get_connection()
    cur  = conn.cursor()

    print("===== BEFORE EVENT =====")
    show_table(cur, "Orders")
    show_table(cur, "Earnings")

    print("\nExecuting EVENT SQL:")
    event_sql = """
        UPDATE Orders
        SET order_status = 'completed'
        WHERE order_id = %s;
    """
    print(event_sql)
    cur.execute(event_sql, (order_id,))
    conn.commit()

    print("\n===== AFTER EVENT (Trigger Fired) =====")
    show_table(cur, "Orders")
    show_table(cur, "Earnings")

    summary_sql = """
        SELECT
            COALESCE(SUM(base_pay), 0) AS base_total,
            COALESCE(SUM(tip_pay), 0) AS tip_total,
            COALESCE(SUM(base_pay + tip_pay), 0) AS total_earned,
            COUNT(*) AS completed_orders
        FROM Earnings
        WHERE shopper_id = %s
          AND earning_month = %s;
    """

    print("\nExecuting earnings summary SQL:\n")
    print(summary_sql)
    cur.execute(summary_sql, (shopper_id, earning_month))
    base_total, tip_total, total_earned, completed_orders = cur.fetchone()

    ranking_sql = """
        SELECT 
            shopper_id,
            SUM(base_pay + tip_pay) AS monthly_total,
            RANK() OVER (ORDER BY SUM(base_pay + tip_pay) DESC) AS rank
        FROM Earnings
        WHERE earning_month = %s
        GROUP BY shopper_id
        ORDER BY monthly_total DESC;
    """

    print("\nExecuting ranking SQL:\n")
    print(ranking_sql)
    cur.execute(ranking_sql, (earning_month,))
    ranks = cur.fetchall()
    shopper_rank = None
    for sid, total, rnk in ranks:
        if sid == shopper_id:
            shopper_rank = rnk

    print("\n==================== EARNINGS SUMMARY ====================\n")
    print(f"Base Earnings:       ${base_total}")
    print(f"Tip Earnings:        ${tip_total}")
    print(f"Total Earnings:      ${total_earned}")
    print(f"Completed Orders:    {completed_orders}")

    print("\n---- Monthly Ranking ----")
    if shopper_rank:
        print(f"Shopper {shopper_id} is Rank #{shopper_rank} in {earning_month}")
    else:
        print("No earnings for this shopper this month.")

    print("\n---- FULL RANK TABLE ----")
    for sid, total, rnk in ranks:
        print(f"Shopper {sid}: ${total} (Rank #{rnk})")

    cur.close()
    conn.close()

    print("\nUS6 execution complete.\n")

if __name__ == "__main__":
    track_earnings_demo(
        order_id = 1015,
        shopper_id = 10,
        earning_month = "2025-12"
    )
