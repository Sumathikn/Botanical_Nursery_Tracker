"""
=============================================================================
  database.py — Database Operations Module (CRUD)
  -------------------------------------------------
  Handles all SQLite3 database operations for the Plant Nursery Tracker.
  Implements full CRUD (Create, Read, Update, Delete) with parameterized
  SQL queries to prevent SQL injection.
=============================================================================
"""

import os       # Path resolution for database file
import sqlite3  # Python's built-in SQLite database library
import csv      # Standard library for CSV export

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nursery.db")


# ══════════════════════════════════════════════════════════════════
#  CONNECTION HELPER
# ══════════════════════════════════════════════════════════════════

def get_connection():
    """
    Create and return a new connection to the SQLite database.
    Enables foreign key support for referential integrity.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ══════════════════════════════════════════════════════════════════
#  PLANT OPERATIONS (CRUD)
# ══════════════════════════════════════════════════════════════════

def add_plant(common_name, botanical_name, category, pot_size,
              unit_price, stock_qty, sun_requirement):
    """
    INSERT a new plant record into the 'plants' table.
    Uses parameterized query (?) to prevent SQL injection.
    Manages cursor lifecycle, commit, rollback on error, and closes connection.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO plants
                (common_name, botanical_name, category,
                 pot_size, unit_price, stock_qty, sun_requirement)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (common_name, botanical_name, category,
              pot_size, unit_price, stock_qty, sun_requirement))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_all_plants():
    """
    SELECT all plant records from the 'plants' table.
    Returns a list of tuples.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT plant_id, common_name, botanical_name, category,
                   pot_size, unit_price, stock_qty, sun_requirement
            FROM plants ORDER BY plant_id
        """)
        rows = cursor.fetchall()
        return rows
    finally:
        conn.close()


def search_plants(keyword="", category_filter="All"):
    """
    Search plants by keyword (common or botanical name) and/or category.
    Returns matching rows as a list of tuples.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        if category_filter and category_filter != "All":
            if keyword:
                cursor.execute("""
                    SELECT plant_id, common_name, botanical_name, category,
                           pot_size, unit_price, stock_qty, sun_requirement
                    FROM plants
                    WHERE (common_name LIKE ? OR botanical_name LIKE ?)
                      AND category = ?
                    ORDER BY plant_id
                """, (f"%{keyword}%", f"%{keyword}%", category_filter))
            else:
                cursor.execute("""
                    SELECT plant_id, common_name, botanical_name, category,
                           pot_size, unit_price, stock_qty, sun_requirement
                    FROM plants WHERE category = ?
                    ORDER BY plant_id
                """, (category_filter,))
        else:
            if keyword:
                cursor.execute("""
                    SELECT plant_id, common_name, botanical_name, category,
                           pot_size, unit_price, stock_qty, sun_requirement
                    FROM plants
                    WHERE common_name LIKE ? OR botanical_name LIKE ?
                    ORDER BY plant_id
                """, (f"%{keyword}%", f"%{keyword}%"))
            else:
                cursor.execute("""
                    SELECT plant_id, common_name, botanical_name, category,
                           pot_size, unit_price, stock_qty, sun_requirement
                    FROM plants ORDER BY plant_id
                """)
        rows = cursor.fetchall()
        return rows
    finally:
        conn.close()


def update_plant(plant_id, common_name, botanical_name, category,
                 pot_size, unit_price, stock_qty, sun_requirement):
    """
    UPDATE an existing plant record identified by plant_id.
    Uses parameterized query (?) to prevent SQL injection.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE plants SET
                common_name     = ?,
                botanical_name  = ?,
                category        = ?,
                pot_size        = ?,
                unit_price      = ?,
                stock_qty       = ?,
                sun_requirement = ?
            WHERE plant_id = ?
        """, (common_name, botanical_name, category,
              pot_size, unit_price, stock_qty, sun_requirement, plant_id))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_plant(plant_id):
    """
    DELETE a plant record and all its related sales records.
    Deletes sales first to maintain referential integrity.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sales WHERE plant_id = ?", (plant_id,))
        cursor.execute("DELETE FROM plants WHERE plant_id = ?", (plant_id,))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_plant_price(plant_id):
    """Return the unit_price for a given plant_id, or None."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT unit_price FROM plants WHERE plant_id = ?",
                       (plant_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        conn.close()


def get_plant_stock(plant_id):
    """Return the stock_qty for a given plant_id, or None."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT stock_qty FROM plants WHERE plant_id = ?",
                       (plant_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        conn.close()


def get_plant_list():
    """
    Return a list of (plant_id, common_name, unit_price) tuples
    for populating the sales dropdown.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT plant_id, common_name, unit_price "
            "FROM plants ORDER BY common_name"
        )
        return cursor.fetchall()
    finally:
        conn.close()


# ══════════════════════════════════════════════════════════════════
#  SALES OPERATIONS (CRUD)
# ══════════════════════════════════════════════════════════════════

def add_sale(plant_id, qty, sale_date, total_price, customer_name):
    """
    INSERT a new sale record and deduct stock from the plants table.
    Uses parameterized query (?) to prevent SQL injection.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO sales (plant_id, qty, sale_date,
                               total_price, customer_name)
            VALUES (?, ?, ?, ?, ?)
        """, (plant_id, qty, sale_date, total_price, customer_name))
        # Deduct stock quantity
        cursor.execute("""
            UPDATE plants SET stock_qty = stock_qty - ?
            WHERE plant_id = ?
        """, (qty, plant_id))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_all_sales():
    """
    SELECT all sale records with plant common_name (via JOIN).
    Returns a list of tuples ordered by most recent first.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.sale_id, p.common_name, s.qty,
                   s.sale_date, s.total_price, s.customer_name
            FROM sales s
            JOIN plants p ON s.plant_id = p.plant_id
            ORDER BY s.sale_id DESC
        """)
        return cursor.fetchall()
    finally:
        conn.close()


def search_sales(keyword):
    """Search sales by customer name or plant name. Returns matching rows."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.sale_id, p.common_name, s.qty,
                   s.sale_date, s.total_price, s.customer_name
            FROM sales s
            JOIN plants p ON s.plant_id = p.plant_id
            WHERE s.customer_name LIKE ? OR p.common_name LIKE ?
            ORDER BY s.sale_id DESC
        """, (f"%{keyword}%", f"%{keyword}%"))
        return cursor.fetchall()
    finally:
        conn.close()


def update_sale(sale_id, plant_id, qty, sale_date, total_price, customer_name):
    """
    UPDATE an existing sale record identified by sale_id and adjust stock.
    Uses parameterized query (?) to prevent SQL injection.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Fetch previous sale details so stock stays accurate
        cursor.execute(
            "SELECT plant_id, qty FROM sales WHERE sale_id = ?",
            (sale_id,)
        )
        old_row = cursor.fetchone()
        if old_row:
            old_plant_id, old_qty = old_row
            # Restore old quantity first
            cursor.execute(
                "UPDATE plants SET stock_qty = stock_qty + ? WHERE plant_id = ?",
                (old_qty, old_plant_id)
            )

        # Verify sufficient stock for the updated plant and quantity
        cursor.execute(
            "SELECT stock_qty FROM plants WHERE plant_id = ?",
            (plant_id,)
        )
        stock_row = cursor.fetchone()
        if not stock_row:
            raise sqlite3.IntegrityError(f"Plant ID {plant_id} does not exist.")
        if stock_row[0] < qty:
            raise ValueError(
                f"Only {stock_row[0]} units available in stock; cannot sell {qty}."
            )

        cursor.execute("""
            UPDATE sales SET
                plant_id      = ?,
                qty           = ?,
                sale_date     = ?,
                total_price   = ?,
                customer_name = ?
            WHERE sale_id = ?
        """, (plant_id, qty, sale_date, total_price, customer_name, sale_id))

        # Deduct updated quantity
        cursor.execute(
            "UPDATE plants SET stock_qty = stock_qty - ? WHERE plant_id = ?",
            (qty, plant_id)
        )
        conn.commit()
    except (sqlite3.Error, ValueError):
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_sale(sale_id):
    """
    DELETE a sale record and restore the stock quantity.
    Fetches qty before deleting to add back to plants stock.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Get plant_id and qty to restore stock
        cursor.execute("SELECT plant_id, qty FROM sales WHERE sale_id = ?",
                       (sale_id,))
        sale_row = cursor.fetchone()
        if sale_row:
            cursor.execute("""
                UPDATE plants SET stock_qty = stock_qty + ?
                WHERE plant_id = ?
            """, (sale_row[1], sale_row[0]))
        cursor.execute("DELETE FROM sales WHERE sale_id = ?", (sale_id,))
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


# ══════════════════════════════════════════════════════════════════
#  DASHBOARD / STATISTICS QUERIES
# ══════════════════════════════════════════════════════════════════

def get_dashboard_stats():
    """
    Return a dictionary with dashboard summary statistics:
    total_plants, total_stock, total_sales, total_revenue.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM plants")
        total_plants = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(stock_qty), 0) FROM plants")
        total_stock = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM sales")
        total_sales = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(total_price), 0) FROM sales")
        total_revenue = cur.fetchone()[0]

        return {
            "total_plants": total_plants,
            "total_stock": total_stock,
            "total_sales": total_sales,
            "total_revenue": total_revenue
        }
    finally:
        conn.close()


def get_category_summary():
    """Return category breakdown: (category, count, total_stock, avg_price)."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT category, COUNT(*), SUM(stock_qty),
                   ROUND(AVG(unit_price), 2)
            FROM plants GROUP BY category ORDER BY category
        """)
        return cur.fetchall()
    finally:
        conn.close()


def get_recent_sales(limit=8):
    """Return the most recent sales: (date, plant, customer, amount)."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT s.sale_date, p.common_name, s.customer_name, s.total_price
            FROM sales s JOIN plants p ON s.plant_id = p.plant_id
            ORDER BY s.sale_id DESC LIMIT ?
        """, (limit,))
        return cur.fetchall()
    finally:
        conn.close()


def search_recent_sales(keyword, limit=20):
    """Search recent sales by customer name or plant common name."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT s.sale_date, p.common_name, s.customer_name, s.total_price
            FROM sales s JOIN plants p ON s.plant_id = p.plant_id
            WHERE s.customer_name LIKE ? OR p.common_name LIKE ?
            ORDER BY s.sale_id DESC LIMIT ?
        """, (f"%{keyword}%", f"%{keyword}%", limit))
        return cur.fetchall()
    finally:
        conn.close()


def get_low_stock_plants(threshold=10):
    """Return plants with stock at or below the threshold (default 10)."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT plant_id, common_name, category, stock_qty, unit_price
            FROM plants WHERE stock_qty <= ?
            ORDER BY stock_qty ASC
        """, (threshold,))
        return cur.fetchall()
    finally:
        conn.close()


# ══════════════════════════════════════════════════════════════════
#  REPORTS & ANALYTICS QUERIES
# ══════════════════════════════════════════════════════════════════

def get_plant_sales_performance():
    """
    Aggregates sales performance per plant:
    (common_name, category, units_sold, revenue, current_stock, status)
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                p.common_name,
                p.category,
                COALESCE(SUM(s.qty), 0) AS units_sold,
                COALESCE(SUM(s.total_price), 0.0) AS revenue,
                p.stock_qty,
                CASE 
                    WHEN p.stock_qty = 0 THEN 'Out of Stock'
                    WHEN p.stock_qty <= 10 THEN 'Critical (≤10)'
                    ELSE 'In Stock'
                END AS stock_status
            FROM plants p
            LEFT JOIN sales s ON p.plant_id = s.plant_id
            GROUP BY p.plant_id
            ORDER BY units_sold DESC, revenue DESC
        """)
        return cur.fetchall()
    finally:
        conn.close()


def get_top_selling_plant():
    """Returns the common_name and total_qty of the #1 selling plant."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.common_name, SUM(s.qty) as total_qty
            FROM sales s
            JOIN plants p ON s.plant_id = p.plant_id
            GROUP BY s.plant_id
            ORDER BY total_qty DESC
            LIMIT 1
        """)
        result = cur.fetchone()
        return result if result else ("N/A", 0)
    finally:
        conn.close()


def export_plants_csv(filepath):
    """Exports all records in the 'plants' table to a CSV file."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT plant_id, common_name, botanical_name, category,
                   pot_size, unit_price, stock_qty, sun_requirement
            FROM plants ORDER BY plant_id
        """)
        rows = cur.fetchall()
    finally:
        conn.close()

    headers = [
        "Plant ID", "Common Name", "Botanical Name", "Category",
        "Pot Size", "Unit Price (INR)", "Stock Qty", "Sun Requirement"
    ]
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def export_sales_csv(filepath):
    """Exports all records in the 'sales' table to a CSV file."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT s.sale_id, p.common_name, s.qty, s.sale_date,
                   s.total_price, s.customer_name
            FROM sales s
            JOIN plants p ON s.plant_id = p.plant_id
            ORDER BY s.sale_id DESC
        """)
        rows = cur.fetchall()
    finally:
        conn.close()

    headers = [
        "Sale ID", "Plant Name", "Quantity Sold", "Sale Date",
        "Total Price (INR)", "Customer Name"
    ]
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
