"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : models/reconciliation_result.py
Purpose     : Reconciliation Result Model

Represents the comparison result between a supplier invoice and a
purchase invoice.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field

from models.invoice import Invoice


@dataclass(slots=True)
class ReconciliationResult:
    """
    Represents the reconciliation outcome for one matched invoice pair.
    """

    supplier: Invoice

    purchase: Invoice

    status: str

    mismatches: list[str] = field(default_factory=list)

    @property
    def is_match(self) -> bool:
        """
        Returns True if there are no mismatches.
        """

        return len(self.mismatches) == 0

    @property
    def mismatch_count(self) -> int:
        """
        Returns total mismatch count.
        """

        return len(self.mismatches)

    def add_mismatch(
        self,
        field: str,
    ) -> None:
        """
        Add a mismatch if not already present.
        """

        if field not in self.mismatches:
            self.mismatches.append(field)

    def __str__(self) -> str:
        """
        Human-readable representation.
        """

        return (
            f"{self.supplier.invoice_number} "
            f"[{self.status}] "
            f"{', '.join(self.mismatches)}"
        )
