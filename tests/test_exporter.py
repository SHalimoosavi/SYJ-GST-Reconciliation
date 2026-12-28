"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_exporter.py
Purpose     : Export Report Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path
from config.constants import VERSION

from openpyxl import Workbook

from core.calculator import ReconciliationStatistics
from core.exporter import (
    REPORT_FILENAME,
    _create_workbook,
    _resolve_report_path,
    _reports_directory,
    build_report_context,
)
from core.matcher import MatchResult
from models.duplicate_result import DuplicateResult


# ============================================================================
# HELPERS
# ============================================================================


def _statistics() -> ReconciliationStatistics:
    """
    Create an empty statistics object.
    """

    return ReconciliationStatistics()


def _matches() -> MatchResult:
    """
    Create an empty MatchResult.
    """

    return MatchResult()


def _duplicates() -> DuplicateResult:
    """
    Create an empty DuplicateResult.
    """

    return DuplicateResult()


# ============================================================================
# WORKBOOK TESTS
# ============================================================================


def test_create_workbook() -> None:
    """
    Workbook should be created without the default sheet.
    """

    workbook = _create_workbook()

    assert isinstance(
        workbook,
        Workbook,
    )

    assert workbook.sheetnames == []

    workbook.close()


def test_reports_directory_exists() -> None:
    """
    Reports directory should exist.
    """

    reports = _reports_directory()

    assert reports.exists()

    assert reports.is_dir()


def test_report_path() -> None:
    """
    Default report path should be returned when no output path is supplied.
    """

    report = _resolve_report_path(None)

    assert report.name == "Mismatch_Report.xlsx"

    assert report.parent.name == "reports"

    assert report.parent.name == "reports"

    assert report.name == REPORT_FILENAME

# ============================================================================
# REPORT CONTEXT
# ============================================================================


def test_build_report_context() -> None:
    """
    ReportContext should be populated correctly.
    """

    context = build_report_context(
    statistics=_statistics(),
    matches=_matches(),
    reconciliation_results=[],
    supplier_duplicates=_duplicates(),
    purchase_duplicates=_duplicates(),
    supplier_file="supplier.xlsx",
    purchase_file="purchase.xlsx",
    report_file="reports/Mismatch_Report.xlsx",
)

    assert context.application_name == (
        "SYJ GST Invoice Reconciliation Tool"
    )

    assert context.version == VERSION

    assert context.supplier_file == Path(
        "supplier.xlsx"
    )

    assert context.purchase_file == Path(
        "purchase.xlsx"
    )

    assert context.report_file.name == REPORT_FILENAME

    assert context.generated_at is not None


def test_supplier_filename_property() -> None:
    """
    supplier_filename should return only the filename.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file=Path(
            "/tmp/input/supplier.xlsx"
        ),
        purchase_file="purchase.xlsx",
        report_file="reports/Mismatch_Report.xlsx", 
   )

    assert (
        context.supplier_filename
        == "supplier.xlsx"
    )


def test_purchase_filename_property() -> None:
    """
    purchase_filename should return only the filename.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        report_file="reports/Mismatch_Report.xlsx",
        purchase_file=Path(
            "/tmp/input/purchase.xlsx"
        ),
    )

    assert (
        context.purchase_filename
        == "purchase.xlsx"
    )


def test_report_filename_property() -> None:
    """
    report_filename should return the generated report name.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        report_file="reports/Mismatch_Report.xlsx",
    )

    assert (
        context.report_filename
        == REPORT_FILENAME
    )


def test_context_paths_are_path_objects() -> None:
    """
    File paths should be stored as pathlib.Path objects.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        report_file="reports/Mismatch_Report.xlsx",
    )

    assert isinstance(
        context.supplier_file,
        Path,
    )

    assert isinstance(
        context.purchase_file,
        Path,
    )

    assert isinstance(
        context.report_file,
        Path,
    )

# ============================================================================
# EXPORT REPORT
# ============================================================================

from openpyxl import load_workbook

from core.exporter import export_report


def test_export_report_returns_path(tmp_path) -> None:
    """
    export_report() should return the generated report path.
    """

    report = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
    )

    assert isinstance(
        report,
        Path,
    )

    assert report.name == REPORT_FILENAME

    assert report.exists()


def test_export_report_creates_workbook(tmp_path) -> None:
    """
    Generated report should be a valid Excel workbook.
    """

    report = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
    )

    workbook = load_workbook(
        report,
        read_only=True,
    )

    assert len(
        workbook.sheetnames
    ) > 0

    workbook.close()


def test_export_report_contains_expected_sheets(tmp_path) -> None:
    """
    Core worksheets should exist.
    """

    report = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
    )

    workbook = load_workbook(
        report,
        read_only=True,
    )

    expected = [
        "Dashboard",
        "Summary",
        "Reconciliation",
        "Supplier Only",
        "Purchase Only",
        "Supplier Duplicates",
        "Purchase Duplicates",
        "Errors",
    ]

    for sheet in expected:

        assert sheet in workbook.sheetnames

    workbook.close()


def test_export_report_can_be_opened_multiple_times(tmp_path) -> None:
    """
    Workbook should close cleanly after export.
    """

    report = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
    )

    wb1 = load_workbook(
        report,
        read_only=True,
    )

    wb1.close()

    wb2 = load_workbook(
        report,
        read_only=True,
    )

    assert wb2.sheetnames

    wb2.close()

# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_export_report_overwrites_existing_file(tmp_path) -> None:
    """
    Explicit overwrite should replace the existing report
    without raising an exception.
    """

    report1 = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
    )

    report2 = export_report(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        output_file=tmp_path / "Mismatch_Report.xlsx",
        overwrite=True,
    )

    assert report1 == report2

    assert report2.exists()


def test_generated_timestamp_exists() -> None:
    """
    ReportContext should always contain a generation timestamp.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        report_file="reports/Mismatch_Report.xlsx",
    )

    assert context.generated_at is not None


def test_report_file_property_matches_filename() -> None:
    """
    Report filename property should match REPORT_FILENAME.
    """

    context = build_report_context(
        statistics=_statistics(),
        matches=_matches(),
        reconciliation_results=[],
        supplier_duplicates=_duplicates(),
        purchase_duplicates=_duplicates(),
        supplier_file="supplier.xlsx",
        purchase_file="purchase.xlsx",
        report_file="reports/Mismatch_Report.xlsx",
    )

    assert context.report_file.name == REPORT_FILENAME

    assert context.report_filename == REPORT_FILENAME


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================


__all__ = [
    "test_create_workbook",
    "test_reports_directory_exists",
    "test_report_path",
    "test_build_report_context",
    "test_supplier_filename_property",
    "test_purchase_filename_property",
    "test_report_filename_property",
    "test_context_paths_are_path_objects",
    "test_export_report_returns_path",
    "test_export_report_creates_workbook",
    "test_export_report_contains_expected_sheets",
    "test_export_report_can_be_opened_multiple_times",
    "test_export_report_overwrites_existing_file",
    "test_generated_timestamp_exists",
    "test_report_file_property_matches_filename",
]
