"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/duplicates.py
Purpose     : Duplicate Detection Engine

Detects duplicate invoices before reconciliation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from collections import OrderedDict

from models.duplicate_result import (
    DuplicateGroup,
    DuplicateResult,
)
from models.invoice import Invoice


def detect_duplicates(
    invoices: list[Invoice],
) -> DuplicateResult:
    """
    Detect duplicate invoices.

    A duplicate is defined as multiple invoices sharing the
    same invoice_key().

    Parameters
    ----------
    invoices
        Validated invoices.

    Returns
    -------
    DuplicateResult
        Duplicate detection result.
    """

    groups: OrderedDict[
        str,
        DuplicateGroup,
    ] = OrderedDict()

    for invoice in invoices:

        key = invoice.invoice_key()

        if key not in groups:

            groups[key] = DuplicateGroup(
                key=key,
            )

        groups[key].add(invoice)

    result = DuplicateResult()

    for group in groups.values():

        if group.count == 1:

            result.add_unique(
                group.first,
            )

        else:

            result.add_group(
                group,
            )

    return result


__all__ = [
    "detect_duplicates",
]
