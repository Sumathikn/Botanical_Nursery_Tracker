# 🌱 Botanical Plant Nursery Stock & Seed Order Tracker

**Standalone Desktop GUI Application for Agri-Retail Inventory, Seed Order Tracking, and Botanical Sales Analytics**

> **Agri-Retail & Botany — Python Desktop & Relational Database Project**  
> **Architecture:** Modular Python 3 · Tkinter / `ttk` GUI · Built-in SQLite3 Database  
> **Focus:** Normalized Relational Schema, Parameterized CRUD Operations, Input Validation & Live Analytics

![Python](https://img.shields.io/badge/python-3.x-3776AB?style=flat)
![GUI](https://img.shields.io/badge/gui-Tkinter_%26_ttk-1B5E20?style=flat)
![Database](https://img.shields.io/badge/database-SQLite3-003B57?style=flat)
![SQL Safety](https://img.shields.io/badge/sql_safety-Parameterized_(%3F)-2E7D32?style=flat)
![Validation](https://img.shields.io/badge/validation-Regex_%2B_ValueError-E65100?style=flat)
![Dataset](https://img.shields.io/badge/inventory-32_Plants_%7C_9_Categories-43A047?style=flat)
![Orders](https://img.shields.io/badge/sales-20_Orders-1565C0?style=flat)
![Dependencies](https://img.shields.io/badge/dependencies-Zero_External-4CAF50?style=flat)

---

## 🎯 Executive Overview

**Botanical Plant Nursery Stock & Seed Order Tracker** is a standalone desktop management system built to streamline plant nursery inventory control, customer order billing, and low-stock monitoring. Designed without any external third-party packages, it provides:

1. **Structured Multi-Tab Desktop GUI** — Built with Tkinter and `ttk.Notebook` across four dedicated workspaces (**Dashboard**, **Plant Inventory**, **Sales Orders**, and **Reports & Analytics**) using `pack()` and `grid()` geometry managers.
2. **Normalized Relational Database (`nursery.db`)** — Powered by Python's built-in `sqlite3` engine with `INTEGER PRIMARY KEY AUTOINCREMENT` keys, `FOREIGN KEY` relationships (`PRAGMA foreign_keys = ON`), and `CHECK` constraints (`unit_price > 0`, `stock_qty >= 0`, `qty > 0`).
3. **SQL-Injection-Safe Full CRUD Engine** — Implements Create, Read/Search, Update, and Delete workflows across both `plants` and `sales` tables using strictly parameterized `?` placeholders, explicit `commit()`, `rollback()` on failure, and `finally: conn.close()` lifecycle handling.
4. **Automated Stock Synchronization & Alerting** — Deducts stock on new orders, adjusts quantities atomically during order updates, restores stock on deletions, and visually flags critical low-stock items (`stock_qty ≤ 10`) in warm orange (`#FFE0B2`).
5. **Rigorous Input Validation & Exception Handling** — Enforces non-empty checks, regex rules for botanical/customer names and `YYYY-MM-DD` dates, `ValueError` guards on numeric/calendar parsing, and `sqlite3.IntegrityError` / `sqlite3.Error` handling surfaced via Tkinter `messagebox` dialogs.
6. **Analytics & One-Click CSV Reporting** — Computes live KPI metrics (total varieties, stock units, sales count, total revenue, top-selling variety) and exports Inventory and Sales tables via `csv.writer` to `.csv` files.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    UI["main.py<br/>Tkinter / ttk GUI & Event Bindings"] -->|"Pre-flight Checks<br/>(Regex + ValueError)"| VAL["validators.py<br/>messagebox Alerts"]
    UI -->|"Parameterized Queries<br/>& Analytics Calls"| DB["database.py<br/>sqlite3 + PRAGMA foreign_keys"]
    SEED["create_database.py<br/>Schema + 32 Plants / 20 Sales"] -->|"Initializes"| SQLITE[("nursery.db<br/>SQLite3 Database")]
    DB <-->|"commit / rollback / close"| SQLITE
    CLI["view_database.py<br/>Terminal Table Inspector"] -->|"SELECT JOIN"| SQLITE
```

---

## 📁 Project Structure

```text
Prompt/
├── main.py                # Entry point: 4-tab Tkinter GUI, ModernButton, custom app icon & event handlers
├── database.py            # SQLite3 connection manager, parameterized CRUD, analytics & CSV export
├── validators.py          # Non-empty, regex & ValueError input/date validation with messagebox warnings
├── create_database.py     # Relational schema setup (PK, FK, CHECK) and 32 plants / 20 sales sample seeder
├── view_database.py       # Formatted terminal viewer for inspecting plants & sales tables
├── nursery.db             # SQLite3 database file (auto-created on startup)
├── screenshots/           # Execution screenshots across all 4 application tabs
└── README.md              # Project documentation
```

---

## 🗃️ Database Schema (`nursery.db`)

```mermaid
erDiagram
    plants ||--o{ sales : "has"
    plants {
        INTEGER plant_id PK "AUTOINCREMENT"
        TEXT common_name "NOT NULL"
        TEXT botanical_name "NOT NULL"
        TEXT category "NOT NULL"
        TEXT pot_size "NOT NULL"
        REAL unit_price "NOT NULL, CHECK (unit_price > 0)"
        INTEGER stock_qty "NOT NULL, DEFAULT 0, CHECK (stock_qty >= 0)"
        TEXT sun_requirement "NOT NULL"
    }
    sales {
        INTEGER sale_id PK "AUTOINCREMENT"
        INTEGER plant_id FK "NOT NULL -> plants(plant_id)"
        INTEGER qty "NOT NULL, CHECK (qty > 0)"
        TEXT sale_date "NOT NULL (YYYY-MM-DD)"
        REAL total_price "NOT NULL, CHECK (total_price >= 0)"
        TEXT customer_name "NOT NULL"
    }
```

### Seeded Botanical Catalog
- **9 Categories:** `Flowering`, `Succulents & Cacti`, `Medicinal & Herbs`, `Fruit Plants`, `Ornamental Foliage`, `Trees & Shrubs`, `Bonsai`, `Aquatic & Ferns`, `Climbers & Creepers`
- **6 Sun Requirements:** `Full Sun (6+ hrs)`, `Partial Sun (4-6 hrs)`, `Bright Indirect Light`, `Partial Shade (2-4 hrs)`, `Low Light / Full Shade`, `Filtered Sunlight`
- **5 Pot Sizes:** `Small (4")`, `Medium (6")`, `Large (8")`, `Extra Large (10")`, `Seedling Tray`

---

## 🖼️ Execution Screenshots

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/01_dashboard.jpg" alt="Dashboard Tab" width="100%"/><br/>
      <b>1. 📊 Dashboard</b> — Live KPI cards, category stock summary, recent sales search, and critical low-stock alerts (<code>≤ 10</code>).
    </td>
    <td width="50%">
      <img src="screenshots/02_plant_inventory.jpg" alt="Plant Inventory Tab" width="100%"/><br/>
      <b>2. 🌿 Plant Inventory</b> — Full CRUD form, live keyword & category filtering, orange low-stock highlighting, and CSV export.
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/03_sales_orders.jpg" alt="Sales Orders Tab" width="100%"/><br/>
      <b>3. 🛒 Sales Orders</b> — Plant selector with live stock indicator, auto-calculated total price, and customer/plant search.
    </td>
    <td width="50%">
      <img src="screenshots/04_reports_analytics.jpg" alt="Reports and Analytics Tab" width="100%"/><br/>
      <b>4. 📈 Reports & Analytics</b> — Revenue & sales KPIs, top-selling plant tracking, stock health status, and report exports.
    </td>
  </tr>
</table>

---

## ⚡ Event Bindings & Validation Rules

| Component / Event | Handler | Behavior |
|---|---|---|
| `<<NotebookTabChanged>>` | `_on_tab_change()` | Refreshes Dashboard KPIs, Inventory table, Sales dropdowns, and Reports on tab switch |
| `<<TreeviewSelect>>` | `on_plant_select()`, `on_sale_select()` | Auto-populates input fields from the selected `ttk.Treeview` row |
| `<<ComboboxSelected>>` | `search_plants()`, `on_sale_plant_change()` | Triggers category filtering and updates available stock + auto-total |
| `<KeyRelease>` / `<Return>` | `search_plants()`, `search_sales()`, `calc_total()` | Real-time search filtering and live `unit_price × qty` calculation |
| Validation & Exceptions | `validators.py` + `main.py` | Guards against empty fields, regex mismatches, `ValueError`, `sqlite3.IntegrityError`, `sqlite3.Error`, and `OSError` |

---

## 🚀 Quick Start

### 1. Initialize or Reset the Database *(optional — auto-runs on app launch)*
```bash
cd /Users/mac/Desktop/Prompt
python3 create_database.py
```

### 2. Launch the Desktop Application
```bash
python3 main.py
```

### 3. Inspect `nursery.db`
```bash
# Formatted terminal table viewer
python3 view_database.py

# Direct SQLite3 CLI query
sqlite3 nursery.db "SELECT plant_id, common_name, category, stock_qty FROM plants LIMIT 10;"
```
> **VS Code Tip:** Click `nursery.db` directly in the Explorer with the **SQLite Viewer** extension (pre-configured in `.vscode/settings.json`).
