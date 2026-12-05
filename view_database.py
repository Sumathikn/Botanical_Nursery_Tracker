"""
=============================================================================
  view_database.py — Quick Terminal Database Viewer
  ----------------------------------------------------
  Run this script in terminal to view all tables and records in nursery.db:
      python3 view_database.py
=============================================================================
"""

import sqlite3

DB_NAME = "nursery.db"

def view_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    print("\n" + "=" * 95)
    print("  🌿 PLANTS TABLE (nursery.db) — 32 Varieties Across 9 Categories")
    print("=" * 95)
    header = f"{'ID':<4} {'Common Name':<22} {'Botanical Name':<24} {'Category':<20} {'Stock':<8} {'Price (INR)'}"
    print(header)
    print("-" * 95)

    cur.execute("""
        SELECT plant_id, common_name, botanical_name, category, stock_qty, unit_price
        FROM plants ORDER BY plant_id
    """)
    for r in cur.fetchall():
        stock_str = f"⚠️ {r[4]}" if r[4] <= 10 else f"{r[4]}"
        print(f"{r[0]:<4} {r[1]:<22} {r[2]:<24} {r[3]:<20} {stock_str:<8} ₹{r[5]:.2f}")

    print("\n" + "=" * 95)
    print("  🛒 SALES TABLE (nursery.db) — 20 Sales Orders")
    print("=" * 95)
    sales_header = f"{'Sale ID':<8} {'Plant Name':<22} {'Qty':<6} {'Sale Date':<14} {'Total (INR)':<14} {'Customer Name'}"
    print(sales_header)
    print("-" * 95)

    cur.execute("""
        SELECT s.sale_id, p.common_name, s.qty, s.sale_date, s.total_price, s.customer_name
        FROM sales s JOIN plants p ON s.plant_id = p.plant_id
        ORDER BY s.sale_id
    """)
    for r in cur.fetchall():
        print(f"{r[0]:<8} {r[1]:<22} {r[2]:<6} {r[3]:<14} ₹{r[4]:<13.2f} {r[5]}")

    print("=" * 95 + "\n")
    conn.close()

if __name__ == "__main__":
    view_db()
