"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_reconciler.py
Purpose     : Invoice Reconciliation Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from decimal import Decimal

from models.invoice import Invoice
from core.matcher import MatchResult
from core.reconciler import reconcile


# ============================================================================
# TEST HELPERS
# ============================================================================


def _invoice(
    invoice_number: str = "INV001",
) -> Invoice:
    """
    Create a standard invoice.
    """

    return Invoice(
        gstin="29ABCDE1234F1ZW",
        invoice_number=invoice_number,
        invoice_date="2026-04-01",
        taxable_value=Decimal("1000.00"),
        cgst=Decimal("90.00"),
        sgst=Decimal("90.00"),
        igst=Decimal("0.00"),
        cess=Decimal("0.00"),
        total_amount=Decimal("1180.00"),
    )


def _match(
    supplier: Invoice,
    purchase: Invoice,
) -> MatchResult:
    """
    Build a MatchResult containing one matched pair.
    """

    result = MatchResult()

    result.matched.append(
        (
            supplier,
            purchase,
        )
    )

    return result


# ============================================================================
# PERFECT MATCHES
# ============================================================================


def test_perfect_match() -> None:
    """
    Identical invoices should produce MATCH.
    """

    supplier = _invoice()

    purchase = _invoice()

    results = reconcile(
        _match(
            supplier,
            purchase,
        )
    )

    assert len(results) == 1

    result = results[0]

    assert result.status == "MATCH"

    assert result.is_match

    assert result.mismatch_count == 0

    assert result.mismatches == []


def test_empty_match_result() -> None:
    """
    Empty MatchResult should return an empty list.
    """

    matches = MatchResult()

    results = reconcile(
        matches,
    )

    assert results == []

# ============================================================================
# SINGLE FIELD MISMATCHES
# ============================================================================


def test_invoice_date_mismatch() -> None:
    """
    Different invoice dates should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.invoice_date = "2026-04-02"

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.is_match is False

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "Invoice Date",
    ]


def test_taxable_value_mismatch() -> None:
    """
    Different taxable values should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.taxable_value = Decimal("1100.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "Taxable Value",
    ]


def test_cgst_mismatch() -> None:
    """
    Different CGST values should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.cgst = Decimal("95.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "CGST",
    ]


def test_sgst_mismatch() -> None:
    """
    Different SGST values should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.sgst = Decimal("95.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "SGST",
    ]

# ============================================================================
# REMAINING FIELD MISMATCHES
# ============================================================================


def test_igst_mismatch() -> None:
    """
    Different IGST values should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.igst = Decimal("18.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.is_match is False

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "IGST",
    ]


def test_cess_mismatch() -> None:
    """
    Different CESS values should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.cess = Decimal("10.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.is_match is False

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "CESS",
    ]


def test_total_amount_mismatch() -> None:
    """
    Different total amounts should produce one mismatch.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.total_amount = Decimal("1190.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MISMATCH"

    assert result.is_match is False

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "Total Amount",
    ]


# ============================================================================
# MULTIPLE MISMATCHES
# ============================================================================


def test_multiple_mismatches() -> None:
    """
    Multiple differences should produce
    MULTIPLE_MISMATCHES status.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.taxable_value = Decimal("1100.00")

    purchase.cgst = Decimal("95.00")

    purchase.sgst = Decimal("95.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MULTIPLE_MISMATCHES"

    assert result.is_match is False

    assert result.mismatch_count == 3

    assert "Taxable Value" in result.mismatches

    assert "CGST" in result.mismatches

    assert "SGST" in result.mismatches


def test_all_fields_mismatch() -> None:
    """
    Every comparable field differs.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.invoice_date = "2026-04-02"

    purchase.taxable_value = Decimal("1200.00")

    purchase.cgst = Decimal("100.00")

    purchase.sgst = Decimal("100.00")

    purchase.igst = Decimal("50.00")

    purchase.cess = Decimal("20.00")

    purchase.total_amount = Decimal("1470.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    assert result.status == "MULTIPLE_MISMATCHES"

    assert result.is_match is False

    assert result.mismatch_count == 7

    assert result.mismatches == [
        "Invoice Date",
        "Taxable Value",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

# ============================================================================
# BATCH RECONCILIATION
# ============================================================================


def test_multiple_matched_pairs() -> None:
    """
    Multiple matched invoice pairs should all reconcile.
    """

    matches = MatchResult()

    matches.matched.append(
        (
            _invoice("INV001"),
            _invoice("INV001"),
        )
    )

    matches.matched.append(
        (
            _invoice("INV002"),
            _invoice("INV002"),
        )
    )

    matches.matched.append(
        (
            _invoice("INV003"),
            _invoice("INV003"),
        )
    )

    results = reconcile(
        matches,
    )

    assert len(results) == 3

    assert all(
        result.status == "MATCH"
        for result in results
    )


def test_reconciliation_preserves_order() -> None:
    """
    Results should preserve match order.
    """

    matches = MatchResult()

    matches.matched.append(
        (
            _invoice("INV100"),
            _invoice("INV100"),
        )
    )

    matches.matched.append(
        (
            _invoice("INV200"),
            _invoice("INV200"),
        )
    )

    matches.matched.append(
        (
            _invoice("INV300"),
            _invoice("INV300"),
        )
    )

    results = reconcile(
        matches,
    )

    numbers = [
        result.supplier.invoice_number
        for result in results
    ]

    assert numbers == [
        "INV100",
        "INV200",
        "INV300",
    ]


# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_duplicate_mismatch_prevention() -> None:
    """
    add_mismatch() should ignore duplicate entries.
    """

    supplier = _invoice()

    purchase = _invoice()

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    result.add_mismatch("CGST")

    result.add_mismatch("CGST")

    result.add_mismatch("CGST")

    assert result.mismatch_count == 1

    assert result.mismatches == [
        "CGST",
    ]


def test_reconciliation_result_string() -> None:
    """
    __str__() should include invoice number and status.
    """

    supplier = _invoice()

    purchase = _invoice()

    purchase.total_amount = Decimal("1190.00")

    result = reconcile(
        _match(
            supplier,
            purchase,
        )
    )[0]

    text = str(result)

    assert "INV001" in text

    assert "MISMATCH" in text

    assert "Total Amount" in text


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================


__all__ = [
    "test_perfect_match",
    "test_empty_match_result",
    "test_invoice_date_mismatch",
    "test_taxable_value_mismatch",
    "test_cgst_mismatch",
    "test_sgst_mismatch",
    "test_igst_mismatch",
    "test_cess_mismatch",
    "test_total_amount_mismatch",
    "test_multiple_mismatches",
    "test_all_fields_mismatch",
    "test_multiple_matched_pairs",
    "test_reconciliation_preserves_order",
    "test_duplicate_mismatch_prevention",
    "test_reconciliation_result_string",
]
