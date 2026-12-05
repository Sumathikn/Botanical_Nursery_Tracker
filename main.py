"""
=============================================================================
  main.py — Main GUI Application
  --------------------------------
  Botanical Plant Nursery Stock & Seed Order Tracker
  A standalone desktop GUI application using Python Tkinter + SQLite3.

  Run this file to launch the application:
      python3 main.py

  Technology : Python 3 · Tkinter (GUI) · SQLite3 (Database)
  Domain     : Agri-Retail & Botany
=============================================================================
"""

# ──────────────────────────── IMPORTS ────────────────────────────
import os
import zlib                               # Built-in PNG compression for app icon
import struct                             # Binary packing for PNG chunks
import base64                             # Base64 encoding for Tk PhotoImage
import math                               # Geometry helper for icon drawing
import sqlite3                            # Built-in SQLite exception types
import tkinter as tk                      # Core Tkinter library
from tkinter import ttk                   # Themed widgets
from tkinter import messagebox            # Alert / confirmation dialogs
from tkinter import filedialog            # Save file dialog for CSV export
from datetime import date, datetime       # Date utilities

# Custom project modules
import database as db                     # Database CRUD operations
from validators import (                  # Input validation functions
    validate_plant_fields,
    validate_sale_fields
)
from create_database import (             # Database initialization
    create_tables,
    insert_sample_data
)


def build_botanical_icon_b64(size=128):
    """
    Generate an in-memory 128x128 PNG botanical plant icon using only
    Python's standard library (zlib, struct, base64). Replaces the default
    macOS Python rocket icon in the Dock and messagebox dialogs.
    """
    pixels = bytearray(size * size * 4)
    cx, cy = size / 2.0, size / 2.0
    radius = size * 0.22
    margin = size * 0.06

    for y in range(size):
        for x in range(size):
            idx = (y * size + x) * 4
            dx = max(abs(x - cx) - (size / 2.0 - margin - radius), 0.0)
            dy = max(abs(y - cy) - (size / 2.0 - margin - radius), 0.0)
            dist = math.hypot(dx, dy) - radius

            if dist > 1.0:
                continue
            alpha = 255 if dist <= 0.0 else int(max(0.0, min(1.0, 1.0 - dist)) * 255)

            # Forest-green vertical gradient
            t = y / size
            r = int(27 * (1 - t) + 46 * t)
            g = int(94 * (1 - t) + 145 * t)
            b = int(32 * (1 - t) + 55 * t)

            # Warm gold inner rim
            if -3.2 <= dist <= -0.8:
                r, g, b = 249, 168, 37

            nx = (x - cx) / size
            ny = (y - cy) / size
            on_plant = False
            shade = 1.0

            # Gold nursery pot at bottom
            if 0.19 <= ny <= 0.30:
                pot_w = 0.22 - (ny - 0.19) * 0.45
                if abs(nx) <= pot_w:
                    r, g, b = 249, 168, 37
                    if ny <= 0.225:
                        r, g, b = 255, 213, 79

            # Stem
            if -0.025 <= nx <= 0.025 and -0.14 <= ny <= 0.19:
                on_plant = True

            # Left leaf
            lx, ly = (nx + 0.14), (ny + 0.02)
            ul = lx * math.cos(0.65) + ly * math.sin(0.65)
            vl = -lx * math.sin(0.65) + ly * math.cos(0.65)
            if (ul / 0.17) ** 2 + (vl / 0.085) ** 2 <= 1.0:
                on_plant = True
                shade = 0.92 if vl > 0 else 1.0

            # Right leaf
            rx, ry = (nx - 0.15), (ny + 0.08)
            ur = rx * math.cos(-0.60) + ry * math.sin(-0.60)
            vr = -rx * math.sin(-0.60) + ry * math.cos(-0.60)
            if (ur / 0.18) ** 2 + (vr / 0.09) ** 2 <= 1.0:
                on_plant = True
                shade = 0.92 if vr > 0 else 1.0

            # Top sprout bud
            if (nx / 0.06) ** 2 + ((ny + 0.22) / 0.11) ** 2 <= 1.0:
                on_plant = True
                shade = 1.0

            if on_plant:
                r = int(232 * shade + 23 * (1 - shade))
                g = int(250 * shade)
                b = int(233 * shade + 20 * (1 - shade))

            pixels[idx:idx + 4] = bytes((r, g, b, alpha))

    def png_chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * size * 4:(y + 1) * size * 4]
                   for y in range(size))
    png_bytes = (
        b"\x89PNG\r\n\x1a\n" +
        png_chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
        png_chunk(b"IDAT", zlib.compress(raw, 9)) +
        png_chunk(b"IEND", b"")
    )
    return base64.b64encode(png_bytes).decode("ascii")


# ══════════════════════════════════════════════════════════════════
#  CROSS-PLATFORM MODERN BUTTON WIDGET
# ══════════════════════════════════════════════════════════════════

class ModernButton(tk.Label):
    """
    A reliable, high-contrast button widget built with tk.Label.
    Solves the macOS Tkinter issue where standard tk.Button strips
    background colors and causes white text on light gray buttons.
    Provides crisp text, vibrant background, border, and hover effects.
    """
    def __init__(self, parent, text, bg, fg="#FFFFFF", command=None,
                 font=("Helvetica", 11, "bold"), padx=14, pady=6,
                 border_color="#1B5E20"):
        super().__init__(
            parent, text=text, bg=bg, fg=fg, font=font,
            padx=padx, pady=pady, cursor="hand2",
            relief="flat", bd=1, highlightthickness=1,
            highlightbackground=border_color
        )
        self.command = command
        self.default_bg = bg
        self.default_fg = fg
        self.border_color = border_color

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, event=None):
        self.config(relief="solid", bd=1)

    def _on_leave(self, event=None):
        self.config(relief="flat", bg=self.default_bg)

    def _on_click(self, event=None):
        if self.command:
            self.command()


# ══════════════════════════════════════════════════════════════════
#  MAIN APPLICATION CLASS
# ══════════════════════════════════════════════════════════════════

class NurseryApp:
    """
    Main application window with four navigation tabs:
        1. 📊 Dashboard           – Summary statistics, quick view & search
        2. 🌿 Plant Inventory     – CRUD, low-stock highlight (≤10) & CSV Export
        3. 🛒 Sales Orders        – CRUD, auto-calc, stock check & Search
        4. 📈 Reports & Analytics – Plant performance metrics & CSV Exports
    """

    # ────────────── Colour palette (Botanical / Nature theme) ──────────────
    PRIMARY       = "#1B5E20"      # Deep forest green
    PRIMARY_LIGHT = "#2E7D32"      # Medium green
    SECONDARY     = "#388E3C"      # Vibrant foliage green
    ACCENT_GOLD   = "#F9A825"      # Warm amber gold
    ACCENT_ORANGE = "#E65100"      # Warning orange
    BG_MAIN       = "#F1F8E9"      # Very light green background
    BG_CARD       = "#FFFFFF"      # Pure white card background
    BG_FORM       = "#E8F5E9"      # Soft green form background
    TEXT_DARK     = "#1B5E20"      # Dark green title text
    TEXT_BLACK    = "#212121"      # Charcoal text
    TEXT_LIGHT    = "#FFFFFF"      # White text
    TEXT_GRAY     = "#616161"      # Subtle gray text
    BORDER        = "#A5D6A7"      # Clean green border
    TREE_ODD      = "#F1F8E9"      # Tree alternating row 1
    TREE_EVEN     = "#FFFFFF"      # Tree alternating row 2
    TREE_SELECT   = "#C8E6C9"      # Tree selected row
    LOW_STOCK_BG  = "#FFE0B2"      # Warm orange row highlight for stock <= 10
    LOW_STOCK_FG  = "#BF360C"      # Deep orange-brown text for low stock

    # Button Colors
    BTN_ADD_BG    = "#2E7D32"      # Forest green
    BTN_UPD_BG    = "#1565C0"      # Rich royal blue
    BTN_DEL_BG    = "#C62828"      # Crimson red
    BTN_CLR_BG    = "#6A1B9A"      # Plum purple
    BTN_EXPORT_BG = "#455A64"      # Slate gray (as seen in screenshot 2)
    BTN_SEARCH_BG = "#2E7D32"      # Dark green
    BTN_RESET_BG  = "#546E7A"      # Muted slate

    # Stat Card Colors
    STAT_GREEN    = "#2E7D32"
    STAT_BLUE     = "#1565C0"
    STAT_ORANGE   = "#E65100"
    STAT_PURPLE   = "#6A1B9A"

    # ────────────── Font definitions ──────────────
    FONT_TITLE   = ("Helvetica", 22, "bold")
    FONT_SUB     = ("Helvetica", 13)
    FONT_LABEL   = ("Helvetica", 12)
    FONT_LABEL_B = ("Helvetica", 12, "bold")
    FONT_ENTRY   = ("Helvetica", 12)
    FONT_BTN     = ("Helvetica", 11, "bold")
    FONT_TREE    = ("Helvetica", 11)
    FONT_TREE_HD = ("Helvetica", 11, "bold")
    FONT_STAT_N  = ("Helvetica", 32, "bold")
    FONT_STAT_L  = ("Helvetica", 11)
    FONT_DASH_HD = ("Helvetica", 13, "bold")

    # ────────────── Expanded Botanical Categories ──────────────
    CATEGORIES  = [
        "Flowering",
        "Succulents & Cacti",
        "Medicinal & Herbs",
        "Fruit Plants",
        "Ornamental Foliage",
        "Trees & Shrubs",
        "Bonsai",
        "Aquatic & Ferns",
        "Climbers & Creepers"
    ]

    # ────────────── Expanded Sun Requirements ──────────────
    SUN_OPTIONS = [
        "Full Sun (6+ hrs)",
        "Partial Sun (4-6 hrs)",
        "Bright Indirect Light",
        "Partial Shade (2-4 hrs)",
        "Low Light / Full Shade",
        "Filtered Sunlight"
    ]

    POT_SIZES   = [
        'Small (4")',
        'Medium (6")',
        'Large (8")',
        'Extra Large (10")',
        "Seedling Tray"
    ]

    def __init__(self, root):
        """Initialise the main window, build all tabs, and load data."""
        self.root = root
        self.root.title("🌱 Botanical Plant Nursery – Stock & Seed Order Tracker")
        self.root.geometry("1320x860")
        self.root.configure(bg=self.BG_MAIN)
        self.root.minsize(1120, 720)

        # Set custom botanical app icon (replaces default Python rocket in Dock & dialogs)
        try:
            self.app_icon = tk.PhotoImage(data=build_botanical_icon_b64(128))
            self.root.iconphoto(True, self.app_icon)
        except tk.TclError:
            self.app_icon = None

        # Configure ttk styles
        self._configure_styles()

        # Build UI header
        self._build_header()

        # Notebook (Navigation Tabs)
        self.notebook = ttk.Notebook(root, style="Custom.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=14, pady=(4, 10))

        # Create 4 navigation tab frames
        self.dash_tab    = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.plant_tab   = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.sales_tab   = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.reports_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)

        self.notebook.add(self.dash_tab,    text="   📊  Dashboard   ")
        self.notebook.add(self.plant_tab,   text="   🌿  Plant Inventory   ")
        self.notebook.add(self.sales_tab,   text="   🛒  Sales Orders   ")
        self.notebook.add(self.reports_tab, text="   📈  Reports & Analytics   ")

        # Build each tab's UI
        self._build_dashboard_tab()
        self._build_plant_tab()
        self._build_sales_tab()
        self._build_reports_tab()

        # Load initial data
        self.load_plants()
        self.load_sales()
        self.refresh_dashboard()
        self.refresh_reports()

        # Refresh on tab change
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_change)

    # ==================================================================
    #  STYLE CONFIGURATION
    # ==================================================================

    def _configure_styles(self):
        """Set up custom ttk styles for a polished look."""
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("Custom.TNotebook",
                             background=self.BG_MAIN, borderwidth=0)
        self.style.configure("Custom.TNotebook.Tab",
                             font=("Helvetica", 12, "bold"),
                             padding=[18, 8],
                             background=self.BG_CARD,
                             foreground=self.TEXT_DARK)
        self.style.map("Custom.TNotebook.Tab",
                       background=[("selected", self.PRIMARY)],
                       foreground=[("selected", self.TEXT_LIGHT)],
                       expand=[("selected", [0, 2, 0, 0])])

        self.style.configure("Nursery.Treeview",
                             font=self.FONT_TREE, rowheight=30,
                             background=self.BG_CARD,
                             fieldbackground=self.BG_CARD,
                             foreground=self.TEXT_BLACK,
                             borderwidth=1, relief="solid")
        self.style.configure("Nursery.Treeview.Heading",
                             font=self.FONT_TREE_HD,
                             background=self.PRIMARY,
                             foreground=self.TEXT_LIGHT,
                             borderwidth=1, relief="flat", padding=6)
        self.style.map("Nursery.Treeview.Heading",
                       background=[("active", self.PRIMARY_LIGHT)])
        self.style.map("Nursery.Treeview",
                       background=[("selected", self.TREE_SELECT)],
                       foreground=[("selected", self.PRIMARY)])

        self.style.configure("Green.TCombobox",
                             fieldbackground=self.BG_CARD,
                             background=self.SECONDARY,
                             foreground=self.TEXT_BLACK,
                             arrowcolor=self.PRIMARY,
                             borderwidth=1, relief="solid")

        self.style.configure("Green.Vertical.TScrollbar",
                             background=self.BORDER,
                             troughcolor=self.BG_MAIN,
                             arrowcolor=self.PRIMARY)

    # ==================================================================
    #  HEADER
    # ==================================================================

    def _build_header(self):
        """Create the top header banner with prominent large font size."""
        header = tk.Frame(self.root, bg=self.PRIMARY, height=120)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Left golden decorative accent bar
        tk.Frame(header, bg=self.ACCENT_GOLD, width=10).pack(
            side="left", fill="y")

        # Main title & subtitle frame
        txt_frame = tk.Frame(header, bg=self.PRIMARY)
        txt_frame.pack(side="left", padx=28, pady=16)

        # Large prominent title
        tk.Label(
            txt_frame,
            text="🌱  Botanical Plant Nursery Stock & Seed Order Tracker",
            font=("Helvetica", 30, "bold"),
            bg=self.PRIMARY, fg=self.TEXT_LIGHT
        ).pack(anchor="w")

        # Clean, larger subtitle
        tk.Label(
            txt_frame,
            text="Agri-Retail & Botany System",
            font=("Helvetica", 17, "bold"),
            bg=self.PRIMARY, fg="#C8E6C9"
        ).pack(anchor="w", pady=(6, 0))

        # Right date & calendar display
        date_frame = tk.Frame(header, bg=self.PRIMARY)
        date_frame.pack(side="right", padx=30, pady=20)
        today_str = datetime.now().strftime("%A, %d %B %Y")
        tk.Label(
            date_frame, text=f"📅  {today_str}",
            font=("Helvetica", 15, "bold"),
            bg=self.PRIMARY, fg="#FFFFFF"
        ).pack(anchor="e")

    # ==================================================================
    #  TAB 0 – DASHBOARD
    # ==================================================================

    def _build_dashboard_tab(self):
        """Build the dashboard with summary statistics and search."""
        # Top KPI stats cards
        stats_frame = tk.Frame(self.dash_tab, bg=self.BG_MAIN)
        stats_frame.pack(fill="x", padx=16, pady=(16, 8))

        self.stat_cards = {}
        card_defs = [
            ("total_plants", "🌿", "Total Plants",  "0",  self.STAT_GREEN),
            ("total_stock",  "📦", "Total Stock",   "0",  self.STAT_BLUE),
            ("total_sales",  "🛒", "Total Sales",   "0",  self.STAT_ORANGE),
            ("revenue",      "💰", "Total Revenue", "₹0", self.STAT_PURPLE),
        ]
        for i, (key, icon, label, default, color) in enumerate(card_defs):
            card = self._create_stat_card(stats_frame, icon, label,
                                          default, color)
            card.grid(row=0, column=i, padx=8, pady=6, sticky="nsew")
            stats_frame.grid_columnconfigure(i, weight=1)
            self.stat_cards[key] = card

        mid_frame = tk.Frame(self.dash_tab, bg=self.BG_MAIN)
        mid_frame.pack(fill="both", expand=True, padx=16, pady=8)

        # Left panel — Category breakdown
        left_panel = tk.LabelFrame(mid_frame,
                                   text="  📊  Stock by Category  ",
                                   font=self.FONT_DASH_HD, bg=self.BG_CARD,
                                   fg=self.PRIMARY, padx=14, pady=10,
                                   relief="groove", bd=2)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.cat_tree = ttk.Treeview(
            left_panel,
            columns=("Category", "Varieties", "Total Stock", "Avg Price"),
            show="headings", height=5, style="Nursery.Treeview")
        for col, w in zip(("Category", "Varieties", "Total Stock", "Avg Price"),
                          (150, 90, 100, 100)):
            self.cat_tree.heading(col, text=col, anchor="center")
            self.cat_tree.column(col, width=w, anchor="center")
        self.cat_tree.pack(fill="both", expand=True, pady=(6, 0))

        # Right panel — Recent Sales with Dedicated Search Bar
        right_panel = tk.LabelFrame(mid_frame,
                                    text="  🕐  Recent Sales  ",
                                    font=self.FONT_DASH_HD, bg=self.BG_CARD,
                                    fg=self.PRIMARY, padx=14, pady=10,
                                    relief="groove", bd=2)
        right_panel.pack(side="right", fill="both", expand=True, padx=(8, 0))

        # Search Bar for Recent Sales (as requested)
        recent_search_bar = tk.Frame(right_panel, bg=self.BG_CARD)
        recent_search_bar.pack(fill="x", pady=(0, 6))

        tk.Label(recent_search_bar, text="🔍 Search Sales:",
                 font=("Helvetica", 10, "bold"), bg=self.BG_CARD,
                 fg=self.PRIMARY).pack(side="left", padx=(0, 4))

        self.dash_recent_search = tk.Entry(
            recent_search_bar, font=("Helvetica", 11), width=18,
            bg=self.BG_CARD, relief="solid", bd=1)
        self.dash_recent_search.pack(side="left", padx=4)
        self.dash_recent_search.bind("<Return>", lambda e: self.search_recent_sales())

        ModernButton(recent_search_bar, "🔍 Search", self.BTN_SEARCH_BG,
                     command=self.search_recent_sales, padx=10, pady=3,
                     font=("Helvetica", 10, "bold")).pack(side="left", padx=4)

        ModernButton(recent_search_bar, "🔄 All", self.BTN_RESET_BG,
                     command=self._reset_recent_sales, padx=8, pady=3,
                     font=("Helvetica", 10, "bold")).pack(side="left", padx=2)

        self.recent_tree = ttk.Treeview(
            right_panel,
            columns=("Date", "Plant", "Customer", "Amount"),
            show="headings", height=5, style="Nursery.Treeview")
        for col, w in zip(("Date", "Plant", "Customer", "Amount"),
                          (95, 120, 130, 95)):
            self.recent_tree.heading(col, text=col, anchor="center")
            self.recent_tree.column(col, width=w, anchor="center")
        self.recent_tree.pack(fill="both", expand=True)

        # Low stock alerts (<= 10 units)
        alert_frame = tk.LabelFrame(self.dash_tab,
                                    text="  ⚠️  Critical Low Stock Alerts (Stock ≤ 10)  ",
                                    font=self.FONT_DASH_HD, bg=self.BG_CARD,
                                    fg=self.ACCENT_ORANGE, padx=14, pady=8,
                                    relief="groove", bd=2)
        alert_frame.pack(fill="x", padx=16, pady=(4, 12))

        self.alert_tree = ttk.Treeview(
            alert_frame,
            columns=("ID", "Plant", "Category", "Stock", "Price"),
            show="headings", height=4, style="Nursery.Treeview")
        for col, w in zip(("ID", "Plant", "Category", "Stock", "Price"),
                          (50, 180, 140, 90, 90)):
            self.alert_tree.heading(col, text=col, anchor="center")
            self.alert_tree.column(col, width=w, anchor="center")
        self.alert_tree.pack(fill="x", pady=(4, 0))

    def _create_stat_card(self, parent, icon, label, value, color):
        """Create a dashboard statistics card."""
        card = tk.Frame(parent, bg=self.BG_CARD, relief="groove",
                        bd=2, padx=16, pady=12)
        stripe = tk.Frame(card, bg=color, height=4)
        stripe.pack(fill="x", pady=(0, 6))
        tk.Label(card, text=icon, font=("Helvetica", 24),
                 bg=self.BG_CARD).pack()
        val_label = tk.Label(card, text=value, font=self.FONT_STAT_N,
                             bg=self.BG_CARD, fg=color)
        val_label.pack(pady=(2, 0))
        tk.Label(card, text=label, font=self.FONT_STAT_L,
                 bg=self.BG_CARD, fg=self.TEXT_GRAY).pack()
        card.val_label = val_label
        card.color = color
        return card

    def refresh_dashboard(self):
        """Refresh all dashboard statistics from the database."""
        try:
            stats = db.get_dashboard_stats()
            self.stat_cards["total_plants"].val_label.config(
                text=str(stats["total_plants"]))
            self.stat_cards["total_stock"].val_label.config(
                text=str(stats["total_stock"]))
            self.stat_cards["total_sales"].val_label.config(
                text=str(stats["total_sales"]))
            self.stat_cards["revenue"].val_label.config(
                text=f"₹{stats['total_revenue']:,.0f}")

            # Category breakdown
            for item in self.cat_tree.get_children():
                self.cat_tree.delete(item)
            for i, row in enumerate(db.get_category_summary()):
                tag = "oddrow" if i % 2 == 0 else "evenrow"
                display = (row[0], row[1], row[2], f"₹{row[3]:.0f}")
                self.cat_tree.insert("", "end", values=display, tags=(tag,))

            # Recent sales
            self._load_recent_sales()

            # Low stock alerts (<= 10 units)
            for item in self.alert_tree.get_children():
                self.alert_tree.delete(item)
            for row in db.get_low_stock_plants(threshold=10):
                display = (row[0], row[1], row[2], f"⚠️ {row[3]} left", f"₹{row[4]:.0f}")
                self.alert_tree.insert("", "end", values=display,
                                       tags=("critical_stock",))

        except sqlite3.Error as e:
            messagebox.showerror("Dashboard Database Error",
                                 f"❌ Failed to load dashboard data:\n{e}")

        for tree in (self.cat_tree, self.recent_tree):
            tree.tag_configure("oddrow",  background=self.TREE_ODD)
            tree.tag_configure("evenrow", background=self.TREE_EVEN)
        self.alert_tree.tag_configure("critical_stock", background=self.LOW_STOCK_BG,
                                      foreground=self.LOW_STOCK_FG)

    def _load_recent_sales(self):
        """Load default recent sales list into recent_tree."""
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        for i, row in enumerate(db.get_recent_sales(limit=8)):
            tag = "oddrow" if i % 2 == 0 else "evenrow"
            display = (row[0], row[1], row[2], f"₹{row[3]:.0f}")
            self.recent_tree.insert("", "end", values=display, tags=(tag,))

    def search_recent_sales(self):
        """Search recent sales from the dashboard panel."""
        keyword = self.dash_recent_search.get().strip()
        if not keyword:
            self._load_recent_sales()
            return
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        rows = db.search_recent_sales(keyword, limit=20)
        for i, row in enumerate(rows):
            tag = "oddrow" if i % 2 == 0 else "evenrow"
            display = (row[0], row[1], row[2], f"₹{row[3]:.0f}")
            self.recent_tree.insert("", "end", values=display, tags=(tag,))

    def _reset_recent_sales(self):
        """Clear recent sales search and restore default list."""
        self.dash_recent_search.delete(0, tk.END)
        self._load_recent_sales()

    # ==================================================================
    #  TAB 1 – PLANT INVENTORY (With Screenshot 2 Logic)
    # ==================================================================

    def _build_plant_tab(self):
        """Build the Plant Inventory tab."""
        # Form
        form = tk.LabelFrame(self.plant_tab,
                             text="  🌿  Plant Details  ",
                             font=self.FONT_DASH_HD, bg=self.BG_FORM,
                             fg=self.PRIMARY, padx=18, pady=10,
                             relief="groove", bd=2)
        form.pack(fill="x", padx=14, pady=(10, 4))

        # Row 0
        tk.Label(form, text="Common Name :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=0, column=0, sticky="e", padx=6, pady=5)
        self.plant_common = tk.Entry(form, font=self.FONT_ENTRY, width=24,
                                     bg=self.BG_CARD, relief="solid", bd=1)
        self.plant_common.grid(row=0, column=1, padx=6, pady=5)

        tk.Label(form, text="Botanical Name :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=0, column=2, sticky="e", padx=6, pady=5)
        self.plant_botanical = tk.Entry(form, font=self.FONT_ENTRY, width=24,
                                        bg=self.BG_CARD, relief="solid", bd=1)
        self.plant_botanical.grid(row=0, column=3, padx=6, pady=5)

        # Row 1
        tk.Label(form, text="Category :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=1, column=0, sticky="e", padx=6, pady=5)
        self.plant_category = ttk.Combobox(form, values=self.CATEGORIES,
                                           font=self.FONT_ENTRY, width=22,
                                           state="readonly",
                                           style="Green.TCombobox")
        self.plant_category.grid(row=1, column=1, padx=6, pady=5)

        tk.Label(form, text="Pot Size :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=1, column=2, sticky="e", padx=6, pady=5)
        self.plant_pot = ttk.Combobox(form, values=self.POT_SIZES,
                                      font=self.FONT_ENTRY, width=22,
                                      state="readonly",
                                      style="Green.TCombobox")
        self.plant_pot.grid(row=1, column=3, padx=6, pady=5)

        # Row 2
        tk.Label(form, text="Unit Price (₹) :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=2, column=0, sticky="e", padx=6, pady=5)
        self.plant_price = tk.Entry(form, font=self.FONT_ENTRY, width=24,
                                    bg=self.BG_CARD, relief="solid", bd=1)
        self.plant_price.grid(row=2, column=1, padx=6, pady=5)

        tk.Label(form, text="Stock Quantity :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=2, column=2, sticky="e", padx=6, pady=5)
        self.plant_qty = tk.Spinbox(form, from_=0, to=99999,
                                    font=self.FONT_ENTRY, width=22,
                                    bg=self.BG_CARD, relief="solid", bd=1)
        self.plant_qty.grid(row=2, column=3, padx=6, pady=5)

        # Row 3
        tk.Label(form, text="Sun Requirement :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=3, column=0, sticky="e", padx=6, pady=5)
        self.plant_sun = ttk.Combobox(form, values=self.SUN_OPTIONS,
                                      font=self.FONT_ENTRY, width=22,
                                      state="readonly",
                                      style="Green.TCombobox")
        self.plant_sun.grid(row=3, column=1, padx=6, pady=5)

        # Action Buttons (Modern high-contrast buttons)
        btn_frame = tk.Frame(self.plant_tab, bg=self.BG_MAIN)
        btn_frame.pack(fill="x", padx=14, pady=6)

        ModernButton(btn_frame, "➕  Add Plant", self.BTN_ADD_BG,
                     command=self.add_plant).pack(side="left", padx=5)
        ModernButton(btn_frame, "✏️  Update Plant", self.BTN_UPD_BG,
                     command=self.update_plant).pack(side="left", padx=5)
        ModernButton(btn_frame, "🗑️  Delete Plant", self.BTN_DEL_BG,
                     command=self.delete_plant).pack(side="left", padx=5)
        ModernButton(btn_frame, "🔄  Clear Fields", self.BTN_CLR_BG,
                     command=self.clear_plant_fields).pack(side="left", padx=5)

        # Search Bar
        search_frame = tk.Frame(self.plant_tab, bg=self.BG_MAIN)
        search_frame.pack(fill="x", padx=14, pady=(2, 4))

        tk.Label(search_frame, text="🔍  Search :", font=self.FONT_LABEL_B,
                 bg=self.BG_MAIN, fg=self.TEXT_DARK).pack(side="left", padx=(0, 4))

        self.plant_search = tk.Entry(search_frame, font=self.FONT_ENTRY,
                                     width=28, bg=self.BG_CARD,
                                     relief="solid", bd=1)
        self.plant_search.pack(side="left", padx=4)
        self.plant_search.bind("<Return>", lambda e: self.search_plants())
        self.plant_search.bind("<KeyRelease>", lambda e: self.search_plants())

        tk.Label(search_frame, text="  Category :", font=self.FONT_LABEL_B,
                 bg=self.BG_MAIN, fg=self.TEXT_DARK).pack(side="left", padx=(8, 4))

        self.plant_filter_cat = ttk.Combobox(
            search_frame, values=["All"] + self.CATEGORIES,
            font=self.FONT_ENTRY, width=16, state="readonly",
            style="Green.TCombobox")
        self.plant_filter_cat.set("All")
        self.plant_filter_cat.pack(side="left", padx=4)
        self.plant_filter_cat.bind("<<ComboboxSelected>>",
                                   lambda e: self.search_plants())

        ModernButton(search_frame, "Show All", self.BTN_RESET_BG,
                     command=self._reset_plant_search, padx=12, pady=4).pack(side="left", padx=6)

        # ── SCREENSHOT 2 LOGIC: Legend & Export CSV Bar ──
        legend_bar = tk.Frame(self.plant_tab, bg=self.BG_MAIN)
        legend_bar.pack(fill="x", padx=14, pady=(4, 6))

        # Left side: Orange rows = low stock (≤10)
        legend_left = tk.Frame(legend_bar, bg=self.BG_MAIN)
        legend_left.pack(side="left")

        tk.Label(legend_left, text="🟧", font=("Helvetica", 14),
                 bg=self.BG_MAIN).pack(side="left", padx=(2, 4))
        tk.Label(legend_left, text="Orange rows = low stock (≤10)",
                 font=("Helvetica", 11, "bold"), bg=self.BG_MAIN,
                 fg=self.LOW_STOCK_FG).pack(side="left")

        # Right side: Export CSV button (matching screenshot 2)
        ModernButton(legend_bar, "📥 Export CSV", self.BTN_EXPORT_BG,
                     command=self.export_plants_to_csv, padx=14, pady=5,
                     font=("Helvetica", 11, "bold")).pack(side="right", padx=4)

        # Treeview
        tree_frame = tk.Frame(self.plant_tab, bg=self.BG_MAIN)
        tree_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        cols = ("ID", "Common Name", "Botanical Name", "Category",
                "Pot Size", "Price (₹)", "Stock Qty", "Sun Req.")
        self.plant_tree = ttk.Treeview(tree_frame, columns=cols,
                                       show="headings", height=10,
                                       selectmode="browse",
                                       style="Nursery.Treeview")
        widths = [45, 140, 170, 130, 120, 85, 90, 140]
        for col, w in zip(cols, widths):
            self.plant_tree.heading(col, text=col, anchor="center")
            self.plant_tree.column(col, width=w, anchor="center", minwidth=45)

        ysb = ttk.Scrollbar(tree_frame, orient="vertical",
                            command=self.plant_tree.yview,
                            style="Green.Vertical.TScrollbar")
        xsb = ttk.Scrollbar(tree_frame, orient="horizontal",
                            command=self.plant_tree.xview)
        self.plant_tree.configure(yscrollcommand=ysb.set,
                                 xscrollcommand=xsb.set)

        self.plant_tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.plant_tree.bind("<<TreeviewSelect>>", self.on_plant_select)
        self.plant_tree.tag_configure("oddrow",   background=self.TREE_ODD)
        self.plant_tree.tag_configure("evenrow",  background=self.TREE_EVEN)
        # Orange tag for low stock (<= 10)
        self.plant_tree.tag_configure("lowstock", background=self.LOW_STOCK_BG,
                                      foreground=self.LOW_STOCK_FG)

    def export_plants_to_csv(self):
        """Export plant inventory to CSV file with save dialog."""
        default_name = f"nursery_plants_inventory_{date.today()}.csv"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV Files (*.csv)", "*.csv"), ("All Files", "*.*")],
            title="Save Plant Inventory CSV"
        )
        if filepath:
            try:
                db.export_plants_csv(filepath)
                messagebox.showinfo(
                    "Export Successful",
                    f"✅ Plant inventory exported successfully!\n\nSaved to:\n{filepath}"
                )
            except (sqlite3.Error, OSError) as e:
                messagebox.showerror("Export Error", f"❌ Failed to export CSV:\n{e}")

    # ==================================================================
    #  TAB 2 – SALES ORDERS
    # ==================================================================

    def _build_sales_tab(self):
        """Build the Sales Orders tab."""
        form = tk.LabelFrame(self.sales_tab,
                             text="  🛒  Sale Details  ",
                             font=self.FONT_DASH_HD, bg=self.BG_FORM,
                             fg=self.PRIMARY, padx=18, pady=10,
                             relief="groove", bd=2)
        form.pack(fill="x", padx=14, pady=(10, 4))

        # Row 0
        tk.Label(form, text="Select Plant :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=0, column=0, sticky="e", padx=6, pady=5)
        self.sale_plant = ttk.Combobox(form, font=self.FONT_ENTRY, width=32,
                                       state="readonly",
                                       style="Green.TCombobox")
        self.sale_plant.grid(row=0, column=1, padx=6, pady=5)
        self.sale_plant.bind("<<ComboboxSelected>>",
                             self.on_sale_plant_change)

        tk.Label(form, text="Customer Name :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=0, column=2, sticky="e", padx=6, pady=5)
        self.sale_customer = tk.Entry(form, font=self.FONT_ENTRY, width=24,
                                      bg=self.BG_CARD, relief="solid", bd=1)
        self.sale_customer.grid(row=0, column=3, padx=6, pady=5)

        # Row 1
        tk.Label(form, text="Quantity :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=1, column=0, sticky="e", padx=6, pady=5)
        self.sale_qty = tk.Spinbox(form, from_=1, to=9999,
                                   font=self.FONT_ENTRY, width=22,
                                   bg=self.BG_CARD, relief="solid", bd=1,
                                   command=self.calc_total)
        self.sale_qty.grid(row=1, column=1, padx=6, pady=5)
        self.sale_qty.bind("<KeyRelease>", lambda e: self.calc_total())

        tk.Label(form, text="Sale Date (YYYY-MM-DD) :",
                 font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=1, column=2, sticky="e", padx=6, pady=5)
        self.sale_date = tk.Entry(form, font=self.FONT_ENTRY, width=24,
                                  bg=self.BG_CARD, relief="solid", bd=1)
        self.sale_date.grid(row=1, column=3, padx=6, pady=5)
        self.sale_date.insert(0, str(date.today()))

        # Row 2
        tk.Label(form, text="Total Price (₹) :", font=self.FONT_LABEL_B,
                 bg=self.BG_FORM, fg=self.TEXT_DARK
                 ).grid(row=2, column=0, sticky="e", padx=6, pady=5)
        self.sale_total = tk.Entry(form, font=("Helvetica", 13, "bold"),
                                   width=24, bg="#E8E8E8", fg=self.PRIMARY,
                                   relief="solid", bd=1, state="readonly")
        self.sale_total.grid(row=2, column=1, padx=6, pady=5)

        self.stock_indicator = tk.Label(
            form, text="", font=("Helvetica", 11, "italic"),
            bg=self.BG_FORM, fg=self.TEXT_GRAY)
        self.stock_indicator.grid(row=2, column=2, columnspan=2,
                                  sticky="w", padx=6)

        # Action Buttons (Modern high-contrast buttons)
        btn_frame = tk.Frame(self.sales_tab, bg=self.BG_MAIN)
        btn_frame.pack(fill="x", padx=14, pady=6)

        ModernButton(btn_frame, "➕  Record Sale", self.BTN_ADD_BG,
                     command=self.add_sale).pack(side="left", padx=5)
        ModernButton(btn_frame, "✏️  Update Sale", self.BTN_UPD_BG,
                     command=self.update_sale).pack(side="left", padx=5)
        ModernButton(btn_frame, "🗑️  Delete Sale", self.BTN_DEL_BG,
                     command=self.delete_sale).pack(side="left", padx=5)
        ModernButton(btn_frame, "🔄  Clear Fields", self.BTN_CLR_BG,
                     command=self.clear_sale_fields).pack(side="left", padx=5)

        # Search Bar with Explicit Search Button
        search_frame = tk.Frame(self.sales_tab, bg=self.BG_MAIN)
        search_frame.pack(fill="x", padx=14, pady=(2, 6))

        tk.Label(search_frame, text="🔍  Search Customer / Plant :",
                 font=self.FONT_LABEL_B, bg=self.BG_MAIN, fg=self.TEXT_DARK
                 ).pack(side="left", padx=(0, 4))
        self.sale_search = tk.Entry(search_frame, font=self.FONT_ENTRY,
                                    width=30, bg=self.BG_CARD,
                                    relief="solid", bd=1)
        self.sale_search.pack(side="left", padx=4)
        self.sale_search.bind("<Return>", lambda e: self.search_sales())
        self.sale_search.bind("<KeyRelease>", lambda e: self.search_sales())

        ModernButton(search_frame, "Show All", self.BTN_RESET_BG,
                     command=self._reset_sale_search, padx=12, pady=4).pack(side="left", padx=6)

        ModernButton(search_frame, "📥 Export Sales CSV", self.BTN_EXPORT_BG,
                     command=self.export_sales_to_csv, padx=12, pady=4).pack(side="right", padx=4)

        # Treeview
        tree_frame = tk.Frame(self.sales_tab, bg=self.BG_MAIN)
        tree_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        cols = ("Sale ID", "Plant", "Qty", "Sale Date",
                "Total (₹)", "Customer")
        self.sale_tree = ttk.Treeview(tree_frame, columns=cols,
                                      show="headings", height=10,
                                      selectmode="browse",
                                      style="Nursery.Treeview")
        widths = [70, 180, 70, 120, 110, 190]
        for col, w in zip(cols, widths):
            self.sale_tree.heading(col, text=col, anchor="center")
            self.sale_tree.column(col, width=w, anchor="center", minwidth=50)

        ysb = ttk.Scrollbar(tree_frame, orient="vertical",
                            command=self.sale_tree.yview,
                            style="Green.Vertical.TScrollbar")
        xsb = ttk.Scrollbar(tree_frame, orient="horizontal",
                            command=self.sale_tree.xview)
        self.sale_tree.configure(yscrollcommand=ysb.set,
                                 xscrollcommand=xsb.set)

        self.sale_tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.sale_tree.bind("<<TreeviewSelect>>", self.on_sale_select)
        self.sale_tree.tag_configure("oddrow",  background="#E3F2FD")
        self.sale_tree.tag_configure("evenrow", background=self.TREE_EVEN)

        self.refresh_plant_dropdown()

    def export_sales_to_csv(self):
        """Export all sales records to CSV file."""
        default_name = f"nursery_sales_report_{date.today()}.csv"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV Files (*.csv)", "*.csv"), ("All Files", "*.*")],
            title="Save Sales Orders CSV"
        )
        if filepath:
            try:
                db.export_sales_csv(filepath)
                messagebox.showinfo(
                    "Export Successful",
                    f"✅ Sales records exported successfully!\n\nSaved to:\n{filepath}"
                )
            except (sqlite3.Error, OSError) as e:
                messagebox.showerror("Export Error", f"❌ Failed to export CSV:\n{e}")

    # ==================================================================
    #  TAB 3 – REPORTS & ANALYTICS (NEW NAVIGATION PAGE)
    # ==================================================================

    def _build_reports_tab(self):
        """Build the new 4th Navigation Page: Reports & Analytics."""
        top_bar = tk.Frame(self.reports_tab, bg=self.BG_MAIN)
        top_bar.pack(fill="x", padx=16, pady=(12, 6))

        # KPI Summary Cards in Reports Tab
        self.rep_kpi_frame = tk.Frame(top_bar, bg=self.BG_MAIN)
        self.rep_kpi_frame.pack(fill="x", pady=4)

        self.rep_cards = {}
        card_info = [
            ("total_rev",  "💰", "Total Sales Revenue", "₹0",  self.STAT_GREEN),
            ("units_sold", "📦", "Total Items Sold",    "0",   self.STAT_BLUE),
            ("top_plant",  "🏆", "Top Selling Plant",   "N/A", self.STAT_ORANGE),
            ("crit_count", "⚠️", "Critical Stock (≤10)","0",   self.STAT_PURPLE),
        ]
        for i, (key, icon, label, default, color) in enumerate(card_info):
            card = self._create_stat_card(self.rep_kpi_frame, icon, label, default, color)
            card.grid(row=0, column=i, padx=6, pady=4, sticky="nsew")
            self.rep_kpi_frame.grid_columnconfigure(i, weight=1)
            self.rep_cards[key] = card

        # Filter & Action Row
        action_row = tk.Frame(self.reports_tab, bg=self.BG_MAIN)
        action_row.pack(fill="x", padx=16, pady=8)

        tk.Label(action_row, text="📊 Plant Sales & Stock Performance",
                 font=self.FONT_DASH_HD, bg=self.BG_MAIN,
                 fg=self.PRIMARY).pack(side="left")

        ModernButton(action_row, "🔄 Refresh Data", self.SECONDARY,
                     command=self.refresh_reports, padx=12, pady=4).pack(side="right", padx=4)
        ModernButton(action_row, "📥 Export Performance CSV", self.BTN_EXPORT_BG,
                     command=self.export_plants_to_csv, padx=12, pady=4).pack(side="right", padx=4)
        ModernButton(action_row, "📥 Export All Sales CSV", self.PRIMARY_LIGHT,
                     command=self.export_sales_to_csv, padx=12, pady=4).pack(side="right", padx=4)

        # Performance Treeview
        tree_frame = tk.Frame(self.reports_tab, bg=self.BG_MAIN)
        tree_frame.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        cols = ("Plant Name", "Category", "Units Sold", "Total Revenue (₹)",
                "Current Stock", "Stock Status")
        self.report_tree = ttk.Treeview(
            tree_frame, columns=cols, show="headings", height=12,
            selectmode="browse", style="Nursery.Treeview"
        )
        widths = [190, 150, 100, 140, 110, 140]
        for col, w in zip(cols, widths):
            self.report_tree.heading(col, text=col, anchor="center")
            self.report_tree.column(col, width=w, anchor="center")

        ysb = ttk.Scrollbar(tree_frame, orient="vertical",
                            command=self.report_tree.yview,
                            style="Green.Vertical.TScrollbar")
        xsb = ttk.Scrollbar(tree_frame, orient="horizontal",
                            command=self.report_tree.xview)
        self.report_tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)

        self.report_tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.report_tree.tag_configure("oddrow",   background=self.TREE_ODD)
        self.report_tree.tag_configure("evenrow",  background=self.TREE_EVEN)
        self.report_tree.tag_configure("critical", background=self.LOW_STOCK_BG,
                                       foreground=self.LOW_STOCK_FG)

    def refresh_reports(self):
        """Refresh performance metrics and table in the Reports & Analytics tab."""
        try:
            stats = db.get_dashboard_stats()
            self.rep_cards["total_rev"].val_label.config(
                text=f"₹{stats['total_revenue']:,.0f}")

            # Top selling plant
            top_plant, top_qty = db.get_top_selling_plant()
            if top_qty > 0:
                self.rep_cards["top_plant"].val_label.config(
                    text=f"{top_plant[:12]}")
            else:
                self.rep_cards["top_plant"].val_label.config(text="N/A")

            # Low stock count (<= 10)
            low_stock_list = db.get_low_stock_plants(threshold=10)
            self.rep_cards["crit_count"].val_label.config(
                text=str(len(low_stock_list)))

            # Sum of units sold
            perf_rows = db.get_plant_sales_performance()
            total_units = sum(r[2] for r in perf_rows)
            self.rep_cards["units_sold"].val_label.config(
                text=str(total_units))

            # Populate Performance Treeview
            for item in self.report_tree.get_children():
                self.report_tree.delete(item)

            for i, row in enumerate(perf_rows):
                name, cat, sold, rev, stock, status = row
                tag = "critical" if stock <= 10 else ("oddrow" if i % 2 == 0 else "evenrow")
                display = (
                    name, cat, f"{sold} sold",
                    f"₹{rev:,.0f}", f"{stock} in stock", status
                )
                self.report_tree.insert("", "end", values=display, tags=(tag,))

        except sqlite3.Error as e:
            messagebox.showerror("Reports Database Error",
                                 f"❌ Failed to load analytics report:\n{e}")

    # ==================================================================
    #  PLANT CRUD OPERATIONS (calls database.py)
    # ==================================================================

    def add_plant(self):
        """Add a new plant to the database."""
        if not validate_plant_fields(
            self.plant_common.get().strip(),
            self.plant_botanical.get().strip(),
            self.plant_category.get().strip(),
            self.plant_pot.get().strip(),
            self.plant_price.get().strip(),
            self.plant_qty.get().strip(),
            self.plant_sun.get().strip()
        ):
            return
        try:
            db.add_plant(
                self.plant_common.get().strip(),
                self.plant_botanical.get().strip(),
                self.plant_category.get().strip(),
                self.plant_pot.get().strip(),
                float(self.plant_price.get().strip()),
                int(self.plant_qty.get().strip()),
                self.plant_sun.get().strip()
            )
            messagebox.showinfo("Success", "✅ Plant added successfully!")
            self.clear_plant_fields()
            self.load_plants()
            self.refresh_plant_dropdown()
            self.refresh_dashboard()
        except ValueError as e:
            messagebox.showerror("Input Value Error",
                                 f"⚠️ Invalid numeric value:\n{e}")
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Constraint violation while adding plant:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to add plant:\n{e}")

    def update_plant(self):
        """Update the selected plant record."""
        selected = self.plant_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "⚠️ Please select a plant to update.")
            return
        if not validate_plant_fields(
            self.plant_common.get().strip(),
            self.plant_botanical.get().strip(),
            self.plant_category.get().strip(),
            self.plant_pot.get().strip(),
            self.plant_price.get().strip(),
            self.plant_qty.get().strip(),
            self.plant_sun.get().strip()
        ):
            return

        plant_id = self.plant_tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm Update", f"Update plant ID {plant_id}?"):
            return
        try:
            db.update_plant(
                plant_id,
                self.plant_common.get().strip(),
                self.plant_botanical.get().strip(),
                self.plant_category.get().strip(),
                self.plant_pot.get().strip(),
                float(self.plant_price.get().strip()),
                int(self.plant_qty.get().strip()),
                self.plant_sun.get().strip()
            )
            messagebox.showinfo("Success", "✅ Plant updated successfully!")
            self.clear_plant_fields()
            self.load_plants()
            self.refresh_plant_dropdown()
            self.refresh_dashboard()
        except ValueError as e:
            messagebox.showerror("Input Value Error",
                                 f"⚠️ Invalid numeric value:\n{e}")
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Constraint violation while updating plant:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to update plant:\n{e}")

    def delete_plant(self):
        """Delete the selected plant and its related sales."""
        selected = self.plant_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "⚠️ Please select a plant to delete.")
            return
        plant_id = self.plant_tree.item(selected[0])["values"][0]
        plant_name = self.plant_tree.item(selected[0])["values"][1]
        if not messagebox.askyesno(
                "Confirm Delete",
                f"⚠️ Delete \"{plant_name}\" (ID: {plant_id})?\n\n"
                "This will also remove all related sales records."):
            return
        try:
            db.delete_plant(plant_id)
            messagebox.showinfo("Success", "🗑️ Plant deleted successfully!")
            self.clear_plant_fields()
            self.load_plants()
            self.load_sales()
            self.refresh_plant_dropdown()
            self.refresh_dashboard()
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Cannot delete plant due to foreign key constraint:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to delete plant:\n{e}")

    def load_plants(self):
        """Load all plants into the Treeview with low stock highlight."""
        for item in self.plant_tree.get_children():
            self.plant_tree.delete(item)
        try:
            rows = db.get_all_plants()
            for i, row in enumerate(rows):
                display = list(row)
                display[5] = f"₹{row[5]:.0f}"
                stock = int(row[6])
                # Screenshot 2 logic: Orange rows = low stock (<= 10)
                if stock <= 10:
                    tag = "lowstock"
                else:
                    tag = "oddrow" if i % 2 == 0 else "evenrow"
                self.plant_tree.insert("", "end", values=display, tags=(tag,))
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to load plants:\n{e}")

    def search_plants(self):
        """Search / filter plants by keyword and category."""
        keyword = self.plant_search.get().strip()
        cat_filter = self.plant_filter_cat.get().strip()
        for item in self.plant_tree.get_children():
            self.plant_tree.delete(item)
        try:
            rows = db.search_plants(keyword, cat_filter)
            for i, row in enumerate(rows):
                display = list(row)
                display[5] = f"₹{row[5]:.0f}"
                stock = int(row[6])
                if stock <= 10:
                    tag = "lowstock"
                else:
                    tag = "oddrow" if i % 2 == 0 else "evenrow"
                self.plant_tree.insert("", "end", values=display, tags=(tag,))
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Search failed:\n{e}")

    def _reset_plant_search(self):
        """Clear search and reload all plants."""
        self.plant_search.delete(0, tk.END)
        self.plant_filter_cat.set("All")
        self.load_plants()

    def on_plant_select(self, event):
        """Populate form when a plant row is selected."""
        selected = self.plant_tree.selection()
        if not selected:
            return
        values = self.plant_tree.item(selected[0])["values"]
        self.clear_plant_fields()
        self.plant_common.insert(0, values[1])
        self.plant_botanical.insert(0, values[2])
        self.plant_category.set(values[3])
        self.plant_pot.set(values[4])
        price_str = str(values[5]).replace("₹", "").replace(",", "")
        self.plant_price.insert(0, price_str)
        self.plant_qty.delete(0, tk.END)
        self.plant_qty.insert(0, values[6])
        self.plant_sun.set(values[7])

    def clear_plant_fields(self):
        """Clear all plant form fields."""
        self._clear_entries(
            self.plant_common, self.plant_botanical,
            self.plant_category, self.plant_pot,
            self.plant_price, self.plant_qty, self.plant_sun)

    # ==================================================================
    #  SALES CRUD OPERATIONS (calls database.py)
    # ==================================================================

    def refresh_plant_dropdown(self):
        """Refresh the plant dropdown in Sales tab."""
        try:
            rows = db.get_plant_list()
            self.plant_map = {}
            display_list = []
            for r in rows:
                key = f"{r[0]} – {r[1]}  (₹{r[2]:.0f})"
                self.plant_map[key] = r[0]
                display_list.append(key)
            self.sale_plant["values"] = display_list
        except sqlite3.Error:
            self.plant_map = {}
            self.sale_plant["values"] = []

    def on_sale_plant_change(self, event):
        """Update stock indicator and recalculate total."""
        self.calc_total()
        try:
            plant_key = self.sale_plant.get().strip()
            plant_id = self.plant_map.get(plant_key)
            if plant_id:
                stock = db.get_plant_stock(plant_id)
                if stock is not None:
                    color = self.LOW_STOCK_FG if stock <= 10 else self.STAT_GREEN
                    prefix = "⚠️ Critical Stock: " if stock <= 10 else "📦 Available Stock: "
                    self.stock_indicator.config(
                        text=f"{prefix}{stock} units", fg=color)
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to check stock:\n{e}")

    def calc_total(self):
        """Auto-calculate total price = unit_price × qty."""
        try:
            plant_key = self.sale_plant.get().strip()
            qty = int(self.sale_qty.get().strip())
            if plant_key and qty > 0:
                plant_id = self.plant_map.get(plant_key)
                if plant_id:
                    price = db.get_plant_price(plant_id)
                    if price:
                        total = price * qty
                        self.sale_total.configure(state="normal")
                        self.sale_total.delete(0, tk.END)
                        self.sale_total.insert(0, f"{total:.2f}")
                        self.sale_total.configure(state="readonly")
                        return
        except (ValueError, TypeError, sqlite3.Error):
            pass
        self.sale_total.configure(state="normal")
        self.sale_total.delete(0, tk.END)
        self.sale_total.configure(state="readonly")

    def add_sale(self):
        """Record a new sale."""
        if not validate_sale_fields(
            self.sale_plant.get().strip(),
            self.sale_customer.get().strip(),
            self.sale_qty.get().strip(),
            self.sale_date.get().strip()
        ):
            return

        plant_key = self.sale_plant.get().strip()
        plant_id  = self.plant_map.get(plant_key)
        qty       = int(self.sale_qty.get().strip())

        stock = db.get_plant_stock(plant_id)
        if stock is not None and stock < qty:
            messagebox.showwarning(
                "Insufficient Stock",
                f"⚠️ Only {stock} units available.\n"
                f"Cannot sell {qty} units.")
            return

        self.calc_total()
        total_str = self.sale_total.get().strip()
        total_price = float(total_str) if total_str else 0

        try:
            db.add_sale(plant_id, qty, self.sale_date.get().strip(),
                        total_price, self.sale_customer.get().strip())
            messagebox.showinfo("Success", "✅ Sale recorded successfully!")
            self.clear_sale_fields()
            self.load_sales()
            self.load_plants()
            self.refresh_dashboard()
            self.refresh_reports()
        except ValueError as e:
            messagebox.showerror("Input Value Error",
                                 f"⚠️ Invalid numeric input for sale:\n{e}")
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Foreign key or constraint violation:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to record sale:\n{e}")

    def update_sale(self):
        """Update the selected sale record."""
        selected = self.sale_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "⚠️ Please select a sale to update.")
            return
        if not validate_sale_fields(
            self.sale_plant.get().strip(),
            self.sale_customer.get().strip(),
            self.sale_qty.get().strip(),
            self.sale_date.get().strip()
        ):
            return

        sale_id = self.sale_tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm Update", f"Update sale ID {sale_id}?"):
            return

        plant_key = self.sale_plant.get().strip()
        plant_id  = self.plant_map.get(plant_key)
        self.calc_total()
        total_str = self.sale_total.get().strip()
        total_price = float(total_str) if total_str else 0

        try:
            db.update_sale(sale_id, plant_id,
                           int(self.sale_qty.get().strip()),
                           self.sale_date.get().strip(),
                           total_price,
                           self.sale_customer.get().strip())
            messagebox.showinfo("Success", "✅ Sale updated successfully!")
            self.clear_sale_fields()
            self.load_sales()
            self.load_plants()
            self.refresh_dashboard()
            self.refresh_reports()
        except ValueError as e:
            messagebox.showwarning("Stock / Input Error", f"⚠️ {e}")
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Foreign key or constraint violation:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to update sale:\n{e}")

    def delete_sale(self):
        """Delete the selected sale and restore stock."""
        selected = self.sale_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "⚠️ Please select a sale to delete.")
            return
        sale_id = self.sale_tree.item(selected[0])["values"][0]
        if not messagebox.askyesno("Confirm Delete", f"⚠️ Delete sale ID {sale_id}?"):
            return
        try:
            db.delete_sale(sale_id)
            messagebox.showinfo("Success", "🗑️ Sale deleted successfully!")
            self.clear_sale_fields()
            self.load_sales()
            self.load_plants()
            self.refresh_dashboard()
            self.refresh_reports()
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Integrity Error",
                                 f"❌ Constraint violation while deleting sale:\n{e}")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to delete sale:\n{e}")

    def load_sales(self):
        """Load all sales into the Treeview."""
        for item in self.sale_tree.get_children():
            self.sale_tree.delete(item)
        try:
            for i, row in enumerate(db.get_all_sales()):
                display = list(row)
                display[4] = f"₹{row[4]:,.0f}"
                tag = "oddrow" if i % 2 == 0 else "evenrow"
                self.sale_tree.insert("", "end", values=display, tags=(tag,))
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Failed to load sales:\n{e}")

    def search_sales(self):
        """Search sales by customer name or plant name."""
        keyword = self.sale_search.get().strip()
        if not keyword:
            self.load_sales()
            return
        for item in self.sale_tree.get_children():
            self.sale_tree.delete(item)
        try:
            for i, row in enumerate(db.search_sales(keyword)):
                display = list(row)
                display[4] = f"₹{row[4]:,.0f}"
                tag = "oddrow" if i % 2 == 0 else "evenrow"
                self.sale_tree.insert("", "end", values=display, tags=(tag,))
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"❌ Search failed:\n{e}")

    def _reset_sale_search(self):
        """Clear search and reload all sales."""
        self.sale_search.delete(0, tk.END)
        self.load_sales()

    def on_sale_select(self, event):
        """Populate form when a sale row is selected."""
        selected = self.sale_tree.selection()
        if not selected:
            return
        values = self.sale_tree.item(selected[0])["values"]
        self.clear_sale_fields()

        plant_name = str(values[1])
        for key in self.plant_map:
            # Keys are formatted as "<id> – <common_name>  (₹<price>)"
            if " – " in key:
                extracted_name = key.split(" – ", 1)[1].rsplit("  (", 1)[0]
                if extracted_name == plant_name:
                    self.sale_plant.set(key)
                    break

        self.sale_qty.delete(0, tk.END)
        self.sale_qty.insert(0, values[2])
        self.sale_date.delete(0, tk.END)
        self.sale_date.insert(0, values[3])
        self.sale_customer.insert(0, values[5])

        total_str = str(values[4]).replace("₹", "").replace(",", "")
        self.sale_total.configure(state="normal")
        self.sale_total.delete(0, tk.END)
        self.sale_total.insert(0, total_str)
        self.sale_total.configure(state="readonly")

        self.on_sale_plant_change(None)

    def clear_sale_fields(self):
        """Clear all sale form fields."""
        self._clear_entries(
            self.sale_plant, self.sale_customer,
            self.sale_qty, self.sale_date, self.sale_total)
        self.sale_date.insert(0, str(date.today()))
        self.sale_qty.delete(0, tk.END)
        self.sale_qty.insert(0, "1")
        self.stock_indicator.config(text="")

    def _clear_entries(self, *widgets):
        """Clear a list of Entry / Combobox / Spinbox widgets."""
        for w in widgets:
            if isinstance(w, ttk.Combobox):
                w.set("")
            elif isinstance(w, tk.Spinbox):
                w.delete(0, tk.END)
                w.insert(0, "0")
            elif isinstance(w, tk.Entry):
                state = w.cget("state")
                if state == "readonly":
                    w.configure(state="normal")
                    w.delete(0, tk.END)
                    w.configure(state="readonly")
                else:
                    w.delete(0, tk.END)

    def _on_tab_change(self, event):
        """Refresh tab contents when switched."""
        idx = self.notebook.index("current")
        if idx == 0:
            self.refresh_dashboard()
        elif idx == 1:
            self.load_plants()
        elif idx == 2:
            self.load_sales()
            self.refresh_plant_dropdown()
        elif idx == 3:
            self.refresh_reports()


# ══════════════════════════════════════════════════════════════════
#  APPLICATION ENTRY POINT
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    create_tables()          # Create tables if not exist
    insert_sample_data()     # Insert sample data if tables empty
    root = tk.Tk()           # Create main Tkinter window
    app = NurseryApp(root)   # Build the GUI application
    root.mainloop()          # Start the event loop
