"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_unmatched.py
Purpose     : Supplier Only / Purchase Only Report Generator

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from core.report_helpers import (
    append_row,
    autosize_and_finalize,
    create_sheet,
    set_tab_color,
    write_table_headers,
)

from core.report_styles import (
    ORANGE,
    YELLOW,
    apply_title_style,
)

from models.invoice import Invoice
from models.report_context import ReportContext


HEADERS = [
    "Invoice Number",
    "GSTIN",
    "Invoice Date",
    "Taxable Value",
    "CGST",
    "SGST",
    "IGST",
    "CESS",
    "Total Amount",
    "Source",
    "IMS Status",
    "ITC Availability",
    "Amendment Table",
    "Original Invoice Number",
    "Original Invoice Date",
]


# ============================================================================
# SHEET HELPERS
# ============================================================================


def _create_supplier_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create Supplier Only worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Supplier Only",
    )

    set_tab_color(
        worksheet,
        YELLOW,
    )

    return worksheet


def _create_purchase_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create Purchase Only worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Purchase Only",
    )

    set_tab_color(
        worksheet,
        ORANGE,
    )

    return worksheet


def _create_title(
    worksheet: Worksheet,
    title: str,
) -> None:
    """
    Create worksheet title.
    """

    worksheet["A1"] = title

    apply_title_style(
        worksheet["A1"]
    )

    worksheet.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=len(HEADERS),
    )

    write_table_headers(
        worksheet,
        HEADERS,
        row=2,
    )

# ============================================================================
# ROW WRITER
# ============================================================================


def _append_invoice(
    worksheet: Worksheet,
    invoice: Invoice,
) -> None:
    """
    Append a single invoice to the worksheet.
    """

    append_row(
        worksheet,
        [
            invoice.invoice_number,
            invoice.gstin,
            invoice.invoice_date,
            invoice.taxable_value,
            invoice.cgst,
            invoice.sgst,
            invoice.igst,
            invoice.cess,
            invoice.total_amount,
            invoice.source,
            invoice.ims_status,
            invoice.itc_availability,
            invoice.amendment_table,
            invoice.original_invoice_number,
            invoice.original_invoice_date,
        ],
    )


# ============================================================================
# SHEET BUILDER
# ============================================================================


def _populate_sheet(
    worksheet: Worksheet,
    invoices: list[Invoice],
) -> None:
    """
    Populate a worksheet with invoices.
    """

    for invoice in invoices:

        _append_invoice(
            worksheet,
            invoice,
        )

    autosize_and_finalize(
        worksheet,
    )


def _build_supplier_sheet(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Build Supplier Only worksheet.
    """

    worksheet = _create_supplier_sheet(
        workbook,
    )

    _create_title(
        worksheet,
        "Supplier Only Invoices",
    )

    _populate_sheet(
        worksheet,
        context.matches.supplier_only,
    )

    return worksheet


def _build_purchase_sheet(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Build Purchase Only worksheet.
    """

    worksheet = _create_purchase_sheet(
        workbook,
    )

    _create_title(
        worksheet,
        "Purchase Only Invoices",
    )

    _populate_sheet(
        worksheet,
        context.matches.purchase_only,
    )

    return worksheet

# ============================================================================
# PUBLIC API
# ============================================================================


def create_unmatched_reports(
    workbook: Workbook,
    context: ReportContext,
) -> tuple[Worksheet, Worksheet]:
    """
    Create Supplier Only and Purchase Only worksheets.

    Parameters
    ----------
    workbook
        Destination workbook.

    context
        Shared report context.

    Returns
    -------
    tuple[Worksheet, Worksheet]
        (supplier_only_sheet, purchase_only_sheet)
    """

    supplier_sheet = _build_supplier_sheet(
        workbook,
        context,
    )

    purchase_sheet = _build_purchase_sheet(
        workbook,
        context,
    )

    return (
        supplier_sheet,
        purchase_sheet,
    )


__all__ = [
    "HEADERS",
    "create_unmatched_reports",
]
