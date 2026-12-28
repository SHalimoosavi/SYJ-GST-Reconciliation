"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/header_validator.py
Purpose     : Header Validation Engine

Validates worksheet headers before invoice loading.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ============================================================================
# REQUIRED COLUMNS
# ============================================================================

REQUIRED_COLUMNS = {
    "gstin",
    "invoice_number",
    "invoice_date",
    "taxable_value",
    "cgst",
    "sgst",
    "igst",
    "total_amount",
}


# ============================================================================
# HEADER ALIASES
# ============================================================================

HEADER_ALIASES = {
    "supplier_name": ["supplier name", "vendor name"],
    "document_type": ["document type", "doc type"],
    "gstin": [
        "gstin",
        "gst no",
        "gst number",
        "gst registration number",
    ],

    "invoice_number": [
        "invoice number",
        "invoice no",
        "invoice",
        "bill number",
        "bill no",
    ],

    "invoice_date": [
        "invoice date",
        "date",
        "bill date",
    ],

    "taxable_value": [
        "taxable value",
        "taxable amount",
        "taxable",
    ],

    "cgst": [
        "cgst",
        "cgst amount",
    ],

    "sgst": [
        "sgst",
        "sgst amount",
    ],

    "igst": [
        "igst",
        "igst amount",
    ],

    "cess": [
        "cess",
        "cess amount",
    ],

    "total_amount": [
        "total",
        "total amount",
        "invoice total",
        "gross amount",
    ],
}


# ============================================================================
# RESULT MODEL
# ============================================================================


@dataclass(slots=True)
class HeaderValidationResult:
    """
    Result of worksheet header validation.
    """

    normalized_headers: dict[str, int] = field(
        default_factory=dict,
    )

    missing_columns: list[str] = field(
        default_factory=list,
    )

    duplicate_columns: list[str] = field(default_factory=list)

    unknown_columns: list[str] = field(
        default_factory=list,
    )

    @property
    def is_valid(self) -> bool:
        return not self.missing_columns

# ============================================================================
# NORMALIZATION
# ============================================================================


def _normalize(
    value: str,
) -> str:
    """
    Normalize a header value for comparison.
    """

    return (
        value.strip()
        .lower()
        .replace("_", " ")
        .replace("-", " ")
    )


def _build_alias_lookup() -> dict[str, str]:
    """
    Build reverse alias lookup.

    Returns
    -------
    dict
        alias -> canonical name
    """

    lookup: dict[str, str] = {}

    for canonical, aliases in HEADER_ALIASES.items():

        lookup[_normalize(canonical)] = canonical

        for alias in aliases:

            lookup[
                _normalize(alias)
            ] = canonical

    return lookup


_ALIAS_LOOKUP = _build_alias_lookup()


# ============================================================================
# VALIDATION
# ============================================================================


def validate_headers(
    headers: list[str],
) -> HeaderValidationResult:
    """
    Validate worksheet headers.

    Parameters
    ----------
    headers
        Raw worksheet header row.

    Returns
    -------
    HeaderValidationResult
    """

    result = HeaderValidationResult()

    for index, header in enumerate(
        headers,
        start=1,
    ):

        if header is None:
            continue

        normalized = _normalize(
            str(header)
        )

        canonical = _ALIAS_LOOKUP.get(
            normalized
        )

        if canonical is None:

            result.unknown_columns.append(
                str(header)
            )

            continue

        if (
            canonical
            not in result.normalized_headers
        ):
            result.normalized_headers[
                canonical
            ] = index
        else:
            result.duplicate_columns.append(canonical)

    for column in sorted(
        REQUIRED_COLUMNS
    ):

        if (
            column
            not in result.normalized_headers
        ):

            result.missing_columns.append(
                column
            )

    return result


__all__ = [
    "REQUIRED_COLUMNS",
    "HEADER_ALIASES",
    "HeaderValidationResult",
    "validate_headers",
]
