"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_duplicates.py
Purpose     : Duplicate Detection Engine Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from models.invoice import Invoice

from core.duplicates import detect_duplicates
from models.duplicate_result import (
    DuplicateGroup,
    DuplicateResult,
)


# ============================================================================
# TEST HELPERS
# ============================================================================


def _invoice(
    invoice_number: str,
    gstin: str = "29ABCDE1234F1Z5",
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
# BASIC DUPLICATE TESTS
# ============================================================================


def test_no_duplicates() -> None:
    """
    All invoices are unique.
    """

    invoices = [
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert isinstance(
        result,
        DuplicateResult,
    )

    assert result.has_duplicates is False

    assert result.duplicate_count == 0

    assert result.duplicate_invoice_count == 0

    assert result.unique_count == 3


def test_single_duplicate_group() -> None:
    """
    Two identical invoices create one duplicate group.
    """

    invoices = [
        _invoice("INV001"),
        _invoice("INV001"),
        _invoice("INV002"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 1

    assert result.duplicate_invoice_count == 2

    assert result.unique_count == 1

    group = result.duplicate_groups[0]

    assert isinstance(
        group,
        DuplicateGroup,
    )

    assert group.key.endswith(
        "INV001"
    )

    assert group.count == 2

# ============================================================================
# MULTIPLE DUPLICATE GROUPS
# ============================================================================


def test_multiple_duplicate_groups() -> None:
    """
    Multiple duplicate groups should be detected correctly.
    """

    invoices = [
        _invoice("INV001"),
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV002"),
        _invoice("INV003"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 2

    assert result.duplicate_invoice_count == 4

    assert result.unique_count == 1

    first = result.duplicate_groups[0]

    second = result.duplicate_groups[1]

    assert first.count == 2

    assert second.count == 2

    assert first.key.endswith("INV001")

    assert second.key.endswith("INV002")


def test_same_invoice_number_different_gstin() -> None:
    """
    Same invoice number with different GSTINs
    must not be treated as duplicates.
    """

    invoices = [
        _invoice(
            "INV001",
            "29ABCDE1234F1Z5",
        ),
        _invoice(
            "INV001",
            "27ABCDE1234F1Z5",
        ),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates is False

    assert result.duplicate_count == 0

    assert result.duplicate_invoice_count == 0

    assert result.unique_count == 2


def test_three_duplicate_invoices() -> None:
    """
    Three identical invoices belong
    to one duplicate group.
    """

    invoices = [
        _invoice("INV001"),
        _invoice("INV001"),
        _invoice("INV001"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 1

    assert result.duplicate_invoice_count == 3

    assert result.unique_count == 0

    group = result.duplicate_groups[0]

    assert group.count == 3

    assert len(group.invoices) == 3

    assert group.first.invoice_number == "INV001"


def test_empty_invoice_list() -> None:
    """
    Empty invoice list should
    produce an empty result.
    """

    result = detect_duplicates(
        [],
    )

    assert result.has_duplicates is False

    assert result.duplicate_count == 0

    assert result.duplicate_invoice_count == 0

    assert result.unique_count == 0

    assert result.duplicate_groups == []

    assert result.unique_invoices == []

# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_mixed_duplicate_and_unique_invoices() -> None:
    """
    Duplicate detection should correctly separate
    duplicate and unique invoices.
    """

    invoices = [
        _invoice("INV001"),
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV003"),
        _invoice("INV004"),
        _invoice("INV004"),
        _invoice("INV005"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 2

    assert result.duplicate_invoice_count == 4

    assert result.unique_count == 3

    duplicate_keys = {
        group.key
        for group in result.duplicate_groups
    }

    assert any(
        key.endswith("INV001")
        for key in duplicate_keys
    )

    assert any(
        key.endswith("INV004")
        for key in duplicate_keys
    )


def test_duplicate_group_key() -> None:
    """
    Duplicate group should preserve invoice key.
    """

    invoices = [
        _invoice("INV100"),
        _invoice("INV100"),
    ]

    result = detect_duplicates(
        invoices,
    )

    group = result.duplicate_groups[0]

    assert group.key.endswith(
        "INV100"
    )

    assert group.first.invoice_number == "INV100"

    assert group.count == 2


def test_duplicate_group_contains_all_invoices() -> None:
    """
    Duplicate group should contain
    every duplicate invoice.
    """

    invoices = [
        _invoice("INV777"),
        _invoice("INV777"),
        _invoice("INV777"),
    ]

    result = detect_duplicates(
        invoices,
    )

    group = result.duplicate_groups[0]

    assert group.count == 3

    assert len(group.invoices) == 3

    for invoice in group.invoices:

        assert invoice.invoice_number == "INV777"

        assert invoice.gstin == "29ABCDE1234F1Z5"


def test_duplicate_detection_is_order_independent() -> None:
    """
    Detection should not depend
    on invoice ordering.
    """

    invoices = [
        _invoice("INV003"),
        _invoice("INV001"),
        _invoice("INV002"),
        _invoice("INV001"),
        _invoice("INV004"),
        _invoice("INV002"),
    ]

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 2

    assert result.duplicate_invoice_count == 4

    keys = sorted(
        group.key
        for group in result.duplicate_groups
    )

    assert keys[0].endswith("INV001")

    assert keys[1].endswith("INV002")

# ============================================================================
# ADDITIONAL REGRESSION TESTS
# ============================================================================


def test_single_invoice_is_not_duplicate() -> None:
    """
    A single invoice should never be treated as a duplicate.
    """

    result = detect_duplicates(
        [
            _invoice("INV001"),
        ],
    )

    assert result.has_duplicates is False

    assert result.duplicate_count == 0

    assert result.duplicate_invoice_count == 0

    assert result.unique_count == 1

    assert len(result.duplicate_groups) == 0

    assert len(result.unique_invoices) == 1


def test_large_duplicate_dataset() -> None:
    """
    Large duplicate groups should be handled correctly.
    """

    invoices = []

    for _ in range(100):

        invoices.append(
            _invoice("INV999")
        )

    result = detect_duplicates(
        invoices,
    )

    assert result.has_duplicates

    assert result.duplicate_count == 1

    assert result.duplicate_invoice_count == 100

    assert result.unique_count == 0

    group = result.duplicate_groups[0]

    assert group.count == 100

    assert len(group.invoices) == 100

    assert group.first.invoice_number == "INV999"


def test_duplicate_result_string() -> None:
    """
    DuplicateResult.__str__() should return a useful summary.
    """

    result = detect_duplicates(
        [
            _invoice("INV001"),
            _invoice("INV001"),
            _invoice("INV002"),
        ]
    )

    text = str(result)

    assert "groups=1" in text

    assert "duplicates=2" in text

    assert "unique=1" in text


def test_duplicate_group_string() -> None:
    """
    DuplicateGroup.__str__() should include key and count.
    """

    result = detect_duplicates(
        [
            _invoice("INV500"),
            _invoice("INV500"),
        ]
    )

    group = result.duplicate_groups[0]

    text = str(group)

    assert "INV500" in text

    assert "2 invoices" in text


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================


__all__ = [
    "test_no_duplicates",
    "test_single_duplicate_group",
    "test_multiple_duplicate_groups",
    "test_same_invoice_number_different_gstin",
    "test_three_duplicate_invoices",
    "test_empty_invoice_list",
    "test_mixed_duplicate_and_unique_invoices",
    "test_duplicate_group_key",
    "test_duplicate_group_contains_all_invoices",
    "test_duplicate_detection_is_order_independent",
    "test_single_invoice_is_not_duplicate",
    "test_large_duplicate_dataset",
    "test_duplicate_result_string",
    "test_duplicate_group_string",
]
