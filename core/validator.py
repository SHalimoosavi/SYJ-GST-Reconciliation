"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/validator.py
Purpose     : Invoice validation engine

Validates cleaned Invoice objects before reconciliation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from decimal import Decimal

from core.logger import logger
from core.exceptions import ValidationError
from models.invoice import Invoice


def _validate_invoice_number(
    invoice: Invoice,
) -> None:
    """
    Validate invoice number.
    """

    if not invoice.invoice_number:
        raise ValidationError(
            "Invoice number is missing."
        )


def _validate_gstin(
    invoice: Invoice,
) -> None:
    """
    Validate GSTIN.
    """

    if not invoice.gstin:
        raise ValidationError(
            "GSTIN is missing."
        )


def _validate_taxable_value(
    invoice: Invoice,
) -> None:
    """
    Validate taxable value.
    """

    if invoice.document_type != "CREDIT_NOTE" and invoice.taxable_value < Decimal("0.00"):
        raise ValidationError(
            "Negative taxable value."
        )


def _validate_total(
    invoice: Invoice,
) -> None:
    """
    Validate invoice total.
    """

    if invoice.document_type != "CREDIT_NOTE" and invoice.total_amount < Decimal("0.00"):
        raise ValidationError(
            "Negative invoice total."
        )

# ============================================================================
# PUBLIC API
# ============================================================================

def validate_invoice(
    invoice: Invoice,
) -> Invoice:
    """
    Validate a single invoice.

    Parameters
    ----------
    invoice
        Invoice to validate.

    Returns
    -------
    Invoice
        Validated invoice.

    Raises
    ------
    ValidationError
        If validation fails.
    """

    _validate_invoice_number(invoice)
    _validate_gstin(invoice)
    _validate_taxable_value(invoice)
    _validate_total(invoice)

    return invoice


def validate_invoices(
    invoices: list[Invoice],
) -> list[Invoice]:
    """
    Validate multiple invoices.

    Invalid invoices are skipped after logging.

    Parameters
    ----------
    invoices
        List of invoices.

    Returns
    -------
    list[Invoice]
        Valid invoices.
    """

    validated: list[Invoice] = []

    for invoice in invoices:

        try:

            validated.append(
                validate_invoice(invoice)
            )

        except ValidationError as exc:

            logger.warning(
                "Invoice '%s' skipped: %s",
                invoice.invoice_number,
                exc,
            )

    return validated


__all__ = [
    "validate_invoice",
    "validate_invoices",
]
