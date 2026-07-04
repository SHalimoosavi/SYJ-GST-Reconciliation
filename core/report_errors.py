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


def _append_duplicate_summary(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Append duplicate detection summary.
    """

    _append_error(
        worksheet,
        "Supplier Duplicates",
        (
            f"{context.supplier_duplicates.duplicate_count} "
            "duplicate group(s) detected."
        ),
    )

    _append_error(
        worksheet,
        "Purchase Duplicates",
        (
            f"{context.purchase_duplicates.duplicate_count} "
            "duplicate group(s) detected."
        ),
    )


def _append_statistics_summary(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Append reconciliation statistics summary.
    """

    stats = context.statistics

    _append_error(
        worksheet,
        "Matched Invoices",
        str(stats.matched_total),
    )

    _append_error(
        worksheet,
        "Perfect Matches",
        str(stats.perfect_matches),
    )

    _append_error(
        worksheet,
        "Mismatches",
        str(stats.mismatches),
    )

    _append_error(
        worksheet,
        "Supplier Only",
        str(stats.supplier_only),
    )

    _append_error(
        worksheet,
        "Purchase Only",
        str(stats.purchase_only),
    )


def _append_reconciliation_summary(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Append reconciliation mismatch details.
    """

    if not context.reconciliation_results:

        _append_error(
            worksheet,
            "Reconciliation",
            "No reconciliation results available.",
        )

        return

    mismatch_found = False

    for result in context.reconciliation_results:

        if result.is_match:
            continue

        mismatch_found = True

        _append_error(
            worksheet,
            result.supplier.invoice_number,
            ", ".join(result.mismatches),
        )

    if not mismatch_found:

        _append_error(
            worksheet,
            "Reconciliation",
            "No invoice mismatches detected.",
        )

# ============================================================================
# SHEET BUILDER
# ============================================================================


def _build_errors_sheet(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Populate the diagnostics worksheet.
    """

    _append_statistics_summary(
        worksheet,
        context,
    )

    _append_duplicate_summary(
        worksheet,
        context,
    )

    _append_reconciliation_summary(
        worksheet,
        context,
    )

    autosize_and_finalize(
        worksheet,
    )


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
