"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : benchmarks/generator.py
Purpose     : Synthetic Benchmark Dataset Generator

Generates realistic supplier and purchase Excel workbooks for
performance benchmarking.

Author      : SYJ Open Source
License     : MIT
Version     : 1.1.0
==============================================================================
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import argparse

from openpyxl import Workbook

# ============================================================================
# CONFIGURATION
# ============================================================================

HEADERS = [
    "Supplier Name",
    "GSTIN",
    "Invoice Number",
    "Invoice Date",
    "Taxable Value",
    "GST Rate",
    "CGST",
    "SGST",
    "IGST",
    "CESS",
    "Total Amount",
]

GSTINS = [
    "29ABCDE1234F1Z5",
    "27PQRSX5678K1Z2",
    "36LMNOP9876A1Z8",
    "07AAACB2233C1Z9",
    "19XYZAB4321D1Z1",
]

SUPPLIERS = [
    "ABC Traders",
    "XYZ Enterprises",
    "Sunrise Industries",
    "National Distributors",
    "Prime Supplies",
]

GST_RATE = Decimal("18.00")

random.seed(42)

# ============================================================================
# HELPERS
# ============================================================================


def random_invoice(index: int) -> list:
    """
    Generate one realistic invoice row.
    """

    taxable = Decimal(random.randint(1000, 50000))

    cgst = (taxable * Decimal("0.09")).quantize(
        Decimal("0.01")
    )

    sgst = cgst

    total = taxable + cgst + sgst

    invoice_date = (
        date(2026, 4, 1)
        + timedelta(days=random.randint(0, 29))
    )

    return [
        random.choice(SUPPLIERS),
        random.choice(GSTINS),
        f"INV{index:06d}",
        invoice_date.isoformat(),
        float(taxable),
        float(GST_RATE),
        float(cgst),
        float(sgst),
        0.00,
        0.00,
        float(total),
    ]


def write_workbook(
    path: Path,
    rows: list[list],
) -> None:
    """
    Save workbook.
    """

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Invoices"

    sheet.append(HEADERS)

    for row in rows:
        sheet.append(row)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    workbook.save(path)
    workbook.close()


# ============================================================================
# GENERATOR
# ============================================================================


def generate_dataset(
    count: int,
    output_directory: Path,
) -> tuple[Path, Path]:
    """
    Generate supplier and purchase datasets.
    """

    supplier_rows: list[list] = []
    purchase_rows: list[list] = []

    for index in range(1, count + 1):

        row = random_invoice(index)

        supplier_rows.append(row.copy())
        purchase_rows.append(row.copy())

    supplier_file = (
        output_directory
        / "supplier.xlsx"
    )

    purchase_file = (
        output_directory
        / "purchase.xlsx"
    )

    write_workbook(
        supplier_file,
        supplier_rows,
    )

    write_workbook(
        purchase_file,
        purchase_rows,
    )

    return supplier_file, purchase_file


# ============================================================================
# CLI
# ============================================================================


def main() -> None:
    """
    Command-line entry point.
    """

    parser = argparse.ArgumentParser(
        description="Generate benchmark datasets."
    )

    parser.add_argument(
        "count",
        type=int,
        help="Number of invoices",
    )

    args = parser.parse_args()

    directory = (
        Path("benchmarks")
        / "datasets"
        / str(args.count)
    )

    supplier, purchase = generate_dataset(
        args.count,
        directory,
    )

    print()
    print("Dataset generated successfully")
    print("-----------------------------")
    print(f"Invoices : {args.count}")
    print(f"Supplier : {supplier}")
    print(f"Purchase : {purchase}")


if __name__ == "__main__":
    main()
