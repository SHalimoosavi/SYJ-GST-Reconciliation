"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : samples/create_samples.py
Purpose     : Generate sample Excel files

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parent

HEADERS = [
    "GSTIN",
    "Invoice No",
    "Invoice Date",
    "Taxable Value",
    "CGST",
    "SGST",
    "IGST",
    "CESS",
    "Total Amount",
]

SUPPLIER_ROWS = [
    [
        "29ABCDE1234F1Z5",
        "INV001",
        "01/04/2026",
        1000,
        90,
        90,
        0,
        0,
        1180,
    ],
    [
        "29ABCDE1234F1Z5",
        "INV002",
        "02/04/2026",
        2000,
        180,
        180,
        0,
        0,
        2360,
    ],
]

PURCHASE_ROWS = [
    [
        "29ABCDE1234F1Z5",
        "INV001",
        "01/04/2026",
        1000,
        90,
        90,
        0,
        0,
        1180,
    ],
    [
        "29ABCDE1234F1Z5",
        "INV003",
        "03/04/2026",
        1500,
        135,
        135,
        0,
        0,
        1770,
    ],
]

INVALID_ROWS = [
    [
        "ABCDE",
        "INV100",
        "xyz",
        "ABC",
        0,
        0,
        0,
        0,
        0,
    ],
    [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
]


def create_workbook(
    filename: str,
    rows: list[list],
) -> None:
    """
    Create a sample workbook.
    """

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Invoices"

    sheet.append(HEADERS)

    for row in rows:
        sheet.append(row)

    workbook.save(ROOT / filename)

def main() -> None:
    """
    Generate all sample Excel workbooks.
    """

    create_workbook(
        "supplier_sample.xlsx",
        SUPPLIER_ROWS,
    )

    create_workbook(
        "purchase_sample.xlsx",
        PURCHASE_ROWS,
    )

    create_workbook(
        "invalid_sample.xlsx",
        INVALID_ROWS,
    )


if __name__ == "__main__":
    main()
