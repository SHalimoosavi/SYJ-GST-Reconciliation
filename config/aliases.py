"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : config/aliases.py
Purpose     : Header alias normalization

Maps hundreds of possible Excel column names into a single canonical
internal field name.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

import re

# ============================================================================
# HEADER ALIASES
# ============================================================================

HEADER_ALIASES: dict[str, str] = {

    # -----------------------------------------------------------------------
    # GSTIN
    # -----------------------------------------------------------------------

    "gstin": "gstin",
    "gst no": "gstin",
    "gst number": "gstin",
    "vendor gstin": "gstin",
    "vendor gst no": "gstin",
    "supplier gstin": "gstin",
    "supplier gst no": "gstin",
    "party gstin": "gstin",
    "party gst no": "gstin",
    "buyer gstin": "gstin",
    "buyer gst no": "gstin",
    "customer gstin": "gstin",
    "customer gst no": "gstin",

    # -----------------------------------------------------------------------
    # Invoice Number
    # -----------------------------------------------------------------------

    "invoice": "invoice_number",
    "invoice no": "invoice_number",
    "invoice number": "invoice_number",
    "invoice #": "invoice_number",
    "bill no": "invoice_number",
    "bill number": "invoice_number",
    "bill": "invoice_number",
    "voucher no": "invoice_number",
    "voucher number": "invoice_number",
    "voucher": "invoice_number",
    "document no": "invoice_number",
    "document number": "invoice_number",
    "doc no": "invoice_number",
    "doc number": "invoice_number",
    "reference no": "invoice_number",
    "reference number": "invoice_number",

    # -----------------------------------------------------------------------
    # Invoice Date
    # -----------------------------------------------------------------------

    "invoice date": "invoice_date",
    "bill date": "invoice_date",
    "voucher date": "invoice_date",
    "document date": "invoice_date",
    "doc date": "invoice_date",
    "date": "invoice_date",
    "transaction date": "invoice_date",

    # -----------------------------------------------------------------------
    # Taxable Value
    # -----------------------------------------------------------------------

    "taxable value": "taxable_value",
    "taxable amount": "taxable_value",
    "tax value": "taxable_value",
    "assessable value": "taxable_value",
    "assessable amount": "taxable_value",
    "basic amount": "taxable_value",
    "basic value": "taxable_value",
    "net taxable": "taxable_value",

    # -----------------------------------------------------------------------
    # CGST
    # -----------------------------------------------------------------------

    "cgst": "cgst",
    "cgst amount": "cgst",
    "central gst": "cgst",
    "central gst amount": "cgst",

    # -----------------------------------------------------------------------
    # SGST
    # -----------------------------------------------------------------------

    "sgst": "sgst",
    "sgst amount": "sgst",
    "state gst": "sgst",
    "state gst amount": "sgst",

    # -----------------------------------------------------------------------
    # IGST
    # -----------------------------------------------------------------------

    "igst": "igst",
    "igst amount": "igst",
    "integrated gst": "igst",
    "integrated gst amount": "igst",

    # -----------------------------------------------------------------------
    # CESS
    # -----------------------------------------------------------------------

    "cess": "cess",
    "cess amount": "cess",
    "gst cess": "cess",

    # -----------------------------------------------------------------------
    # Total Amount
    # -----------------------------------------------------------------------

    "total": "total_amount",
    "total amount": "total_amount",
    "invoice total": "total_amount",
    "grand total": "total_amount",
    "gross amount": "total_amount",
    "net amount": "total_amount",
    "final amount": "total_amount",
}

# ============================================================================
# HEADER NORMALIZATION
# ============================================================================

_NON_ALPHANUMERIC = re.compile(r"[^a-z0-9]+")


def normalize_header(header: object) -> str:
    """
    Normalize an Excel column header.

    Parameters
    ----------
    header
        Raw Excel header.

    Returns
    -------
    str
        Canonical internal header name.
    """

    if header is None:
        return ""

    text = str(header).strip().lower()

    if not text:
        return ""

    text = _NON_ALPHANUMERIC.sub(" ", text)
    text = " ".join(text.split())

    return HEADER_ALIASES.get(text, text.replace(" ", "_"))


def is_supported_header(header: object) -> bool:
    """
    Return True if the header is recognised.
    """

    if header is None:
        return False

    text = str(header).strip().lower()

    if not text:
        return False

    text = _NON_ALPHANUMERIC.sub(" ", text)
    text = " ".join(text.split())

    return text in HEADER_ALIASES


def canonical_headers() -> set[str]:
    """
    Return all canonical header names.
    """

    return set(HEADER_ALIASES.values())


__all__ = [
    "HEADER_ALIASES",
    "normalize_header",
    "is_supported_header",
    "canonical_headers",
]
