"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/exceptions.py
Purpose     : Custom application exceptions

All business modules raise only exceptions defined here.
The presentation layer (main.py) is responsible for displaying
user-friendly messages.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations


class SYJGSTError(Exception):
    """
    Base exception for the application.

    All custom exceptions inherit from this class.
    """

    pass


class InvalidExcelFileError(SYJGSTError):
    """Raised when an Excel file is invalid."""


class UnsupportedFileTypeError(SYJGSTError):
    """Raised when an unsupported file type is supplied."""


class WorkbookLoadError(SYJGSTError):
    """Raised when a workbook cannot be opened."""


class WorksheetNotFoundError(SYJGSTError):
    """Raised when the requested worksheet is missing."""


class EmptyWorksheetError(SYJGSTError):
    """Raised when a worksheet contains no usable data."""


class MissingMandatoryColumnError(SYJGSTError):
    """Raised when required columns are missing."""


class InvalidHeaderError(SYJGSTError):
    """Raised when headers cannot be recognized."""


class InvalidGSTINError(SYJGSTError):
    """Raised when a GSTIN is invalid."""


class InvalidInvoiceError(SYJGSTError):
    """Raised when an invoice is malformed."""


class DuplicateInvoiceError(SYJGSTError):
    """Raised when duplicate invoices are detected."""


class ValidationError(SYJGSTError):
    """Raised when validation fails."""


class ReconciliationError(SYJGSTError):
    """Raised when reconciliation cannot be completed."""


class ReportGenerationError(SYJGSTError):
    """Raised when report generation fails."""
