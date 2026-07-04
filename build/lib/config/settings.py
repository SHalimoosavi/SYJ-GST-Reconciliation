"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : config/settings.py
Purpose     : Application runtime settings

This module centralizes configurable runtime settings used throughout
the application.

Business logic should NEVER hardcode configuration values.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.constants import (
    REPORTS_DIR,
    DEFAULT_REPORT_NAME,
    AMOUNT_TOLERANCE,
)


@dataclass(slots=True)
class Settings:
    """
    Runtime configuration.

    A single instance of this class is shared throughout the application.
    """

    # ------------------------------------------------------------------
    # Logging
    # ------------------------------------------------------------------

    log_level: str = "INFO"

    # ------------------------------------------------------------------
    # Excel
    # ------------------------------------------------------------------

    default_sheet_index: int = 0

    header_row: int = 1

    # ------------------------------------------------------------------
    # Reports
    # ------------------------------------------------------------------

    reports_directory: Path = REPORTS_DIR

    report_filename: str = DEFAULT_REPORT_NAME

    overwrite_reports: bool = True

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    amount_tolerance: float = AMOUNT_TOLERANCE

    strict_gstin_validation: bool = True

    strict_column_validation: bool = True

    # ------------------------------------------------------------------
    # Reconciliation
    # ------------------------------------------------------------------

    ignore_case_invoice_number: bool = True

    trim_whitespace: bool = True

    # ------------------------------------------------------------------
    # Performance
    # ------------------------------------------------------------------

    read_only_excel: bool = True

    # ------------------------------------------------------------------
    # Startup
    # ------------------------------------------------------------------

    def initialize(self) -> None:
        """
        Prepare application directories.

        Safe to call multiple times.
        """

        self.reports_directory.mkdir(
            parents=True,
            exist_ok=True,
        )


settings = Settings()
