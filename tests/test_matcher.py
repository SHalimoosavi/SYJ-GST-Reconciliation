"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_matcher.py
Purpose     : Invoice Matcher Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from models.invoice import Invoice

from core.matcher import (
    MatchResult,
    match_invoices,
)


# ============================================================================
# TEST HELPERS
# ============================================================================


def _invoice(
    invoice_number: str,
    gstin: str = "29ABCDE1234F1ZW",
) -> Invoice:
    """
    Create a standard invoice.
    """

    return Invoice(
        gstin=gstin,
        invoice_number=invoice_number,
        invoice_date="2026-04-01",
        taxable_value=1000,
        cgst=90,
        sgst=90,
        igst=0,
        cess=0,
        total_amount=1180,
    )


# ============================================================================
# BASIC MATCHING
# ============================================================================


def test_perfect_match() -> None:
    """
    One supplier invoice matches one purchase invoice.
    """

    supplier = [
        _invoice("INV001"),
    ]

    purchase = [
        _invoice("INV001"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert isinstance(
        result,
        MatchResult,
    )

    assert len(result.matched) == 1

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 0

    supplier_invoice, purchase_invoice = (
        result.matched[0]
    )

    assert supplier_invoice.invoice_number == "INV001"

    assert purchase_invoice.invoice_number == "INV001"


def test_no_matches() -> None:
    """
    Completely different invoices.
    """

    supplier = [
        _invoice("INV001"),
    ]

    purchase = [
        _invoice("INV999"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 1

    assert len(result.purchase_only) == 1

# ============================================================================
# MULTIPLE MATCH SCENARIOS
# ============================================================================


def test_multiple_perfect_matches() -> None:
    """
    Multiple invoices should all match correctly.
    """

    supplier = [
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    purchase = [
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 3

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 0


def test_mixed_matches() -> None:
    """
    Mixture of matched and unmatched invoices.
    """

    supplier = [
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    purchase = [
        _invoice("INV001"),
        _invoice("INV004"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 1

    assert len(result.supplier_only) == 2

    assert len(result.purchase_only) == 1

    assert (
        result.matched[0][0].invoice_number
        == "INV001"
    )


def test_same_invoice_number_different_gstin() -> None:
    """
    Same invoice number but different GSTIN
    must not match.
    """

    supplier = [
        _invoice(
            "INV001",
            "29ABCDE1234F1ZW",
        ),
    ]

    purchase = [
        _invoice(
            "INV001",
            "27ABCDE1234F1Z0",
        ),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 1

    assert len(result.purchase_only) == 1


def test_empty_supplier_list() -> None:
    """
    Empty supplier invoices.
    """

    result = match_invoices(
        [],
        [
            _invoice("INV001"),
            _invoice("INV002"),
        ],
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 2


def test_empty_purchase_list() -> None:
    """
    Empty purchase invoices.
    """

    result = match_invoices(
        [
            _invoice("INV001"),
            _invoice("INV002"),
        ],
        [],
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 2

    assert len(result.purchase_only) == 0

# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_order_independent_matching() -> None:
    """
    Matching should not depend on invoice ordering.
    """

    supplier = [
        _invoice("INV003"),
        _invoice("INV001"),
        _invoice("INV002"),
    ]

    purchase = [
        _invoice("INV002"),
        _invoice("INV003"),
        _invoice("INV001"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 3

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 0

    matched_numbers = sorted(
        supplier.invoice_number
        for supplier, _ in result.matched
    )

    assert matched_numbers == [
        "INV001",
        "INV002",
        "INV003",
    ]


def test_large_matching_dataset() -> None:
    """
    Large datasets should match correctly.
    """

    supplier = [
        _invoice(f"INV{i:04d}")
        for i in range(100)
    ]

    purchase = [
        _invoice(f"INV{i:04d}")
        for i in range(100)
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 100

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 0


def test_matched_invoice_pairs() -> None:
    """
    Supplier and purchase invoices should
    preserve their business key.
    """

    supplier = [
        _invoice("INV100"),
    ]

    purchase = [
        _invoice("INV100"),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    supplier_invoice, purchase_invoice = (
        result.matched[0]
    )

    assert (
        supplier_invoice.gstin
        == purchase_invoice.gstin
    )

    assert (
        supplier_invoice.invoice_number
        == purchase_invoice.invoice_number
    )


def test_business_key_uniqueness() -> None:
    """
    GSTIN + Invoice Number together
    form the business key.
    """

    supplier = [
        _invoice(
            "INV001",
            "29ABCDE1234F1ZW",
        ),
        _invoice(
            "INV001",
            "27ABCDE1234F1Z0",
        ),
    ]

    purchase = [
        _invoice(
            "INV001",
            "29ABCDE1234F1ZW",
        ),
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 1

    assert len(result.supplier_only) == 1

    assert len(result.purchase_only) == 0


def test_empty_inputs() -> None:
    """
    Empty supplier and purchase lists
    should produce an empty result.
    """

    result = match_invoices(
        [],
        [],
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 0

# ============================================================================
# ADDITIONAL REGRESSION TESTS
# ============================================================================


def test_supplier_only_invoices() -> None:
    """
    Every supplier invoice should be reported as supplier_only
    when purchase invoices are empty.
    """

    supplier = [
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    result = match_invoices(
        supplier,
        [],
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 3

    assert len(result.purchase_only) == 0

    numbers = sorted(
        invoice.invoice_number
        for invoice in result.supplier_only
    )

    assert numbers == [
        "INV001",
        "INV002",
        "INV003",
    ]


def test_purchase_only_invoices() -> None:
    """
    Every purchase invoice should be reported as purchase_only
    when supplier invoices are empty.
    """

    purchase = [
        _invoice("INV101"),
        _invoice("INV102"),
        _invoice("INV103"),
    ]

    result = match_invoices(
        [],
        purchase,
    )

    assert len(result.matched) == 0

    assert len(result.supplier_only) == 0

    assert len(result.purchase_only) == 3

    numbers = sorted(
        invoice.invoice_number
        for invoice in result.purchase_only
    )

    assert numbers == [
        "INV101",
        "INV102",
        "INV103",
    ]


def test_match_result_structure() -> None:
    """
    MatchResult should expose the expected collections.
    """

    result = match_invoices(
        [],
        [],
    )

    assert isinstance(
        result,
        MatchResult,
    )

    assert isinstance(
        result.matched,
        list,
    )

    assert isinstance(
        result.supplier_only,
        list,
    )

    assert isinstance(
        result.purchase_only,
        list,
    )


def test_large_mixed_dataset() -> None:
    """
    Large mixed datasets should correctly classify
    matched, supplier_only and purchase_only invoices.
    """

    supplier = [
        _invoice(f"INV{i:03d}")
        for i in range(100)
    ]

    purchase = [
        _invoice(f"INV{i:03d}")
        for i in range(50, 150)
    ]

    result = match_invoices(
        supplier,
        purchase,
    )

    assert len(result.matched) == 50

    assert len(result.supplier_only) == 50

    assert len(result.purchase_only) == 50


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "test_perfect_match",
    "test_no_matches",
    "test_multiple_perfect_matches",
    "test_mixed_matches",
    "test_same_invoice_number_different_gstin",
    "test_empty_supplier_list",
    "test_empty_purchase_list",
    "test_order_independent_matching",
    "test_large_matching_dataset",
    "test_matched_invoice_pairs",
    "test_business_key_uniqueness",
    "test_empty_inputs",
    "test_supplier_only_invoices",
    "test_purchase_only_invoices",
    "test_match_result_structure",
    "test_large_mixed_dataset",
]
