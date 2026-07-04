"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_duplicates.py
Purpose     : Duplicate Invoice Report Generator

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
    PURPLE,
    apply_title_style,
)

from models.duplicate_result import (
    DuplicateGroup,
    DuplicateResult,
)
from models.report_context import ReportContext


HEADERS = [
    "Duplicate Key",
    "Invoice Number",
    "GSTIN",
    "Invoice Date",
    "Taxable Value",
    "Total Amount",
]


# ============================================================================
# SHEET HELPERS
# ============================================================================


def _create_supplier_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create supplier duplicate worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Supplier Duplicates",
    )

    set_tab_color(
        worksheet,
        PURPLE,
    )

    return worksheet


def _create_purchase_sheet(
    workbook: Workbook,
) -> Worksheet:
    """
    Create purchase duplicate worksheet.
    """

    worksheet = create_sheet(
        workbook,
        "Purchase Duplicates",
    )

    set_tab_color(
        worksheet,
        PURPLE,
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
# DUPLICATE RENDERING
# ============================================================================


def _append_group(
    worksheet: Worksheet,
    group: DuplicateGroup,
) -> None:
    """
    Append one duplicate group.
    """

    for invoice in group.invoices:

        append_row(
            worksheet,
            [
                group.key,
                invoice.invoice_number,
                invoice.gstin,
                invoice.invoice_date,
                invoice.taxable_value,
                invoice.total_amount,
            ],
        )


def _populate_duplicates(
    worksheet: Worksheet,
    duplicates: DuplicateResult,
) -> None:
    """
    Populate worksheet with duplicate groups.
    """

    if not duplicates.has_duplicates:

        append_row(
            worksheet,
            [
                "No duplicate invoices detected.",
                "",
                "",
                "",
                "",
                "",
            ],
        )

        autosize_and_finalize(
            worksheet,
        )

        return

    for group in duplicates.duplicate_groups:

        _append_group(
            worksheet,
            group,
        )

    autosize_and_finalize(
        worksheet,
    )


# ============================================================================
# SHEET BUILDERS
# ============================================================================


def _build_supplier_duplicates(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Build Supplier Duplicates worksheet.
    """

    worksheet = _create_supplier_sheet(
        workbook,
    )

    _create_title(
        worksheet,
        "Supplier Duplicate Invoices",
    )

    _populate_duplicates(
        worksheet,
        context.supplier_duplicates,
    )

    return worksheet


def _build_purchase_duplicates(
    workbook: Workbook,
    context: ReportContext,
) -> Worksheet:
    """
    Build Purchase Duplicates worksheet.
    """

    worksheet = _create_purchase_sheet(
        workbook,
    )

    _create_title(
        worksheet,
        "Purchase Duplicate Invoices",
    )

    _populate_duplicates(
        worksheet,
        context.purchase_duplicates,
    )

    return worksheet

# ============================================================================
# PUBLIC API
# ============================================================================


def create_duplicate_reports(
    workbook: Workbook,
    context: ReportContext,
) -> tuple[Worksheet, Worksheet]:
    """
    Create Supplier Duplicates and Purchase Duplicates worksheets.

    Parameters
    ----------
    workbook
        Destination workbook.

    context
        Shared report context.

    Returns
    -------
    tuple[Worksheet, Worksheet]
        (supplier_duplicates_sheet, purchase_duplicates_sheet)
    """

    supplier_sheet = _build_supplier_duplicates(
        workbook,
        context,
    )

    purchase_sheet = _build_purchase_duplicates(
        workbook,
        context,
    )

    return (
        supplier_sheet,
        purchase_sheet,
    )


__all__ = [
    "HEADERS",
    "create_duplicate_reports",
]
