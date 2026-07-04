"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : utils/dates.py
Purpose     : Date parsing and normalization utilities

This module converts various date formats into a standard Python
date object.

Utilities never print to the terminal.
Utilities never request user input.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

import re
from datetime import date, datetime

from dateutil.parser import ParserError, parse

from core.exceptions import ValidationError


# ISO Date Pattern
# Example: 2026-04-01
ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_invoice_date(value: object) -> date:
    """
    Convert supported values into a Python date.

    Supported input:

    - datetime.date
    - datetime.datetime
    - ISO format (YYYY-MM-DD)
    - Indian formats (DD/MM/YYYY, DD-MM-YYYY, etc.)

    Raises
    ------
    ValidationError
        If parsing fails.
    """

    if value is None:
        raise ValidationError("Invoice date is missing.")

    if isinstance(value, date) and not isinstance(value, datetime):
        return value

    if isinstance(value, datetime):
        return value.date()

    text = str(value).strip()

    if not text:
        raise ValidationError("Invoice date is empty.")

    # ------------------------------------------------------------------
    # ISO Format
    # ------------------------------------------------------------------

    if ISO_DATE_PATTERN.fullmatch(text):
        try:
            return date.fromisoformat(text)
        except ValueError as exc:
            raise ValidationError(
                f"Invalid ISO invoice date: {text}"
            ) from exc

    # ------------------------------------------------------------------
    # Indian/Common Formats
    # ------------------------------------------------------------------

    try:
        return parse(
            text,
            dayfirst=True,
            yearfirst=False,
            fuzzy=False,
        ).date()

    except (ParserError, ValueError) as exc:
        raise ValidationError(
            f"Invalid invoice date: {text}"
        ) from exc


def normalize_date(value: object) -> str:
    """
    Return ISO formatted date string.
    """

    return parse_invoice_date(value).isoformat()


def dates_equal(
    left: object,
    right: object,
) -> bool:
    """
    Compare two dates after normalization.
    """

    return (
        parse_invoice_date(left)
        ==
        parse_invoice_date(right)
    )
