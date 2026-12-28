"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/matcher.py
Purpose     : Invoice matching engine

Matches supplier invoices with purchase invoices using the business key.

Business Key:
    GSTIN + Invoice Number

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field

from models.invoice import Invoice
from core.exceptions import DuplicateInvoiceError


@dataclass(slots=True)
class MatchResult:
    """
    Result of invoice matching.
    """

    matched: list[tuple[Invoice, Invoice]] = field(
        default_factory=list
    )

    supplier_only: list[Invoice] = field(
        default_factory=list
    )

    purchase_only: list[Invoice] = field(
        default_factory=list
    )


def _invoice_key(
    invoice: Invoice,
) -> str:
    """
    Build unique invoice key.
    """

    return invoice.invoice_key()


def _build_lookup(
    invoices: list[Invoice],
) -> dict[str, Invoice]:
    """
    Build invoice lookup table.
    """

    lookup: dict[str, Invoice] = {}

    for invoice in invoices:

        key = _invoice_key(invoice)
        if key in lookup:
            raise DuplicateInvoiceError(f"Duplicate invoice key: {key}")
        lookup[key] = invoice

    return lookup

# ============================================================================
# PUBLIC API
# ============================================================================

def match_invoices(
    supplier_invoices: list[Invoice],
    purchase_invoices: list[Invoice],
) -> MatchResult:
    """
    Match supplier invoices with purchase invoices.

    Parameters
    ----------
    supplier_invoices
        Supplier invoice list.

    purchase_invoices
        Purchase invoice list.

    Returns
    -------
    MatchResult
    """

    result = MatchResult()

    supplier_lookup = _build_lookup(
        supplier_invoices
    )

    purchase_lookup = _build_lookup(
        purchase_invoices
    )

    # ---------------------------------------------------------
    # Matched & Supplier Only
    # ---------------------------------------------------------

    for key, supplier_invoice in supplier_lookup.items():

        purchase_invoice = purchase_lookup.get(key)

        if purchase_invoice is None:

            result.supplier_only.append(
                supplier_invoice
            )

            continue

        result.matched.append(
            (
                supplier_invoice,
                purchase_invoice,
            )
        )

    # ---------------------------------------------------------
    # Purchase Only
    # ---------------------------------------------------------

    for key, purchase_invoice in purchase_lookup.items():

        if key not in supplier_lookup:

            result.purchase_only.append(
                purchase_invoice
            )

    return result


__all__ = [
    "MatchResult",
    "match_invoices",
]
