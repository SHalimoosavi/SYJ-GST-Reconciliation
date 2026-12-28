"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_pipeline.py
Purpose     : End-to-End Pipeline Tests

Validates the complete reconciliation workflow from workbook loading
through report generation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from core.pipeline import (
    PipelineResult,
    run_reconciliation,
)

# ============================================================================
# SAMPLE DATA
# ============================================================================

SUPPLIER_FILE = Path(
    "samples/supplier_sample.xlsx"
)

PURCHASE_FILE = Path(
    "samples/purchase_sample.xlsx"
)

DEFAULT_REPORT = Path(
    "reports/Mismatch_Report.xlsx"
)

CUSTOM_REPORT = Path(
    "reports/custom/April_Report.xlsx"
)

# ============================================================================
# BASIC PIPELINE TESTS
# ============================================================================


def test_pipeline_runs_successfully() -> None:
    """
    Complete pipeline should execute successfully.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert isinstance(
        result,
        PipelineResult,
    )

    assert result.report_path.exists()


def test_pipeline_returns_pipeline_result() -> None:
    """
    Pipeline must return PipelineResult.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert isinstance(
        result,
        PipelineResult,
    )


def test_default_report_created() -> None:
    """
    Default report should be created.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert result.report_path == DEFAULT_REPORT

    assert DEFAULT_REPORT.exists()


def test_custom_report_created() -> None:
    """
    Custom report location should be honoured.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
        output_file=CUSTOM_REPORT,
    )

    assert result.report_path == CUSTOM_REPORT

    assert CUSTOM_REPORT.exists()

# ============================================================================
# STATISTICS
# ============================================================================


def test_pipeline_statistics() -> None:
    """
    Statistics should match the sample workbooks.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    stats = result.statistics

    assert stats.supplier_total == 2

    assert stats.purchase_total == 2

    assert stats.matched_total == 1

    assert stats.perfect_matches == 1

    assert stats.mismatches == 0

    assert stats.supplier_only == 1

    assert stats.purchase_only == 1

    assert stats.match_percentage == 100.0

    assert stats.mismatch_percentage == 0.0


# ============================================================================
# MATCH RESULTS
# ============================================================================


def test_pipeline_match_counts() -> None:
    """
    Match counts should be correct.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    matches = result.matches

    assert len(matches.matched) == 1

    assert len(matches.supplier_only) == 1

    assert len(matches.purchase_only) == 1


def test_pipeline_reconciliation_results() -> None:
    """
    One reconciliation result should be produced.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert len(
        result.reconciliation_results
    ) == 1

    reconciliation = (
        result.reconciliation_results[0]
    )

    assert reconciliation.is_match

    assert reconciliation.status == "MATCH"

    assert reconciliation.mismatch_count == 0


# ============================================================================
# DUPLICATES
# ============================================================================


def test_pipeline_duplicate_results() -> None:
    """
    Sample workbooks contain no duplicate invoices.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    supplier = result.supplier_duplicates

    purchase = result.purchase_duplicates

    assert supplier.duplicate_count == 0

    assert purchase.duplicate_count == 0

    assert supplier.duplicate_invoice_count == 0

    assert purchase.duplicate_invoice_count == 0

    assert len(
        supplier.unique_invoices
    ) == 2

    assert len(
        purchase.unique_invoices
    ) == 2


# ============================================================================
# PIPELINE RESULT
# ============================================================================


def test_pipeline_result_contains_objects() -> None:
    """
    PipelineResult should expose every major object.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert result.statistics is not None

    assert result.matches is not None

    assert result.reconciliation_results is not None

    assert result.supplier_duplicates is not None

    assert result.purchase_duplicates is not None

    assert result.report_path.exists()

# ============================================================================
# REPORT FILE VALIDATION
# ============================================================================


def test_generated_workbook_can_be_opened() -> None:
    """
    Generated report workbook should be readable.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    workbook = load_workbook(
        result.report_path,
    )

    assert len(
        workbook.sheetnames
    ) > 0

    workbook.close()


def test_expected_report_sheets_exist() -> None:
    """
    Generated workbook should contain all expected worksheets.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    workbook = load_workbook(
        result.report_path,
    )

    expected = {
        "Dashboard",
        "Summary",
        "Reconciliation",
        "Supplier Only",
        "Purchase Only",
        "Supplier Duplicates",
        "Purchase Duplicates",
        "Errors",
    }

    assert expected.issubset(
        set(workbook.sheetnames)
    )

    workbook.close()


# ============================================================================
# OUTPUT PATHS
# ============================================================================


def test_default_output_path() -> None:
    """
    Default report location should be used when output_file is omitted.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert result.report_path == DEFAULT_REPORT

    assert result.report_path.exists()


def test_custom_output_path() -> None:
    """
    Custom report path should be honoured.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
        output_file=CUSTOM_REPORT,
    )

    assert result.report_path == CUSTOM_REPORT

    assert CUSTOM_REPORT.exists()


def test_nested_output_directory_created() -> None:
    """
    Missing parent directories should be created automatically.
    """

    output = Path(
        "reports/testing/2026/July/Pipeline_Report.xlsx"
    )

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
        output_file=output,
    )

    assert result.report_path == output

    assert output.exists()


# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_pipeline_can_run_multiple_times() -> None:
    """
    Running the pipeline repeatedly should not fail.
    """

    first = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    second = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert first.report_path.exists()

    assert second.report_path.exists()


def test_pipeline_overwrites_existing_report() -> None:
    """
    Existing report files should be overwritten successfully.
    """

    first = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
        output_file=CUSTOM_REPORT,
    )

    second = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
        output_file=CUSTOM_REPORT,
    )

    assert first.report_path == second.report_path

    assert second.report_path.exists()

# ============================================================================
# PIPELINE OBJECT INTEGRITY
# ============================================================================


def test_pipeline_result_objects_are_populated() -> None:
    """
    Every PipelineResult attribute should be populated.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    assert result.statistics is not None

    assert result.matches is not None

    assert result.reconciliation_results is not None

    assert result.supplier_duplicates is not None

    assert result.purchase_duplicates is not None

    assert result.report_path.exists()


def test_matched_invoice_numbers() -> None:
    """
    The matched invoice should be INV001.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    supplier, purchase = (
        result.matches.matched[0]
    )

    assert supplier.invoice_number == "INV001"

    assert purchase.invoice_number == "INV001"


def test_supplier_only_invoice() -> None:
    """
    Supplier-only invoice should be INV002.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    invoice = result.matches.supplier_only[0]

    assert invoice.invoice_number == "INV002"


def test_purchase_only_invoice() -> None:
    """
    Purchase-only invoice should be INV003.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    invoice = result.matches.purchase_only[0]

    assert invoice.invoice_number == "INV003"


def test_pipeline_result_string_representation() -> None:
    """
    PipelineResult dataclass should have a readable string representation.
    """

    result = run_reconciliation(
        SUPPLIER_FILE,
        PURCHASE_FILE,
    overwrite=True,
    )

    text = str(result)

    assert "PipelineResult" in text

    assert "report_path" in text


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "test_pipeline_runs_successfully",
    "test_pipeline_returns_pipeline_result",
    "test_default_report_created",
    "test_custom_report_created",
    "test_pipeline_statistics",
    "test_pipeline_match_counts",
    "test_pipeline_reconciliation_results",
    "test_pipeline_duplicate_results",
    "test_pipeline_result_contains_objects",
    "test_generated_workbook_can_be_opened",
    "test_expected_report_sheets_exist",
    "test_default_output_path",
    "test_custom_output_path",
    "test_nested_output_directory_created",
    "test_pipeline_can_run_multiple_times",
    "test_pipeline_overwrites_existing_report",
    "test_pipeline_result_objects_are_populated",
    "test_matched_invoice_numbers",
    "test_supplier_only_invoice",
    "test_purchase_only_invoice",
    "test_pipeline_result_string_representation",
]
