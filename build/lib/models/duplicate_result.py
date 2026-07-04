"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : models/duplicate_result.py
Purpose     : Duplicate Detection Models

Represents duplicate invoice groups detected before reconciliation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field

from models.invoice import Invoice


@dataclass(slots=True)
class DuplicateGroup:
    """
    Represents a group of invoices sharing the same invoice key.
    """

    key: str

    invoices: list[Invoice] = field(default_factory=list)

    @property
    def count(self) -> int:
        """
        Returns the number of invoices in this group.
        """

        return len(self.invoices)

    @property
    def first(self) -> Invoice:
        """
        Returns the first invoice in the group.
        """

        return self.invoices[0]

    def add(
        self,
        invoice: Invoice,
    ) -> None:
        """
        Add an invoice to the duplicate group.
        """

        self.invoices.append(invoice)

    def __len__(self) -> int:
        return len(self.invoices)

    def __iter__(self):
        return iter(self.invoices)

    def __str__(self) -> str:
        return (
            f"{self.key} "
            f"({self.count} invoices)"
        )


@dataclass(slots=True)
class DuplicateResult:
    """
    Result returned by the duplicate detection engine.
    """

    duplicate_groups: list[DuplicateGroup] = field(
        default_factory=list
    )

    unique_invoices: list[Invoice] = field(
        default_factory=list
    )

    @property
    def has_duplicates(self) -> bool:
        """
        Returns True if duplicates exist.
        """

        return len(self.duplicate_groups) > 0

    @property
    def duplicate_count(self) -> int:
        """
        Returns the number of duplicate groups.
        """

        return len(self.duplicate_groups)

    @property
    def duplicate_invoice_count(self) -> int:
        """
        Returns the total invoices that belong to duplicate groups.
        """

        return sum(
            group.count
            for group in self.duplicate_groups
        )

    @property
    def unique_count(self) -> int:
        """
        Returns the number of unique invoices.
        """

        return len(self.unique_invoices)

    def add_group(
        self,
        group: DuplicateGroup,
    ) -> None:
        """
        Add a duplicate group.
        """

        self.duplicate_groups.append(group)

    def add_unique(
        self,
        invoice: Invoice,
    ) -> None:
        """
        Add a unique invoice.
        """

        self.unique_invoices.append(invoice)

    def __len__(self) -> int:
        return self.unique_count

    def __str__(self) -> str:
        return (
            "DuplicateResult("
            f"groups={self.duplicate_count}, "
            f"duplicates={self.duplicate_invoice_count}, "
            f"unique={self.unique_count})"
        )


__all__ = [
    "DuplicateGroup",
    "DuplicateResult",
]
