"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_reconciliation.py
Purpose     : Reconciliation Report Worksheet

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from core.report_helpers import (
    autosize_and_finalize,
    create_sheet,
    set_tab_color,
    write_table_headers,
    append_row,
)

from core.report_styles import (
    GREEN,
    apply_title_style,
    apply_status_style,
)

from models.report_context import ReportContext
from models.reconciliation_result import ReconciliationResult


HEADERS = [
    "Invoice Number",
    "GSTIN",
    "Invoice Date",
    "Supplier Taxable",
    "Purchase Taxable",
    "Supplier CGST",
    "Purchase CGST",
    "Supplier SGST",
    "Purchase SGST",
    "Supplier IGST",
    "Purchase IGST",
    "Supplier CESS",
    "Purchase CESS",
    "Supplier Total",
    "Purchase Total",
    "Status",
    "Mismatch Count",
    "Mismatches",
    "Supplier IMS Status",
    "Supplier ITC Availability",
    "Amendment Table",
    "Original Invoice Number",
    "Original Invoice Date",
]


# ============================================================================
# SHEET CREATION
# ============================================================================


def _create_reconciliation_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create reconciliation worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Reconciliation",
    )

    set_tab_color(
        worksheet,
        GREEN,
    )

    return worksheet


def _create_title(
    worksheet: Worksheet,
) -> None:
    """
    Create worksheet title.
    """

    worksheet["A1"] = (
        "Invoice Reconciliation"
    )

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


def _append_result(
    worksheet: Worksheet,
    result: ReconciliationResult,
) -> None:
    """
    Append one reconciliation result to the worksheet.
    """

    supplier = result.supplier
    purchase = result.purchase

    mismatches = ", ".join(
        result.mismatches
    )

    row = append_row(
        worksheet,
        [
            supplier.invoice_number,
            supplier.gstin,
            supplier.invoice_date,
            supplier.taxable_value,
            purchase.taxable_value,
            supplier.cgst,
            purchase.cgst,
            supplier.sgst,
            purchase.sgst,
            supplier.igst,
            purchase.igst,
            supplier.cess,
            purchase.cess,
            supplier.total_amount,
            purchase.total_amount,
            result.status,
            result.mismatch_count,
            mismatches,
            supplier.ims_status,
            supplier.itc_availability,
            supplier.amendment_table,
            supplier.original_invoice_number,
            supplier.original_invoice_date,
        ],
    )

    status_cell = worksheet.cell(
        row=row,
        column=16,
    )

    apply_status_style(
        status_cell,
        result.status,
    )

    mismatch_cell = worksheet.cell(
        row=row,
        column=18,
    )

    if result.mismatches:
        apply_status_style(
            mismatch_cell,
            "MISMATCH",
        )

# ============================================================================
# WORKSHEET BUILDER
# ============================================================================


def _build_reconciliation(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Populate the reconciliation worksheet.
    """

    for result in context.reconciliation_results:

        _append_result(
            worksheet,
            result,
        )

    autosize_and_finalize(
        worksheet,
    )


# ============================================================================
# PUBLIC API
# ============================================================================


def create_reconciliation(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Create and populate the reconciliation worksheet.

    Parameters
    ----------
    workbook
        Destination workbook.

    context
        Shared report context.

    Returns
    -------
    Worksheet
        The generated worksheet.
    """

    worksheet = _create_reconciliation_sheet(
        workbook,
    )

    _create_title(
        worksheet,
    )

    _build_reconciliation(
        worksheet,
        context,
    )

    return worksheet

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    "HEADERS",
    "create_reconciliation",
]
