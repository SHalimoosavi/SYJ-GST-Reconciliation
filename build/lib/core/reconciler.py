"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/reconciler.py
Purpose     : Invoice reconciliation engine

Compares matched invoices and produces reconciliation results.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from core.matcher import MatchResult
from models.reconciliation_result import ReconciliationResult
from utils.dates import dates_equal
from utils.numbers import amounts_equal


# ============================================================================
# PRIVATE HELPERS
# ============================================================================


def _compare_dates(result: ReconciliationResult) -> None:
    """
    Compare invoice dates.
    """

    if not dates_equal(
        result.supplier.invoice_date,
        result.purchase.invoice_date,
    ):
        result.add_mismatch("Invoice Date")


def _compare_taxable_value(
    result: ReconciliationResult,
) -> None:
    """
    Compare taxable value.
    """

    if not amounts_equal(
        result.supplier.taxable_value,
        result.purchase.taxable_value,
    ):
        result.add_mismatch("Taxable Value")


def _compare_cgst(
    result: ReconciliationResult,
) -> None:
    """
    Compare CGST.
    """

    if not amounts_equal(
        result.supplier.cgst,
        result.purchase.cgst,
    ):
        result.add_mismatch("CGST")


def _compare_sgst(
    result: ReconciliationResult,
) -> None:
    """
    Compare SGST.
    """

    if not amounts_equal(
        result.supplier.sgst,
        result.purchase.sgst,
    ):
        result.add_mismatch("SGST")

def _compare_igst(
    result: ReconciliationResult,
) -> None:
    """
    Compare IGST.
    """

    if not amounts_equal(
        result.supplier.igst,
        result.purchase.igst,
    ):
        result.add_mismatch("IGST")


def _compare_cess(
    result: ReconciliationResult,
) -> None:
    """
    Compare CESS.
    """

    if not amounts_equal(
        result.supplier.cess,
        result.purchase.cess,
    ):
        result.add_mismatch("CESS")


def _compare_total(
    result: ReconciliationResult,
) -> None:
    """
    Compare total amount.
    """

    if not amounts_equal(
        result.supplier.total_amount,
        result.purchase.total_amount,
    ):
        result.add_mismatch("Total Amount")


def _finalize_status(
    result: ReconciliationResult,
) -> None:
    """
    Set reconciliation status.
    """

    if result.is_match:
        result.status = "MATCH"

    elif result.mismatch_count == 1:
        result.status = "MISMATCH"

    else:
        result.status = "MULTIPLE_MISMATCHES"


# ============================================================================
# PUBLIC API
# ============================================================================

def reconcile(
    matches: MatchResult,
) -> list[ReconciliationResult]:
    """
    Reconcile matched invoices.

    Parameters
    ----------
    matches
        MatchResult returned by matcher.

    Returns
    -------
    list[ReconciliationResult]
    """

    results: list[ReconciliationResult] = []

    for supplier, purchase in matches.matched:

        result = ReconciliationResult(
            supplier=supplier,
            purchase=purchase,
            status="MATCH",
        )

        _compare_dates(result)
        _compare_taxable_value(result)
        _compare_cgst(result)
        _compare_sgst(result)
        _compare_igst(result)
        _compare_cess(result)
        _compare_total(result)

        _finalize_status(result)

        results.append(result)

    return results


__all__ = [
    "reconcile",
]
