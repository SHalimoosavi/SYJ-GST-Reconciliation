"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : models/report_context.py
Purpose     : Report Context Model

Shared immutable context passed to all report generation modules.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from core.calculator import ReconciliationStatistics
from core.matcher import MatchResult
from models.duplicate_result import DuplicateResult
from models.reconciliation_result import ReconciliationResult


@dataclass(slots=True, frozen=True)
class ReportContext:
    """
    Shared report generation context.
    """

    statistics: ReconciliationStatistics

    matches: MatchResult

    reconciliation_results: list[
        ReconciliationResult
    ]

    supplier_duplicates: DuplicateResult

    purchase_duplicates: DuplicateResult

    supplier_file: Path

    purchase_file: Path

    report_file: Path

    generated_at: datetime

    application_name: str

    version: str

    @property
    def supplier_filename(self) -> str:
        """
        Supplier workbook filename.
        """

        return self.supplier_file.name

    @property
    def purchase_filename(self) -> str:
        """
        Purchase workbook filename.
        """

        return self.purchase_file.name

    @property
    def report_filename(self) -> str:
        """
        Generated report filename.
        """

        return self.report_file.name


__all__ = [
    "ReportContext",
]
