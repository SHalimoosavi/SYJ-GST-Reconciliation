"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/calculator.py
Purpose     : Reconciliation statistics engine

Calculates reconciliation statistics for reporting.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass

from core.matcher import MatchResult
from models.reconciliation_result import ReconciliationResult


@dataclass(slots=True)
class ReconciliationStatistics:
    """
    Summary statistics for reconciliation.
    """

    supplier_total: int = 0

    purchase_total: int = 0

    matched_total: int = 0

    perfect_matches: int = 0

    mismatches: int = 0

    supplier_only: int = 0

    purchase_only: int = 0

    match_percentage: float = 0.0

    mismatch_percentage: float = 0.0

    # Coverage among unique valid purchase invoices, not pair accuracy.
    purchase_match_rate: float = 0.0

    supplier_match_rate: float = 0.0

    # Populated only for GSTR-2B source reconciliations.
    estimated_itc_at_risk: float | None = None

    # Tax amounts on source rows explicitly marked itcavl=N.
    unavailable_itc: float | None = None

    # Absolute tax amount on GSTR-2B credit notes, disclosed separately.
    credit_note_exposure: float | None = None


# ============================================================================
# PRIVATE HELPERS
# ============================================================================

def _calculate_percentages(
    statistics: ReconciliationStatistics,
) -> None:
    """
    Calculate reconciliation percentages.
    """

    if statistics.matched_total == 0:
        return

    statistics.match_percentage = round(
        (
            statistics.perfect_matches
            / statistics.matched_total
        ) * 100,
        2,
    )

    statistics.mismatch_percentage = round(
        (
            statistics.mismatches
            / statistics.matched_total
        ) * 100,
        2,
    )


# ============================================================================
# PUBLIC API
# ============================================================================

def calculate_statistics(
    matches: MatchResult,
    reconciliation_results: list[ReconciliationResult],
) -> ReconciliationStatistics:
    """
    Calculate reconciliation statistics.

    Parameters
    ----------
    matches
        MatchResult returned by match_invoices().

    reconciliation_results
        Results returned by reconcile().

    Returns
    -------
    ReconciliationStatistics
    """

    statistics = ReconciliationStatistics()

    # ---------------------------------------------------------
    # Totals
    # ---------------------------------------------------------

    statistics.matched_total = len(
        matches.matched
    )

    statistics.supplier_only = len(
        matches.supplier_only
    )

    statistics.purchase_only = len(
        matches.purchase_only
    )

    statistics.supplier_total = (
        statistics.matched_total
        + statistics.supplier_only
    )

    statistics.purchase_total = (
        statistics.matched_total
        + statistics.purchase_only
    )

    # ---------------------------------------------------------
    # Reconciliation Results
    # ---------------------------------------------------------

    statistics.perfect_matches = sum(
        1
        for result in reconciliation_results
        if result.is_match
    )

    statistics.mismatches = sum(
        1
        for result in reconciliation_results
        if not result.is_match
    )

    # ---------------------------------------------------------
    # Percentages
    # ---------------------------------------------------------

    _calculate_percentages(
        statistics
    )
    if statistics.purchase_total:
        statistics.purchase_match_rate = round(100 * statistics.matched_total / statistics.purchase_total, 2)
    if statistics.supplier_total:
        statistics.supplier_match_rate = round(100 * statistics.matched_total / statistics.supplier_total, 2)

    return statistics


__all__ = [
    "ReconciliationStatistics",
    "calculate_statistics",
]
