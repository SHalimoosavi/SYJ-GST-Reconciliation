"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/exporter.py
Purpose     : Production Report Export Engine

Creates the final Excel workbook containing every reconciliation report.

Author      : SYJ Open Source
License     : MIT
Version     : 1.1.0
==============================================================================
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from config.constants import VERSION, APP_NAME

from openpyxl import Workbook

from core.report_dashboard import (
    create_dashboard,
    create_summary,
)
from core.report_duplicates import (
    create_duplicate_reports,
)
from core.report_errors import (
    create_errors_report,
)
from core.report_helpers import (
    finalize_workbook,\n    sanitize_workbook_strings,
)
from core.report_reconciliation import (
    create_reconciliation,
)
from core.report_unmatched import (
    create_unmatched_reports,
)

from models.report_context import ReportContext


# ============================================================================
# CONSTANTS
# ============================================================================

REPORT_FILENAME = "Mismatch_Report.xlsx"


# ============================================================================
# WORKBOOK HELPERS
# ============================================================================


def _create_workbook() -> Workbook:
    """
    Create a new workbook without the default worksheet.
    """

    workbook = Workbook()

    workbook.remove(
        workbook.active,
    )

    return workbook


def _reports_directory() -> Path:
    """
    Return the default reports directory.
    """

    reports = Path("reports")

    reports.mkdir(
        parents=True,
        exist_ok=True,
    )

    return reports


def _default_report_path() -> Path:
    """
    Default report location.

    reports/Mismatch_Report.xlsx
    """

    return (
        _reports_directory()
        / REPORT_FILENAME
    )


def _resolve_report_path(
    output_file: str | Path | None,
) -> Path:
    """
    Resolve the final report destination.

    Behaviour
    ---------
    None
        reports/Mismatch_Report.xlsx

    "report.xlsx"
        report.xlsx

    "reports/april/report.xlsx"
        reports/april/report.xlsx
    """

    if output_file is None:
        return _default_report_path()

    report_path = Path(output_file)

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    return report_path

# ============================================================================
# REPORT CONTEXT
# ============================================================================


def build_report_context(
    *,
    statistics,
    matches,
    reconciliation_results,
    supplier_duplicates,
    purchase_duplicates,
    supplier_file: str | Path,
    purchase_file: str | Path,
    report_file: str | Path,
) -> ReportContext:
    """
    Build the shared ReportContext used by every worksheet.

    Parameters
    ----------
    statistics
        Reconciliation statistics.

    matches
        MatchResult returned by matcher.

    reconciliation_results
        Results returned by reconciler.

    supplier_duplicates
        Supplier duplicate detection result.

    purchase_duplicates
        Purchase duplicate detection result.

    supplier_file
        Supplier workbook path.

    purchase_file
        Purchase workbook path.

    report_file
        Final report output path.

    Returns
    -------
    ReportContext
    """

    report_path = Path(report_file)

    return ReportContext(
        statistics=statistics,
        matches=matches,
        reconciliation_results=reconciliation_results,
        supplier_duplicates=supplier_duplicates,
        purchase_duplicates=purchase_duplicates,
        supplier_file=Path(supplier_file),
        purchase_file=Path(purchase_file),
        report_file=report_path,
        generated_at=datetime.now(),
        application_name=APP_NAME,
        version=VERSION,
    )


# ============================================================================
# WORKBOOK GENERATION
# ============================================================================


def _generate_reports(
    workbook: Workbook,
    context: ReportContext,
) -> None:
    """
    Generate every worksheet required for the final report.
    """

    create_dashboard(
        workbook,
        context,
    )

    create_summary(
        workbook,
        context,
    )

    create_reconciliation(
        workbook,
        context,
    )

    create_unmatched_reports(
        workbook,
        context,
    )

    create_duplicate_reports(
        workbook,
        context,
    )

    create_errors_report(
        workbook,
        context,
    )

    finalize_workbook(
        workbook,
    )

# ============================================================================
# PUBLIC API
# ============================================================================


def export_report(
    *,
    statistics,
    matches,
    reconciliation_results,
    supplier_duplicates,
    purchase_duplicates,
    supplier_file: str | Path,
    purchase_file: str | Path,
    output_file: str | Path | None = None,
    rejected_rows=(),
    overwrite: bool = False,
) -> Path:
    """
    Generate the complete reconciliation workbook.

    Parameters
    ----------
    statistics
        Reconciliation statistics.

    matches
        MatchResult returned by matcher.

    reconciliation_results
        Results returned by reconciler.

    supplier_duplicates
        Duplicate detection result for supplier workbook.

    purchase_duplicates
        Duplicate detection result for purchase workbook.

    supplier_file
        Supplier workbook path.

    purchase_file
        Purchase workbook path.

    output_file
        Optional destination workbook.

        If omitted, the report is written to:

            reports/Mismatch_Report.xlsx

    Returns
    -------
    Path
        Generated report path.
    """

    report_path = _resolve_report_path(
        output_file,
    )

    workbook = _create_workbook()

    context = build_report_context(
        statistics=statistics,
        matches=matches,
        reconciliation_results=reconciliation_results,
        supplier_duplicates=supplier_duplicates,
        purchase_duplicates=purchase_duplicates,
        supplier_file=supplier_file,
        purchase_file=purchase_file,
        report_file=report_path,
    )

    _generate_reports(
        workbook,
        context,
    )

    ledger = workbook.create_sheet('Rejected Rows')
    ledger.append(['File', 'Worksheet', 'Row', 'Reason'])
    for item in rejected_rows:
        ledger.append([item.file, item.worksheet, item.row, item.reason])
        for cell in ledger[ledger.max_row]:
            if isinstance(cell.value, str):
                cell.data_type = 's'
    sanitize_workbook_strings(workbook)\n    try:\n        # Exclusive creation prevents an existing report from being replaced
        # unless the caller explicitly opts in.
        with report_path.open("wb" if overwrite else "xb") as output:
            workbook.save(output)
    finally:
        workbook.close()

    return report_path

# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "REPORT_FILENAME",
    "build_report_context",
    "export_report",
]
