"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : utils/gst.py
Purpose     : GST Intelligence Engine

Provides GSTIN normalization, validation, extraction and comparison
utilities for the entire application.

This module is the ONLY place where GSTIN business rules are implemented.

Utilities never:
- print()
- input()
- exit()

Utilities only:
- return values
- raise custom exceptions
- remain pure

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

import re

from core.exceptions import InvalidGSTINError

# ============================================================================
# GST STATE / UNION TERRITORY CODES
# ============================================================================

VALID_STATE_CODES = {
    "01", "02", "03", "04", "05", "06", "07",
    "08", "09", "10", "11", "12", "13", "14",
    "15", "16", "17", "18", "19", "20", "21",
    "22", "23", "24", "25", "26", "27", "29",
    "30", "31", "32", "33", "34", "35", "36",
    "37", "38",
    "97",
    "99",
}

# ============================================================================
# GSTIN REGEX
# ============================================================================

GSTIN_PATTERN = re.compile(
    r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$"
)

# ============================================================================
# NORMALIZATION
# ============================================================================


def normalize_gstin(gstin: object) -> str:
    """
    Normalize GSTIN.

    Parameters
    ----------
    gstin
        Raw GSTIN.

    Returns
    -------
    str
        Uppercase GSTIN with whitespace removed.
    """

    if gstin is None:
        return ""

    return (
        str(gstin)
        .strip()
        .upper()
        .replace(" ", "")
    )


# ============================================================================
# VALIDATION
# ============================================================================


def is_valid_gstin(gstin: object) -> bool:
    """
    Check whether a GSTIN has a valid structure.

    Parameters
    ----------
    gstin
        GSTIN.

    Returns
    -------
    bool
    """

    gstin = normalize_gstin(gstin)

    if len(gstin) != 15:
        return False

    if GSTIN_PATTERN.fullmatch(gstin) is None:
        return False

    if extract_state_code(gstin) not in VALID_STATE_CODES:
        return False

    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    factor = 2
    total = 0
    for char in reversed(gstin[:14]):
        product = alphabet.index(char) * factor
        total += product // 36 + product % 36
        factor = 3 - factor
    return gstin[14] == alphabet[(36 - total % 36) % 36]


def ensure_valid_gstin(gstin: object) -> str:
    """
    Validate GSTIN.

    Parameters
    ----------
    gstin
        GSTIN.

    Returns
    -------
    str
        Normalized GSTIN.

    Raises
    ------
    InvalidGSTINError
    """

    normalized = normalize_gstin(gstin)

    if not is_valid_gstin(normalized):
        raise InvalidGSTINError(
            f"Invalid GSTIN: {gstin}"
        )

    return normalized


# ============================================================================
# EXTRACTION
# ============================================================================


def extract_state_code(gstin: object) -> str:
    """
    Return GST State Code.
    """

    gstin = normalize_gstin(gstin)

    return gstin[:2]


def extract_pan(gstin: object) -> str:
    """
    Return PAN portion of GSTIN.
    """

    gstin = normalize_gstin(gstin)

    return gstin[2:12]


def extract_entity_number(gstin: object) -> str:
    """
    Return entity number.
    """

    gstin = normalize_gstin(gstin)

    return gstin[12]


def extract_check_character(gstin: object) -> str:
    """
    Return GSTIN check character.
    """

    gstin = normalize_gstin(gstin)

    return gstin[14]

# ============================================================================
# COMPARISON
# ============================================================================

def is_same_gstin(
    left: object,
    right: object,
) -> bool:
    """
    Compare two GSTINs after normalization.

    Parameters
    ----------
    left
        First GSTIN.

    right
        Second GSTIN.

    Returns
    -------
    bool
        True if both GSTINs are identical.
    """

    return (
        normalize_gstin(left)
        ==
        normalize_gstin(right)
    )


# ============================================================================
# BUSINESS HELPERS
# ============================================================================

def is_intrastate_transaction(
    supplier_gstin: object,
    buyer_gstin: object,
) -> bool:
    """
    Determine whether a transaction is intra-state.

    Parameters
    ----------
    supplier_gstin
        Supplier GSTIN.

    buyer_gstin
        Buyer GSTIN.

    Returns
    -------
    bool
    """

    supplier = ensure_valid_gstin(supplier_gstin)
    buyer = ensure_valid_gstin(buyer_gstin)

    return (
        extract_state_code(supplier)
        ==
        extract_state_code(buyer)
    )


def is_interstate_transaction(
    supplier_gstin: object,
    buyer_gstin: object,
) -> bool:
    """
    Determine whether a transaction is inter-state.

    Parameters
    ----------
    supplier_gstin
        Supplier GSTIN.

    buyer_gstin
        Buyer GSTIN.

    Returns
    -------
    bool
    """

    return not is_intrastate_transaction(
        supplier_gstin,
        buyer_gstin,
    )


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "normalize_gstin",
    "is_valid_gstin",
    "ensure_valid_gstin",
    "extract_state_code",
    "extract_pan",
    "extract_entity_number",
    "extract_check_character",
    "is_same_gstin",
    "is_intrastate_transaction",
    "is_interstate_transaction",
]
