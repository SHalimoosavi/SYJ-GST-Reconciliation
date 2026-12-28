"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/pipeline.py
Purpose     : Reconciliation Pipeline

Runs the complete GST reconciliation workflow.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core.calculator import (
    ReconciliationStatistics,
    calculate_statistics,
)
from core.cleaner import clean_invoices
from core.duplicates import detect_duplicates
from core.exporter import export_report
from core.loader import load_workbook
from core.matcher import (
    MatchResult,
    match_invoices,
)
from core.reconciler import reconcile
from core.validator import validate_invoices
from models.load_result import RejectedRow
from models.duplicate_result import DuplicateResult
from models.reconciliation_result import ReconciliationResult


@dataclass(slots=True)
class PipelineResult:
    """
    Complete reconciliation pipeline result.
    """

    report_path: Path

    statistics: ReconciliationStatistics

    matches: MatchResult

    reconciliation_results: list[
        ReconciliationResult
    ]

    supplier_duplicates: DuplicateResult

    purchase_duplicates: DuplicateResult

    rejected_rows: list[RejectedRow]


def run_reconciliation(
    supplier_file: str | Path,
    purchase_file: str | Path,
    output_file: str | Path | None = None,
    *,
    overwrite: bool = False,
) -> PipelineResult:
    """
    Execute the complete reconciliation workflow.
    """

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------

    supplier_result = load_workbook(
        supplier_file,
    )

    purchase_result = load_workbook(
        purchase_file,
    )

    # ------------------------------------------------------------------
    # Clean
    # ------------------------------------------------------------------

    supplier_clean = clean_invoices(
        supplier_result.invoices,
    )

    purchase_clean = clean_invoices(
        purchase_result.invoices,
    )

    # ------------------------------------------------------------------
    # Validate
    # ------------------------------------------------------------------

    supplier_valid = validate_invoices(
        supplier_clean,
    )

    purchase_valid = validate_invoices(
        purchase_clean,
    )

    # ------------------------------------------------------------------
    # Detect Duplicates
    # ------------------------------------------------------------------

    supplier_duplicates = detect_duplicates(
        supplier_valid,
    )

    purchase_duplicates = detect_duplicates(
        purchase_valid,
    )

    # ------------------------------------------------------------------
    # Match Unique Invoices
    # ------------------------------------------------------------------

    matches = match_invoices(
        supplier_duplicates.unique_invoices,
        purchase_duplicates.unique_invoices,
    )

    # ------------------------------------------------------------------
    # Reconcile
    # ------------------------------------------------------------------

    reconciliation_results = reconcile(
        matches,
    )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    statistics = calculate_statistics(
        matches,
        reconciliation_results,
    )

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    report_path = export_report(
        statistics=statistics,
        matches=matches,
        reconciliation_results=reconciliation_results,
        supplier_duplicates=supplier_duplicates,
        purchase_duplicates=purchase_duplicates,
        supplier_file=supplier_file,
        purchase_file=purchase_file,
        output_file=output_file,
        overwrite=overwrite,
        rejected_rows=supplier_result.rejected_rows + purchase_result.rejected_rows,
    )

    return PipelineResult(
        report_path=report_path,
        statistics=statistics,
        matches=matches,
        reconciliation_results=reconciliation_results,
        supplier_duplicates=supplier_duplicates,
        purchase_duplicates=purchase_duplicates,
        rejected_rows=supplier_result.rejected_rows + purchase_result.rejected_rows,
    )

__all__ = [
    "PipelineResult",
    "run_reconciliation",
]
