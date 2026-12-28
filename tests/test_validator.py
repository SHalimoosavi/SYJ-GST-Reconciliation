"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_validator.py
Purpose     : Invoice Validator Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from core.exceptions import ValidationError
from core.validator import (
    validate_invoice,
    validate_invoices,
)
from models.invoice import Invoice


# ============================================================================
# TEST HELPERS
# ============================================================================


def _invoice() -> Invoice:
    """
    Create a valid invoice.
    """

    return Invoice(
        gstin="29ABCDE1234F1ZW",
        invoice_number="INV001",
        invoice_date="2026-04-01",
        taxable_value=Decimal("1000.00"),
        cgst=Decimal("90.00"),
        sgst=Decimal("90.00"),
        igst=Decimal("0.00"),
        cess=Decimal("0.00"),
        total_amount=Decimal("1180.00"),
    )


# ============================================================================
# BASIC VALIDATION
# ============================================================================


def test_validate_valid_invoice() -> None:
    """
    A valid invoice should pass validation.
    """

    invoice = _invoice()

    result = validate_invoice(
        invoice,
    )

    assert result is invoice


def test_missing_invoice_number() -> None:
    """
    Missing invoice number should fail.
    """

    invoice = _invoice()

    invoice.invoice_number = ""

    with pytest.raises(
        ValidationError,
    ):
        validate_invoice(
            invoice,
        )


def test_missing_gstin() -> None:
    """
    Missing GSTIN should fail.
    """

    invoice = _invoice()

    invoice.gstin = ""

    with pytest.raises(
        ValidationError,
    ):
        validate_invoice(
            invoice,
        )

# ============================================================================
# NUMERIC VALIDATION
# ============================================================================


def test_negative_taxable_value() -> None:
    """
    Negative taxable value should fail validation.
    """

    invoice = _invoice()

    invoice.taxable_value = Decimal("-1.00")

    with pytest.raises(
        ValidationError,
    ):
        validate_invoice(
            invoice,
        )


def test_negative_total_amount() -> None:
    """
    Negative invoice total should fail validation.
    """

    invoice = _invoice()

    invoice.total_amount = Decimal("-100.00")

    with pytest.raises(
        ValidationError,
    ):
        validate_invoice(
            invoice,
        )


def test_zero_taxable_value() -> None:
    """
    Zero taxable value is valid.
    """

    invoice = _invoice()

    invoice.taxable_value = Decimal("0.00")

    result = validate_invoice(
        invoice,
    )

    assert result is invoice


def test_zero_total_amount() -> None:
    """
    Zero invoice total is valid.
    """

    invoice = _invoice()

    invoice.total_amount = Decimal("0.00")

    result = validate_invoice(
        invoice,
    )

    assert result is invoice


def test_zero_taxable_and_total() -> None:
    """
    Zero taxable value and zero total together
    should still be valid.
    """

    invoice = _invoice()

    invoice.taxable_value = Decimal("0.00")

    invoice.total_amount = Decimal("0.00")

    result = validate_invoice(
        invoice,
    )

    assert result is invoice

# ============================================================================
# BATCH VALIDATION
# ============================================================================


def test_validate_single_invoice_list() -> None:
    """
    Single valid invoice should be returned.
    """

    invoices = [
        _invoice(),
    ]

    result = validate_invoices(
        invoices,
    )

    assert len(result) == 1

    assert result[0].invoice_number == "INV001"


def test_validate_multiple_invoices() -> None:
    """
    Multiple valid invoices should all be returned.
    """

    invoice1 = _invoice()

    invoice2 = _invoice()

    invoice2.invoice_number = "INV002"

    invoice3 = _invoice()

    invoice3.invoice_number = "INV003"

    result = validate_invoices(
        [
            invoice1,
            invoice2,
            invoice3,
        ],
    )

    assert len(result) == 3

    assert result[0].invoice_number == "INV001"

    assert result[1].invoice_number == "INV002"

    assert result[2].invoice_number == "INV003"


def test_validate_mixed_valid_invalid() -> None:
    """
    Invalid invoices should be skipped while
    valid invoices are retained.
    """

    valid = _invoice()

    invalid = _invoice()

    invalid.invoice_number = ""

    result = validate_invoices(
        [
            valid,
            invalid,
        ],
    )

    assert len(result) == 1

    assert result[0].invoice_number == "INV001"


def test_validate_all_invalid() -> None:
    """
    If every invoice is invalid,
    an empty list should be returned.
    """

    invoice1 = _invoice()

    invoice1.invoice_number = ""

    invoice2 = _invoice()

    invoice2.gstin = ""

    invoice3 = _invoice()

    invoice3.taxable_value = Decimal("-1.00")

    result = validate_invoices(
        [
            invoice1,
            invoice2,
            invoice3,
        ],
    )

    assert result == []


def test_validate_empty_invoice_list() -> None:
    """
    Empty invoice list should return
    an empty validated list.
    """

    result = validate_invoices(
        [],
    )

    assert result == []

# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_validation_error_message_invoice_number() -> None:
    """
    ValidationError should contain a helpful message.
    """

    invoice = _invoice()

    invoice.invoice_number = ""

    with pytest.raises(
        ValidationError,
    ) as exc:

        validate_invoice(
            invoice,
        )

    assert "Invoice number" in str(exc.value)


def test_validation_error_message_gstin() -> None:
    """
    Missing GSTIN should produce the expected message.
    """

    invoice = _invoice()

    invoice.gstin = ""

    with pytest.raises(
        ValidationError,
    ) as exc:

        validate_invoice(
            invoice,
        )

    assert "GSTIN" in str(exc.value)


def test_validation_preserves_order() -> None:
    """
    Valid invoices should preserve their original order.
    """

    invoice1 = _invoice()

    invoice1.invoice_number = "INV001"

    invoice2 = _invoice()

    invoice2.invoice_number = "INV002"

    invoice3 = _invoice()

    invoice3.invoice_number = "INV003"

    result = validate_invoices(
        [
            invoice1,
            invoice2,
            invoice3,
        ],
    )

    numbers = [
        invoice.invoice_number
        for invoice in result
    ]

    assert numbers == [
        "INV001",
        "INV002",
        "INV003",
    ]


def test_validation_skips_invalid_preserves_valid_order() -> None:
    """
    Invalid invoices should be removed without changing
    the order of valid invoices.
    """

    invoice1 = _invoice()

    invoice1.invoice_number = "INV001"

    invoice2 = _invoice()

    invoice2.invoice_number = ""

    invoice3 = _invoice()

    invoice3.invoice_number = "INV003"

    result = validate_invoices(
        [
            invoice1,
            invoice2,
            invoice3,
        ],
    )

    numbers = [
        invoice.invoice_number
        for invoice in result
    ]

    assert numbers == [
        "INV001",
        "INV003",
    ]


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "test_validate_valid_invoice",
    "test_missing_invoice_number",
    "test_missing_gstin",
    "test_negative_taxable_value",
    "test_negative_total_amount",
    "test_zero_taxable_value",
    "test_zero_total_amount",
    "test_zero_taxable_and_total",
    "test_validate_single_invoice_list",
    "test_validate_multiple_invoices",
    "test_validate_mixed_valid_invalid",
    "test_validate_all_invalid",
    "test_validate_empty_invoice_list",
    "test_validation_error_message_invoice_number",
    "test_validation_error_message_gstin",
    "test_validation_preserves_order",
    "test_validation_skips_invalid_preserves_valid_order",
]
