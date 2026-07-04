"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/cleaner.py
Purpose     : Invoice data cleaning engine

Normalizes Invoice objects before validation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

import re
from copy import deepcopy

from models.invoice import Invoice

# ============================================================================
# REGEX
# ============================================================================

MULTIPLE_SPACES = re.compile(r"\s+")

CONTROL_CHARACTERS = re.compile(
    r"[\x00-\x1F\x7F]"
)


# ============================================================================
# PRIVATE HELPERS
# ============================================================================

def _clean_text(value: str) -> str:
    """
    Clean text values.
    """

    if not value:
        return ""

    value = CONTROL_CHARACTERS.sub("", value)

    value = MULTIPLE_SPACES.sub(
        " ",
        value.strip(),
    )

    return value


def _normalize_invoice_number(
    invoice_number: str,
) -> str:
    """
    Normalize invoice number.
    """

    return _clean_text(
        invoice_number
    ).upper()


def _clean_invoice(
    invoice: Invoice,
) -> Invoice:
    """
    Return a cleaned copy of an invoice.
    """

    cleaned = deepcopy(invoice)

    cleaned.gstin = _clean_text(
        cleaned.gstin
    ).upper()

    cleaned.invoice_number = (
        _normalize_invoice_number(
            cleaned.invoice_number
        )
    )

    return cleaned

# ============================================================================
# PUBLIC API
# ============================================================================

def clean_invoice(
    invoice: Invoice,
) -> Invoice:
    """
    Clean a single invoice.

    Parameters
    ----------
    invoice
        Invoice to clean.

    Returns
    -------
    Invoice
        Cleaned invoice.
    """

    return _clean_invoice(invoice)


def clean_invoices(
    invoices: list[Invoice],
) -> list[Invoice]:
    """
    Clean multiple invoices.

    Parameters
    ----------
    invoices
        List of invoices.

    Returns
    -------
    list[Invoice]
        Cleaned invoices.
    """

    cleaned: list[Invoice] = []

    for invoice in invoices:

        normalized = _clean_invoice(invoice)

        if (
            not normalized.gstin
            and not normalized.invoice_number
        ):
            continue

        cleaned.append(normalized)

    return cleaned


__all__ = [
    "clean_invoice",
    "clean_invoices",
]
