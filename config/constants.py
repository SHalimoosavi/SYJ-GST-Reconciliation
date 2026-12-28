"""
===========================================================================
SYJ GST Invoice Reconciliation Tool
---------------------------------------------------------------------------

File        : config/constants.py
Purpose     : Central application constants

This module contains every constant used throughout the application.

Nothing should be hardcoded anywhere else in the project.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
===========================================================================
"""

from pathlib import Path

# ==========================================================================
# APPLICATION INFORMATION
# ==========================================================================

APP_NAME = "SYJ GST Invoice Reconciliation Tool"

APP_SHORT_NAME = "SYJ GST"

VERSION = "1.1.0"

AUTHOR = "SYJ Open Source"

LICENSE = "MIT"

# ==========================================================================
# PROJECT PATHS
# ==========================================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

REPORTS_DIR = ROOT_DIR / "reports"

SAMPLES_DIR = ROOT_DIR / "samples"

DOCS_DIR = ROOT_DIR / "docs"

# ==========================================================================
# SUPPORTED FILE TYPES
# ==========================================================================

SUPPORTED_EXTENSIONS = {
    ".xlsx",
}

# ==========================================================================
# EXCEL REPORT SHEETS
# ==========================================================================

SUMMARY_SHEET = "Summary"

MATCHED_SHEET = "Matched"

MISSING_BOOKS_SHEET = "Missing in Books"

MISSING_SUPPLIER_SHEET = "Missing in Supplier"

GST_MISMATCH_SHEET = "GST Mismatch"

DUPLICATE_SHEET = "Duplicates"

VALIDATION_SHEET = "Validation Errors"

# ==========================================================================
# STANDARD COLUMN NAMES
# ==========================================================================

COL_SUPPLIER_NAME = "supplier_name"

COL_GSTIN = "gstin"

COL_INVOICE_NUMBER = "invoice_number"

COL_INVOICE_DATE = "invoice_date"

COL_TAXABLE_VALUE = "taxable_value"

COL_GST_RATE = "gst_rate"

COL_CGST = "cgst"

COL_SGST = "sgst"

COL_IGST = "igst"

COL_CESS = "cess"

COL_TOTAL_AMOUNT = "total_amount"

# ==========================================================================
# MANDATORY COLUMNS
# ==========================================================================

MANDATORY_COLUMNS = [
    COL_GSTIN,
    COL_INVOICE_NUMBER,
    COL_INVOICE_DATE,
    COL_TAXABLE_VALUE,
]

# ==========================================================================
# RECONCILIATION STATUS
# ==========================================================================

STATUS_MATCHED = "Matched"

STATUS_MISSING_BOOKS = "Missing in Books"

STATUS_MISSING_SUPPLIER = "Missing in Supplier"

STATUS_DUPLICATE = "Duplicate"

STATUS_GST_MISMATCH = "GST Mismatch"

STATUS_VALIDATION_ERROR = "Validation Error"

# ==========================================================================
# NUMERIC SETTINGS
# ==========================================================================

ROUNDING_PRECISION = 2

AMOUNT_TOLERANCE = 0.01

# ==========================================================================
# EXCEL COLORS
# ==========================================================================

COLOR_GREEN = "C6EFCE"

COLOR_RED = "FFC7CE"

COLOR_YELLOW = "FFEB9C"

COLOR_BLUE = "D9EAD3"

COLOR_HEADER = "1F4E78"

HEADER_FONT_COLOR = "FFFFFF"

# ==========================================================================
# DEFAULT REPORT NAME
# ==========================================================================

DEFAULT_REPORT_NAME = "Mismatch_Report.xlsx"
