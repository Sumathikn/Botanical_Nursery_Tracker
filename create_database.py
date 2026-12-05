"""
=============================================================================
  create_database.py — Database Initialization Script
  -----------------------------------------------------
  Creates the SQLite3 database (nursery.db) with:
    - 'plants' table (8 columns)
    - 'sales' table (6 columns, with Foreign Key)
    - 32 diverse sample plant records across expanded categories & sun types
    - Several items with low stock (<= 10) to demonstrate orange highlighting
    - 20 realistic sales records

  Run this file once to initialize the database:
      python3 create_database.py
=============================================================================
"""

import os       # Path utilities
import sqlite3  # Python's built-in SQLite database library

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nursery.db")


def create_tables():
    """Create the 'plants' and 'sales' tables if they do not exist."""
    conn = sqlite3.connect(DB_NAME)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()

        # ── Plants Table ──
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS plants (
                plant_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                common_name     TEXT    NOT NULL,
                botanical_name  TEXT    NOT NULL,
                category        TEXT    NOT NULL,
                pot_size        TEXT    NOT NULL,
                unit_price      REAL    NOT NULL CHECK (unit_price > 0),
                stock_qty       INTEGER NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),
                sun_requirement TEXT    NOT NULL
            )
        """)

        # ── Sales Table (plant_id is a Foreign Key → plants) ──
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                plant_id      INTEGER NOT NULL,
                qty           INTEGER NOT NULL CHECK (qty > 0),
                sale_date     TEXT    NOT NULL,
                total_price   REAL    NOT NULL CHECK (total_price >= 0),
                customer_name TEXT    NOT NULL,
                FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
            )
        """)

        conn.commit()
        print("✅ Tables created successfully.")
    except sqlite3.Error as e:
        conn.rollback()
        print(f"❌ Database table creation error: {e}")
        raise
    finally:
        conn.close()


def insert_sample_data(force=False):
    """
    Insert sample data into the database.
    If force=True, clears and repopulates the tables.
    """
    conn = sqlite3.connect(DB_NAME)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()

        if not force:
            cursor.execute("SELECT COUNT(*) FROM plants")
            if cursor.fetchone()[0] > 0:
                print("ℹ️  Sample data already exists — skipping insertion.")
                return
        else:
            cursor.execute("DELETE FROM sales")
            cursor.execute("DELETE FROM plants")

        # ── 32 Diverse Plants Across Expanded Categories ──
        sample_plants = [
            # 1. Flowering (4)
            ("Rose",               "Rosa indica",               "Flowering",          'Medium (6")',        250.00,  45, "Full Sun (6+ hrs)"),
            ("Jasmine",            "Jasminum sambac",           "Flowering",          'Medium (6")',        180.00,  55, "Full Sun (6+ hrs)"),
            ("Marigold",           "Tagetes erecta",            "Flowering",          "Seedling Tray",       40.00, 200, "Full Sun (6+ hrs)"),
            ("Hibiscus",           "Hibiscus rosa sinensis",    "Flowering",          'Large (8")',         320.00,   8, "Full Sun (6+ hrs)"),    # LOW STOCK <=10

            # 2. Succulents & Cacti (4)
            ("Aloe Vera",          "Aloe barbadensis",          "Succulents & Cacti", 'Small (4")',         120.00,  80, "Partial Sun (4-6 hrs)"),
            ("Echeveria",          "Echeveria elegans",         "Succulents & Cacti", 'Small (4")',         200.00,  65, "Bright Indirect Light"),
            ("Golden Barrel Cactus","Echinocactus grusonii",    "Succulents & Cacti", 'Medium (6")',        350.00,   5, "Full Sun (6+ hrs)"),    # LOW STOCK <=10
            ("Jade Plant",         "Crassula ovata",            "Succulents & Cacti", 'Small (4")',         175.00,  50, "Bright Indirect Light"),

            # 3. Medicinal & Herbs (4)
            ("Tulsi",              "Ocimum tenuiflorum",        "Medicinal & Herbs",  'Small (4")',          60.00, 100, "Full Sun (6+ hrs)"),
            ("Lavender",           "Lavandula angustifolia",    "Medicinal & Herbs",  'Medium (6")',        300.00,  28, "Full Sun (6+ hrs)"),
            ("Peppermint",         "Mentha piperita",           "Medicinal & Herbs",  'Small (4")',          50.00,   6, "Partial Shade (2-4 hrs)"), # LOW STOCK <=10
            ("Ashwagandha",        "Withania somnifera",        "Medicinal & Herbs",  'Medium (6")',        150.00,  35, "Full Sun (6+ hrs)"),

            # 4. Fruit Plants (4)
            ("Alphonso Mango",     "Mangifera indica",          "Fruit Plants",       'Extra Large (10")',  650.00,   7, "Full Sun (6+ hrs)"),    # LOW STOCK <=10
            ("Pomegranate",        "Punica granatum",           "Fruit Plants",       'Large (8")',         380.00,  20, "Full Sun (6+ hrs)"),
            ("Lemon / Nimbu",      "Citrus limon",              "Fruit Plants",       'Medium (6")',        220.00,  30, "Full Sun (6+ hrs)"),
            ("Guava",              "Psidium guajava",           "Fruit Plants",       'Large (8")',         340.00,  18, "Full Sun (6+ hrs)"),

            # 5. Ornamental Foliage (4)
            ("Snake Plant",        "Sansevieria trifasciata",   "Ornamental Foliage", 'Medium (6")',        350.00,  40, "Low Light / Full Shade"),
            ("Monstera Deliciosa", "Monstera deliciosa",        "Ornamental Foliage", 'Large (8")',         600.00,   4, "Bright Indirect Light"), # LOW STOCK <=10
            ("Areca Palm",         "Dypsis lutescens",          "Ornamental Foliage", 'Large (8")',         450.00,  15, "Bright Indirect Light"),
            ("Calathea Peacock",   "Calathea makoyana",         "Ornamental Foliage", 'Medium (6")',        380.00,   9, "Filtered Sunlight"),     # LOW STOCK <=10

            # 6. Trees & Shrubs (4)
            ("Neem",               "Azadirachta indica",        "Trees & Shrubs",     'Large (8")',         450.00,  25, "Full Sun (6+ hrs)"),
            ("Banyan",             "Ficus benghalensis",        "Trees & Shrubs",     'Extra Large (10")',  550.00,  10, "Full Sun (6+ hrs)"),    # LOW STOCK <=10
            ("Gulmohar",           "Delonix regia",             "Trees & Shrubs",     'Large (8")',         420.00,  14, "Full Sun (6+ hrs)"),
            ("Curry Leaf Tree",    "Murraya koenigii",          "Trees & Shrubs",     'Medium (6")',        200.00,  30, "Partial Sun (4-6 hrs)"),

            # 7. Bonsai (3)
            ("Ficus Bonsai",       "Ficus retusa",              "Bonsai",             'Medium (6")',        850.00,   3, "Bright Indirect Light"), # LOW STOCK <=10
            ("Chinese Elm Bonsai", "Ulmus parvifolia",          "Bonsai",             'Medium (6")',        950.00,   5, "Filtered Sunlight"),     # LOW STOCK <=10
            ("Juniper Bonsai",     "Juniperus procumbens",      "Bonsai",             'Medium (6")',       1100.00,   2, "Full Sun (6+ hrs)"),    # LOW STOCK <=10

            # 8. Aquatic & Ferns (3)
            ("Boston Fern",        "Nephrolepis exaltata",      "Aquatic & Ferns",    'Medium (6")',        280.00,  22, "Partial Shade (2-4 hrs)"),
            ("Water Lily",         "Nymphaea alba",             "Aquatic & Ferns",    'Medium (6")',        350.00,   8, "Full Sun (6+ hrs)"),    # LOW STOCK <=10
            ("Staghorn Fern",      "Platycerium bifurcatum",    "Aquatic & Ferns",    'Small (4")',         480.00,  12, "Filtered Sunlight"),

            # 9. Climbers & Creepers (2)
            ("Bougainvillea Creeper","Bougainvillea spectabilis","Climbers & Creepers",'Large (8")',        280.00,  25, "Full Sun (6+ hrs)"),
            ("Money Plant",        "Epipremnum aureum",         "Climbers & Creepers",'Small (4")',         150.00,  75, "Bright Indirect Light"),
        ]

        cursor.executemany("""
            INSERT INTO plants (common_name, botanical_name, category,
                                pot_size, unit_price, stock_qty, sun_requirement)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_plants)
        print(f"✅ Inserted {len(sample_plants)} plant records.")

        # Fetch inserted plant IDs sequentially to guarantee valid FK references
        cursor.execute("SELECT plant_id FROM plants ORDER BY plant_id ASC")
        plant_ids = [r[0] for r in cursor.fetchall()]

        # ── 20 Realistic Sales Records ──
        raw_sales = [
            (0,   3,  "2026-11-10",   750.00, "Rahul Sharma"),
            (1,   5,  "2026-11-11",   900.00, "Priya Patel"),
            (4,   2,  "2026-11-12",   240.00, "Amit Verma"),
            (8,  10,  "2026-11-13",   600.00, "Sneha Gupta"),
            (2,  15,  "2026-11-14",   600.00, "Vikram Singh"),
            (5,   4,  "2026-11-15",   800.00, "Anita Desai"),
            (12,  2,  "2026-11-16",  1300.00, "Deepak Kumar"),
            (9,   3,  "2026-11-17",   900.00, "Kavita Joshi"),
            (16,  2,  "2026-11-18",   700.00, "Rohan Mehta"),
            (3,   1,  "2026-11-19",   320.00, "Pooja Nair"),
            (20,  3,  "2026-11-19",  1350.00, "Suresh Reddy"),
            (17,  1,  "2026-11-20",   600.00, "Meera Iyer"),
            (10, 12,  "2026-11-21",   600.00, "Arjun Das"),
            (7,   4,  "2026-11-21",   700.00, "Nisha Kapoor"),
            (13,  2,  "2026-11-22",   760.00, "Tanvi Bhatt"),
            (24,  1,  "2026-11-22",   850.00, "Manish Tiwari"),
            (31,  5,  "2026-11-23",   750.00, "Harish Chawla"),
            (28,  2,  "2026-11-23",   700.00, "Sunita Rao"),
            (14,  4,  "2026-11-23",   880.00, "Rajesh Pillai"),
            (21,  1,  "2026-11-23",   550.00, "Geeta Sundaram"),
        ]
        sample_sales = [
            (plant_ids[idx], qty, dt, total, cust)
            for idx, qty, dt, total, cust in raw_sales
        ]

        cursor.executemany("""
            INSERT INTO sales (plant_id, qty, sale_date, total_price, customer_name)
            VALUES (?, ?, ?, ?, ?)
        """, sample_sales)
        print(f"✅ Inserted {len(sample_sales)} sales records.")

        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        print(f"❌ Sample data insertion error: {e}")
        raise
    finally:
        conn.close()


def show_summary():
    """Display a summary of the database contents."""
    conn = sqlite3.connect(DB_NAME)
    try:
        cursor = conn.cursor()

        print("\n" + "=" * 60)
        print("  DATABASE SUMMARY — nursery.db")
        print("=" * 60)

        cursor.execute("SELECT COUNT(*) FROM plants")
        print(f"  Total Plants : {cursor.fetchone()[0]}")

        cursor.execute("SELECT COUNT(*) FROM sales")
        print(f"  Total Sales  : {cursor.fetchone()[0]}")

        print("\n  Stock by Category:")
        cursor.execute("""
            SELECT category, COUNT(*), SUM(stock_qty)
            FROM plants GROUP BY category ORDER BY category
        """)
        for row in cursor.fetchall():
            print(f"    {row[0]:22s} → {row[1]} varieties, {row[2]:>4} in stock")

        print("\n  Low Stock Alert (<= 10 units):")
        cursor.execute("""
            SELECT common_name, category, stock_qty
            FROM plants WHERE stock_qty <= 10 ORDER BY stock_qty ASC
        """)
        for row in cursor.fetchall():
            print(f"    ⚠️  {row[0]:22s} ({row[1]}): {row[2]} left")

        print("=" * 60)
    finally:
        conn.close()


# ── Run this script directly to initialize the database ──
if __name__ == "__main__":
    print("🌱 Botanical Plant Nursery — Database Setup")
    print("-" * 50)
    create_tables()
    insert_sample_data(force=True)
    show_summary()
    print("\n✅ Database 'nursery.db' is ready!")
