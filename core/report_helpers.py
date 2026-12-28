"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/report_helpers.py
Purpose     : Workbook Helper Utilities

Shared workbook helper functions.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openpyxl.utils import get_column_letter

from openpyxl.worksheet.worksheet import Worksheet

from core.report_styles import (
    AUTOFILTER_ENABLED,
    DEFAULT_COLUMN_PADDING,
    FREEZE_PANES,
)

# ============================================================================
# COLUMN HELPERS
# ============================================================================


from openpyxl.utils import get_column_letter


def autosize_columns(
    worksheet: Worksheet,
) -> None:
    """
    Automatically size worksheet columns.

    Ignores merged cells.
    """

    for column_index in range(
        1,
        worksheet.max_column + 1,
    ):

        max_length = 0

        column_letter = get_column_letter(
            column_index,
        )

        for row in range(
            1,
            worksheet.max_row + 1,
        ):

            cell = worksheet.cell(
                row=row,
                column=column_index,
            )

            if cell.value is None:
                continue

            length = len(
                str(cell.value)
            )

            if length > max_length:
                max_length = length

        worksheet.column_dimensions[
            column_letter
        ].width = max(
            max_length
            + DEFAULT_COLUMN_PADDING,
            12,
        )

# ============================================================================
# WORKSHEET HELPERS
# ============================================================================


def freeze_header(
    worksheet: Worksheet,
) -> None:
    """
    Freeze header row.
    """

    worksheet.freeze_panes = FREEZE_PANES


def enable_filter(
    worksheet: Worksheet,
) -> None:
    """
    Enable worksheet autofilter.
    """

    if (
        not AUTOFILTER_ENABLED
        or worksheet.max_row < 1
    ):
        return

    worksheet.auto_filter.ref = (
        worksheet.dimensions
    )


# ============================================================================
# DATE HELPERS
# ============================================================================


def report_timestamp() -> str:
    """
    Return report generation timestamp.
    """

    return datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

# ============================================================================
# SHEET HELPERS
# ============================================================================


def safe_sheet_name(
    name: str,
) -> str:
    """
    Return an Excel-safe worksheet name.
    """

    invalid = (
        "\\",
        "/",
        "*",
        "?",
        ":",
        "[",
        "]",
    )

    sheet = name.strip()

    for character in invalid:
        sheet = sheet.replace(
            character,
            "_",
        )

    if not sheet:
        sheet = "Sheet"

    return sheet[:31]


def create_sheet(
    workbook,
    title: str,
):
    """
    Create a worksheet using a safe title.
    """

    return workbook.create_sheet(
        title=safe_sheet_name(
            title,
        ),
    )


def set_tab_color(
    worksheet: Worksheet,
    color: str,
) -> None:
    """
    Set worksheet tab color.
    """

    worksheet.sheet_properties.tabColor = color


# ============================================================================
# CELL HELPERS
# ============================================================================


def write_kv(
    worksheet: Worksheet,
    row: int,
    key: str,
    value,
) -> None:
    """
    Write a key/value pair.
    """

    worksheet.cell(
        row=row,
        column=1,
        value=key,
    )

    worksheet.cell(
        row=row,
        column=2,
        value=value,
    )

# ============================================================================
# TABLE HELPERS
# ============================================================================

from core.report_styles import (
    apply_body_style,
    apply_header_style,
)


def write_table_headers(
    worksheet: Worksheet,
    headers: list[str],
    row: int = 1,
) -> None:
    """
    Write a styled table header row.
    """

    for column, header in enumerate(
        headers,
        start=1,
    ):
        cell = worksheet.cell(
            row=row,
            column=column,
            value=header,
        )

        apply_header_style(
            cell,
        )


def append_row(
    worksheet: Worksheet,
    values: list[object],
) -> int:
    """
    Append a styled row.

    Returns
    -------
    int
        Row number written.
    """

    worksheet.append(values)

    row = worksheet.max_row

    for cell in worksheet[row]:

        apply_body_style(
            cell,
        )

    return row


# ============================================================================
# LAYOUT HELPERS
# ============================================================================


def apply_common_layout(
    worksheet: Worksheet,
) -> None:
    """
    Apply standard worksheet layout.
    """

    freeze_header(
        worksheet,
    )

    enable_filter(
        worksheet,
    )


def autosize_and_finalize(
    worksheet: Worksheet,
) -> None:
    """
    Finalize worksheet formatting.
    """

    autosize_columns(
        worksheet,
    )

    apply_common_layout(
        worksheet,
    )

# ============================================================================
# WORKBOOK HELPERS
# ============================================================================


def finalize_workbook(
    workbook,
) -> None:
    """
    Finalize every worksheet in the workbook.
    """

    for worksheet in workbook.worksheets:

        autosize_and_finalize(
            worksheet,
        )


# ============================================================================
# METADATA HELPERS
# ============================================================================


def create_metadata(
    context,
) -> list[tuple[str, object]]:
    """
    Build metadata rows for the Metadata worksheet.
    """

    return [
        (
            "Application",
            context.application_name,
        ),
        (
            "Version",
            context.version,
        ),
        (
            "Generated At",
            context.generated_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        ),
        (
            "Supplier Workbook",
            context.supplier_filename,
        ),
        (
            "Purchase Workbook",
            context.purchase_filename,
        ),
        (
            "Report File",
            context.report_filename,
        ),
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
            "Supplier Duplicate Groups",
            context.supplier_duplicates.duplicate_count,
        ),
        (
            "Purchase Duplicate Groups",
            context.purchase_duplicates.duplicate_count,
        ),
    ]


__all__ = [
    "autosize_columns",
    "freeze_header",
    "enable_filter",
    "report_timestamp",
    "safe_sheet_name",
    "create_sheet",
    "set_tab_color",
    "write_kv",
    "write_table_headers",
    "append_row",
    "apply_common_layout",
    "autosize_and_finalize",
    "finalize_workbook",
    "create_metadata",\n    "sanitize_workbook_strings",
]


def sanitize_workbook_strings(workbook) -> None:
    """Force every string cell to OOXML text, never a formula.

    openpyxl interprets strings beginning with '=' as formulas on assignment.
    Setting the cell data type to 's' preserves the exact user value while
    ensuring it is serialized as text. Run once over the completed workbook
    so every worksheet and every writer is covered.
    """
    for worksheet in workbook.worksheets:
        for row in worksheet.iter_rows():
            for cell in row:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
