"""
=============================================================================
  validators.py — Input Validation Module
  -----------------------------------------
  Contains all validation functions for the Plant Nursery Tracker.
  Uses regex patterns and non-empty checks to validate user inputs.
  Displays messagebox alerts when validation fails.
=============================================================================
"""

import re                       # Regular expressions for pattern matching
from datetime import datetime   # Date parsing & ValueError validation
from tkinter import messagebox  # Alert dialogs for validation errors


def validate_plant_fields(common, botanical, category, pot, price, qty, sun):
    """
    Validate all plant form fields.

    Parameters:
        common    (str): Common name of the plant
        botanical (str): Botanical / scientific name
        category  (str): Plant category (Flowering, Succulents, etc.)
        pot       (str): Pot size selection
        price     (str): Unit price as string
        qty       (str): Stock quantity as string
        sun       (str): Sun requirement selection

    Returns:
        bool: True if all fields are valid, False otherwise.
    """
    # ── Non-empty checks ──
    if not common:
        messagebox.showwarning("Validation Error",
                               "⚠️ Common Name cannot be empty.")
        return False

    if not botanical:
        messagebox.showwarning("Validation Error",
                               "⚠️ Botanical Name cannot be empty.")
        return False

    # ── Regex: Botanical name must contain only letters, spaces, periods ──
    if not re.match(r"^[A-Za-z\s.]+$", botanical):
        messagebox.showwarning("Validation Error",
                               "⚠️ Botanical Name must contain only "
                               "letters, spaces, and periods.\n"
                               "Example: Rosa indica")
        return False

    if not category:
        messagebox.showwarning("Validation Error",
                               "⚠️ Please select a Plant Category.")
        return False

    if not pot:
        messagebox.showwarning("Validation Error",
                               "⚠️ Please select a Pot Size.")
        return False

    # ── Numeric type conversion & validation (ValueError handling) ──
    try:
        price_val = float(price)
        if price_val <= 0:
            messagebox.showwarning("Validation Error",
                                   "⚠️ Unit Price must be greater than 0.\nExample: 150.50")
            return False
    except ValueError:
        messagebox.showwarning("Validation Error",
                               "⚠️ Unit Price must be a valid numeric value.\nExample: 250.00")
        return False

    try:
        qty_val = int(qty)
        if qty_val < 0:
            messagebox.showwarning("Validation Error",
                                   "⚠️ Stock Quantity cannot be negative.")
            return False
    except ValueError:
        messagebox.showwarning("Validation Error",
                               "⚠️ Stock Quantity must be a valid whole number integer.")
        return False

    if not sun:
        messagebox.showwarning("Validation Error",
                               "⚠️ Please select a Sun Requirement.")
        return False

    return True


def validate_sale_fields(plant, customer, qty, sale_date):
    """
    Validate all sale form fields.

    Parameters:
        plant     (str): Selected plant from dropdown
        customer  (str): Customer name
        qty       (str): Sale quantity as string
        sale_date (str): Sale date as string

    Returns:
        bool: True if all fields are valid, False otherwise.
    """
    if not plant:
        messagebox.showwarning("Validation Error",
                               "⚠️ Please select a Plant from the dropdown.")
        return False

    if not customer:
        messagebox.showwarning("Validation Error",
                               "⚠️ Customer Name cannot be empty.")
        return False

    # ── Regex: Customer name must contain only letters, spaces, periods ──
    if not re.match(r"^[A-Za-z\s.]+$", customer):
        messagebox.showwarning("Validation Error",
                               "⚠️ Customer Name must contain only "
                               "letters, spaces, and periods.")
        return False

    # ── Numeric type conversion & validation (ValueError handling) ──
    try:
        qty_val = int(qty)
        if qty_val <= 0:
            messagebox.showwarning("Validation Error",
                                   "⚠️ Quantity must be greater than zero.")
            return False
    except ValueError:
        messagebox.showwarning("Validation Error",
                               "⚠️ Quantity must be a valid positive integer.")
        return False

    # ── Regex & calendar date validation (ValueError handling) ──
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", sale_date):
        messagebox.showwarning("Validation Error",
                               "⚠️ Sale Date must be in YYYY-MM-DD format.\n"
                               "Example: 2026-11-22")
        return False
    try:
        datetime.strptime(sale_date, "%Y-%m-%d")
    except ValueError:
        messagebox.showwarning("Validation Error",
                               "⚠️ Sale Date is not a valid calendar date.\n"
                               "Example: 2026-11-22")
        return False

    return True
