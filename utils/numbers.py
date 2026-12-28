"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : utils/numbers.py
Purpose     : Financial utilities

Provides safe Decimal conversion and monetary calculations for the
entire application.

Money NEVER uses float internally.

Utilities never print to the terminal.
Utilities never request user input.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP,
)

from config.settings import settings
from core.exceptions import ValidationError

# Monetary precision used throughout the application.
MONEY_PRECISION = Decimal("0.01")


def safe_decimal(value: object) -> Decimal:
    """
    Safely convert a value into Decimal.

    Parameters
    ----------
    value
        Raw value from Excel or user input.

    Returns
    -------
    Decimal

    Raises
    ------
    ValidationError
        If the value cannot be converted.
    """

    if value is None:
        return Decimal("0.00")

    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValidationError("Non-finite monetary value")
        return value

    text = str(value).strip()

    if not text:
        return Decimal("0.00")

    # Remove common formatting
    text = text.replace(",", "")
    text = text.replace("₹", "")

    try:
        amount = Decimal(text)
        if not amount.is_finite():
            raise ValidationError("Non-finite monetary value")
        return amount
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(
            f"Invalid monetary value: {value}"
        ) from exc


def round_money(value: object) -> Decimal:
    """
    Round a monetary value to two decimal places.
    """

    return safe_decimal(value).quantize(
        MONEY_PRECISION,
        rounding=ROUND_HALF_UP,
    )


def normalize_amount(value: object) -> Decimal:
    """
    Convert and normalize a monetary amount.
    """

    return round_money(value)


def amounts_equal(
    left: object,
    right: object,
) -> bool:
    """
    Compare two monetary values using configured tolerance.
    """

    difference = abs(
        normalize_amount(left)
        -
        normalize_amount(right)
    )

    tolerance = Decimal(str(settings.amount_tolerance))

    return difference <= tolerance


def is_zero(value: object) -> bool:
    """
    Return True if the monetary value is effectively zero.
    """

    return amounts_equal(value, Decimal("0.00"))


def sum_amounts(*values: object) -> Decimal:
    """
    Sum monetary values safely.
    """

    total = Decimal("0.00")

    for value in values:
        total += normalize_amount(value)

    return round_money(total)
