"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_dashboard.py
Purpose     : Dashboard & Summary Worksheet Generator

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
    write_kv,
)
from core.report_helpers import (
    append_row,
    autosize_and_finalize,
    create_sheet,
    set_tab_color,
    write_kv,
)

from core.report_styles import (
    BLUE,
    DARK_BLUE,
    LIGHT_BLUE,
    apply_header_style,
    apply_section_style,
    apply_title_style,
)
from models.report_context import ReportContext


# ============================================================================
# PRIVATE HELPERS
# ============================================================================


def _create_dashboard_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create dashboard worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Dashboard",
    )

    set_tab_color(
        worksheet,
        DARK_BLUE,
    )

    return worksheet


def _create_summary_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create summary worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Summary",
    )

    set_tab_color(
        worksheet,
        BLUE,
    )

    return worksheet

# ============================================================================
# DASHBOARD
# ============================================================================


def _build_dashboard(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Build executive dashboard.
    """

    worksheet["A1"] = (
        context.application_name
    )

    apply_title_style(
        worksheet["A1"]
    )

    worksheet.merge_cells(
        "A1:D1"
    )

    row = 3

    worksheet.cell(
        row=row,
        column=1,
        value="EXECUTIVE SUMMARY",
    )

    apply_section_style(
        worksheet.cell(
            row=row,
            column=1,
        )
    )

    row += 2

    write_kv(
        worksheet,
        row,
        "Version",
        context.version,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Generated At",
        context.generated_at.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Supplier Workbook",
        context.supplier_filename,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Purchase Workbook",
        context.purchase_filename,
    )

    row += 3

    worksheet.cell(
        row=row,
        column=1,
        value="RECONCILIATION KPIs",
    )

    apply_section_style(
        worksheet.cell(
            row=row,
            column=1,
        )
    )

    row += 2

    write_kv(
        worksheet,
        row,
        "Supplier Invoices",
        context.statistics.supplier_total,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Purchase Invoices",
        context.statistics.purchase_total,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Matched",
        context.statistics.matched_total,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Perfect Matches",
        context.statistics.perfect_matches,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Mismatches",
        context.statistics.mismatches,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Supplier Only",
        context.statistics.supplier_only,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Purchase Only",
        context.statistics.purchase_only,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Supplier Duplicate Groups",
        context.supplier_duplicates.duplicate_count,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Purchase Duplicate Groups",
        context.purchase_duplicates.duplicate_count,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Pair accuracy % (matched pairs only)",
        context.statistics.match_percentage,
    )

    row += 1

    write_kv(
        worksheet,
        row,
        "Pair mismatch % (matched pairs only)",
        context.statistics.mismatch_percentage,
    )

    write_kv(worksheet, row + 1, "Supplier coverage % (unique valid)", context.statistics.supplier_match_rate)
    write_kv(worksheet, row + 2, "Purchase coverage % (unique valid)", context.statistics.purchase_match_rate)
    write_kv(worksheet, row + 3, "Estimated ITC at risk (₹; reconciliation estimate)", context.statistics.estimated_itc_at_risk if context.statistics.estimated_itc_at_risk is not None else "Requires GSTR-2B")
    write_kv(worksheet, row + 4, "Unavailable ITC (₹; source marked unavailable)", context.statistics.unavailable_itc if context.statistics.unavailable_itc is not None else "Requires GSTR-2B")
    write_kv(worksheet, row + 5, "Credit note exposure (₹; separately disclosed)", context.statistics.credit_note_exposure if context.statistics.credit_note_exposure is not None else "Requires GSTR-2B")

    autosize_and_finalize(
        worksheet,
    )

# ============================================================================
# SUMMARY
# ============================================================================


def _build_summary(
    worksheet: Worksheet,
    context: ReportContext,
) -> None:
    """
    Build reconciliation summary worksheet.
    """

    worksheet["A1"] = "Reconciliation Summary"

    apply_title_style(
        worksheet["A1"]
    )

    worksheet.merge_cells(
        "A1:B1"
    )

    headers = [
        "Metric",
        "Value",
    ]

    for column, header in enumerate(
        headers,
        start=1,
    ):

        cell = worksheet.cell(
            row=3,
            column=column,
            value=header,
        )

        apply_header_style(
            cell,
        )

    metrics = [
        (
            "Supplier Invoices",
            context.statistics.supplier_total,
        ),
        (
            "Purchase Invoices",
            context.statistics.purchase_total,
        ),
        (
            "Matched",
            context.statistics.matched_total,
        ),
        (
            "Perfect Matches",
            context.statistics.perfect_matches,
        ),
        (
            "Mismatches",
            context.statistics.mismatches,
        ),
        (
            "Supplier Only",
            context.statistics.supplier_only,
        ),
        (
            "Purchase Only",
            context.statistics.purchase_only,
        ),
        (
            "Supplier Duplicate Groups",
            context.supplier_duplicates.duplicate_count,
        ),
        (
            "Purchase Duplicate Groups",
            context.purchase_duplicates.duplicate_count,
        ),
        ("Supplier coverage % (unique valid)", context.statistics.supplier_match_rate),
        ("Purchase coverage % (unique valid)", context.statistics.purchase_match_rate),
        ("Estimated ITC at risk (₹; reconciliation estimate)", context.statistics.estimated_itc_at_risk if context.statistics.estimated_itc_at_risk is not None else "Requires GSTR-2B"),
        ("Unavailable ITC (₹; source marked unavailable)", context.statistics.unavailable_itc if context.statistics.unavailable_itc is not None else "Requires GSTR-2B"),
        ("Credit note exposure (₹; separately disclosed)", context.statistics.credit_note_exposure if context.statistics.credit_note_exposure is not None else "Requires GSTR-2B"),
        (
            "Pair accuracy % (matched pairs only)",
            context.statistics.match_percentage,
        ),
        (
            "Pair mismatch % (matched pairs only)",
            context.statistics.mismatch_percentage,
        ),
    ]

    for metric, value in metrics:

        append_row(
            worksheet,
            [
                metric,
                value,
            ],
        )

    autosize_and_finalize(
        worksheet,
    )


# ============================================================================
# PUBLIC API
# ============================================================================


def create_dashboard(
    workbook: Workbook,
    context: ReportContext,
) -> None:
    """
    Create Dashboard worksheet.
    """

    worksheet = _create_dashboard_sheet(
        workbook,
    )

    _build_dashboard(
        worksheet,
        context,
    )


def create_summary(
    workbook: Workbook,
    context: ReportContext,
) -> None:
    """
    Create Summary worksheet.
    """

    worksheet = _create_summary_sheet(
        workbook,
    )

    _build_summary(
        worksheet,
        context,
    )

__all__ = [
    "create_dashboard",
    "create_summary",
]
