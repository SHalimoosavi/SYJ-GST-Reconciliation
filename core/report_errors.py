"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_errors.py
Purpose     : Processing Errors & Diagnostics Worksheet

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
    RED,
    apply_title_style,
)

from models.report_context import ReportContext


HEADERS = [
    "Category",
    "Message",
]


# ============================================================================
# SHEET CREATION
# ============================================================================


def _create_errors_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create Errors worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Errors",
    )

    set_tab_color(
        worksheet,
        RED,
    )

    return worksheet


def _create_title(
    worksheet: Worksheet,
) -> None:
    """
    Create worksheet title.
    """

    worksheet["A1"] = (
        "Processing Errors & Diagnostics"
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
# DIAGNOSTICS
# ============================================================================


def _append_error(
    worksheet: Worksheet,
    category: str,
    message: str,
) -> None:
    """
    Append one diagnostics row.
    """

    append_row(
        worksheet,
        [
            category,
            message,
        ],
    )


def _build_errors_sheet(worksheet: Worksheet, context: ReportContext) -> None:
    """Only actionable diagnostics; totals belong on Summary."""
    for label, duplicates in (("Supplier", context.supplier_duplicates),
                              ("Purchase", context.purchase_duplicates)):
        for group in duplicates.duplicate_groups:
            _append_error(worksheet, f"{label} duplicate", f"{group.key}: {group.count} invoices")
    for result in context.reconciliation_results:
        if not result.is_match:
            _append_error(worksheet, "Invoice mismatch",
                          f"{result.supplier.invoice_number}: {', '.join(result.mismatches)}")
    autosize_and_finalize(worksheet)


# ============================================================================
# PUBLIC API
# ============================================================================


def create_errors_report(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Create the Errors & Diagnostics worksheet.

    Parameters
    ----------
    workbook
        Destination workbook.

    context
        Shared report context.

    Returns
    -------
    Worksheet
        Generated worksheet.
    """

    worksheet = _create_errors_sheet(
        workbook,
    )

    _create_title(
        worksheet,
    )

    _build_errors_sheet(
        worksheet,
        context,
    )

    return worksheet


__all__ = [
    "HEADERS",
    "create_errors_report",
]
