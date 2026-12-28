"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_header_validator.py
Purpose     : Header Validation Engine Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from core.header_validator import (
    validate_headers,
)


# ============================================================================
# VALID HEADERS
# ============================================================================


def test_standard_headers_are_valid() -> None:
    """
    Standard GST headers should validate.
    """

    headers = [
        "GSTIN",
        "Invoice Number",
        "Invoice Date",
        "Taxable Value",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert result.missing_columns == []


def test_alias_headers_are_valid() -> None:
    """
    Header aliases should resolve correctly.
    """

    headers = [
        "GST No",
        "Invoice No",
        "Bill Date",
        "Taxable Amount",
        "CGST Amount",
        "SGST Amount",
        "IGST Amount",
        "CESS Amount",
        "Gross Amount",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert result.normalized_headers[
        "gstin"
    ] == 1

    assert result.normalized_headers[
        "invoice_number"
    ] == 2

# ============================================================================
# INVALID HEADERS
# ============================================================================


def test_missing_required_column_is_detected() -> None:
    """
    Missing required columns should invalidate the header set.
    """

    headers = [
        "GSTIN",
        "Invoice Number",
        "Invoice Date",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

    result = validate_headers(
        headers,
    )

    assert not result.is_valid

    assert "taxable_value" in result.missing_columns


def test_unknown_columns_are_reported() -> None:
    """
    Unknown columns should be preserved for diagnostics.
    """

    headers = [
        "GSTIN",
        "Invoice Number",
        "Invoice Date",
        "Taxable Value",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
        "Customer Name",
        "Remarks",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert "Customer Name" in result.unknown_columns

    assert "Remarks" in result.unknown_columns


# ============================================================================
# HEADER NORMALIZATION
# ============================================================================


def test_mixed_case_headers_are_normalized() -> None:
    """
    Header matching should be case-insensitive.
    """

    headers = [
        "gStIn",
        "InVoIcE NuMbEr",
        "INVOICE DATE",
        "TaXaBlE VaLuE",
        "CgSt",
        "sGsT",
        "IGST",
        "CeSs",
        "ToTaL AmOuNt",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert result.normalized_headers[
        "gstin"
    ] == 1

    assert result.normalized_headers[
        "invoice_number"
    ] == 2


def test_headers_with_extra_whitespace_are_normalized() -> None:
    """
    Leading and trailing whitespace should be ignored.
    """

    headers = [
        "  GSTIN  ",
        " Invoice Number ",
        " Invoice Date ",
        " Taxable Value ",
        " CGST ",
        " SGST ",
        " IGST ",
        " CESS ",
        " Total Amount ",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert result.missing_columns == []

# ============================================================================
# EDGE CASES
# ============================================================================


def test_empty_header_list_is_invalid() -> None:
    """
    Empty header list should fail validation.
    """

    result = validate_headers([])

    assert not result.is_valid

    assert set(result.missing_columns) == {
        "gstin", "invoice_number", "invoice_date", "taxable_value",
        "cgst", "sgst", "igst", "total_amount",
    }


def test_duplicate_headers_keep_first_occurrence() -> None:
    """
    Duplicate canonical headers should map to the first occurrence.
    """

    headers = [
        "GSTIN",
        "Invoice Number",
        "Invoice Number",
        "Invoice Date",
        "Taxable Value",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert (
        result.normalized_headers[
            "invoice_number"
        ]
        == 2
    )


def test_canonical_header_mapping() -> None:
    """
    Every required header should be normalized.
    """

    headers = [
        "GSTIN",
        "Invoice Number",
        "Invoice Date",
        "Taxable Value",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

    result = validate_headers(
        headers,
    )

    expected = {
        "gstin",
        "invoice_number",
        "invoice_date",
        "taxable_value",
        "cgst",
        "sgst",
        "igst",
        "cess",
        "total_amount",
    }

    assert (
        set(
            result.normalized_headers.keys()
        )
        == expected
    )


def test_alias_collision_uses_first_valid_mapping() -> None:
    """
    Multiple aliases for the same canonical field should
    preserve the first occurrence.
    """

    headers = [
        "GSTIN",
        "GST Number",
        "Invoice No",
        "Invoice Number",
        "Invoice Date",
        "Taxable Amount",
        "CGST",
        "SGST",
        "IGST",
        "CESS",
        "Total Amount",
    ]

    result = validate_headers(
        headers,
    )

    assert result.is_valid

    assert (
        result.normalized_headers[
            "gstin"
        ]
        == 1
    )

    assert (
        result.normalized_headers[
            "invoice_number"
        ]
        == 3
    )

# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "test_standard_headers_are_valid",
    "test_alias_headers_are_valid",
    "test_missing_required_column_is_detected",
    "test_unknown_columns_are_reported",
    "test_mixed_case_headers_are_normalized",
    "test_headers_with_extra_whitespace_are_normalized",
    "test_empty_header_list_is_invalid",
    "test_duplicate_headers_keep_first_occurrence",
    "test_canonical_header_mapping",
    "test_alias_collision_uses_first_valid_mapping",
]
