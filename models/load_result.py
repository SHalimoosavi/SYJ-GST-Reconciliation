"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : models/load_result.py
Purpose     : Workbook loading result model

Represents the outcome of loading an Excel workbook.

This object is returned by the loader instead of returning multiple
values in a tuple.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field

from models.invoice import Invoice


@dataclass(frozen=True, slots=True)
class RejectedRow:
    file: str
    worksheet: str
    row: int
    reason: str


@dataclass(slots=True)
class LoadResult:
    """
    Represents the result of loading an Excel worksheet.
    """

    invoices: list[Invoice] = field(default_factory=list)

    rejected_rows: list[RejectedRow] = field(default_factory=list)

    worksheet_name: str = ""

    total_rows: int = 0

    loaded_rows: int = 0

    skipped_rows: int = 0

    def success(self) -> bool:
        """
        Returns True if at least one invoice was loaded.
        """

        return self.loaded_rows > 0

    @property
    def failed_rows(self) -> int:
        """
        Returns the number of rows that failed to load.
        """

        return self.total_rows - self.loaded_rows

    def __len__(self) -> int:
        """
        Returns the number of loaded invoices.
        """

        return len(self.invoices)
