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
from core.gstr2b_importer import load_gstr2b_json, load_gstr2b_excel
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

    source_metadata: object | None = None


def run_reconciliation(
    supplier_file: str | Path,
    purchase_file: str | Path,
    output_file: str | Path | None = None,
    *,
    overwrite: bool = False,
    supplier_format: str = "auto",
    recipient_gstin: str | None = None,
    period: str | None = None,
) -> PipelineResult:
    """
    Execute the complete reconciliation workflow.
    """

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------

    source_metadata = None
    supplier_path = Path(supplier_file)
    if supplier_path.suffix.lower() == ".json":
        supplier_result, source_metadata = load_gstr2b_json(
            supplier_path, expected_recipient_gstin=recipient_gstin, expected_period=period
        )
        is_gstr2b = True
    elif supplier_format == "gstr2b":
        supplier_result, source_metadata = load_gstr2b_excel(
            supplier_path, expected_recipient_gstin=recipient_gstin, expected_period=period
        )
        is_gstr2b = True
    else:
        supplier_result = load_workbook(supplier_file)
        is_gstr2b = False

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
    if is_gstr2b:
        # Reconciliation exposure is non-negative and excludes credit notes
        # (reported separately) and rows explicitly marked unavailable.
        from decimal import Decimal
        source_invoices = supplier_result.invoices
        credit_notes = [x for x in source_invoices if x.document_type == "CREDIT_NOTE"]
        unavailable = [x for x in source_invoices if x.itc_availability == "unavailable"]
        statistics.credit_note_exposure = float(sum(
            (abs(x.total_gst()) for x in credit_notes), Decimal("0")
        ))
        statistics.unavailable_itc = float(sum(
            (max(Decimal("0"), x.total_gst()) for x in unavailable), Decimal("0")
        ))
        risk = sum((
            max(Decimal("0"), x.total_gst())
            for x in matches.supplier_only
            if x.document_type != "CREDIT_NOTE" and x.itc_availability != "unavailable"
        ), Decimal("0"))
        for item in reconciliation_results:
            if (not item.is_match and item.supplier.document_type != "CREDIT_NOTE"
                    and item.supplier.itc_availability != "unavailable"):
                risk += sum((
                    abs(getattr(item.supplier, field) - getattr(item.purchase, field))
                    for field in ("igst", "cgst", "sgst", "cess")
                ), Decimal("0"))
        statistics.estimated_itc_at_risk = float(max(Decimal("0"), risk))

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
        source_metadata=source_metadata,
    )

__all__ = [
    "PipelineResult",
    "run_reconciliation",
]
