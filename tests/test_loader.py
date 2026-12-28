"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_loader.py
Purpose     : Workbook Loader Tests

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

import pytest
from openpyxl import Workbook
from core.loader import load_workbook

from core.exceptions import (
    EmptyWorksheetError,
    WorkbookLoadError,
    InvalidExcelFileError,
)

# ============================================================================
# HELPERS
# ============================================================================


def _save_workbook(
    workbook: Workbook,
    path: Path,
) -> Path:
    """
    Save workbook and return its path.
    """

    workbook.save(path)

    workbook.close()

    return path


def _create_valid_workbook(
    path: Path,
) -> Path:
    """
    Create a valid GST workbook.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = "Invoices"

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV001",
            "2026-04-01",
            1000,
            90,
            90,
            0,
            0,
            1180,
        ]
    )

    return _save_workbook(
        workbook,
        path,
    )

# ============================================================================
# LOADING
# ============================================================================


def test_load_valid_workbook(
    tmp_path: Path,
) -> None:
    """
    A valid workbook should load successfully.
    """

    workbook_path = _create_valid_workbook(
        tmp_path / "supplier.xlsx",
    )

    result = load_workbook(
        workbook_path,
    )

    assert result.loaded_rows == 1

    assert result.skipped_rows == 0

    assert len(result.invoices) == 1

    invoice = result.invoices[0]

    assert invoice.invoice_number == "INV001"

    assert invoice.gstin == "29ABCDE1234F1ZW"

    assert invoice.total_amount == 1180


def test_load_with_header_aliases(
    tmp_path: Path,
) -> None:
    """
    Header aliases should load correctly.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV002",
            "2026-04-02",
            2000,
            180,
            180,
            0,
            0,
            2360,
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "aliases.xlsx",
    )

    result = load_workbook(
        workbook_path,
    )

    assert result.loaded_rows == 1

    invoice = result.invoices[0]

    assert invoice.invoice_number == "INV002"

    assert invoice.taxable_value == 2000

    assert invoice.total_amount == 2360


def test_invalid_workbook_path(
    tmp_path: Path,
) -> None:
    """
    Loading a non-existent workbook should fail.
    """

    missing = (
        tmp_path
        / "missing.xlsx"
    )

    from core.exceptions import (
        InvalidExcelFileError,
    )

    ...

    with pytest.raises(
        InvalidExcelFileError,
    ):

        load_workbook(
            missing,
        )
# ============================================================================
# ERROR HANDLING
# ============================================================================


def test_empty_worksheet_raises_error(
    tmp_path: Path,
) -> None:
    """
    Workbook without a header row should raise EmptyWorksheetError.
    """

    workbook = Workbook()

    worksheet = workbook.active

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "empty.xlsx",
    )

    with pytest.raises(
        EmptyWorksheetError,
    ):

        load_workbook(
            workbook_path,
        )


def test_missing_required_headers(
    tmp_path: Path,
) -> None:
    """
    Missing mandatory GST columns should fail validation.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.append(
        [
            "GSTIN",
            "Invoice Number",
            "Invoice Date",
        ]
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV001",
            "2026-04-01",
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "missing_headers.xlsx",
    )

    with pytest.raises(
        ValueError,
    ):

        load_workbook(
            workbook_path,
        )


def test_blank_rows_are_skipped(
    tmp_path: Path,
) -> None:
    """
    Blank worksheet rows should be skipped.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV001",
            "2026-04-01",
            1000,
            90,
            90,
            0,
            0,
            1180,
        ]
    )

    worksheet.append(
        [
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
        ]
    )

    worksheet.append(
        [
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "blank_rows.xlsx",
    )

    result = load_workbook(
        workbook_path,
    )

    assert result.loaded_rows == 1

    assert result.skipped_rows == 2


def test_invalid_gstin_row_is_skipped(
    tmp_path: Path,
) -> None:
    """
    Rows containing invalid GSTIN values should be skipped.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "INVALID_GSTIN",
            "INV001",
            "2026-04-01",
            1000,
            90,
            90,
            0,
            0,
            1180,
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "invalid_gstin.xlsx",
    )

    result = load_workbook(
        workbook_path,
    )

    assert result.loaded_rows == 0

    assert result.skipped_rows == 1

    assert len(result.invoices) == 0

# ============================================================================
# REGRESSION TESTS
# ============================================================================


def test_multiple_invoices_load_successfully(
    tmp_path: Path,
) -> None:
    """
    Multiple valid invoices should load successfully.
    """

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV001",
            "2026-04-01",
            1000,
            90,
            90,
            0,
            0,
            1180,
        ]
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV002",
            "2026-04-02",
            2000,
            180,
            180,
            0,
            0,
            2360,
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "multiple.xlsx",
    )

    result = load_workbook(
        workbook_path,
    )

    assert result.loaded_rows == 2

    assert result.skipped_rows == 0

    assert result.invoices[1].invoice_number == "INV002"


def test_load_specific_worksheet(
    tmp_path: Path,
) -> None:
    """
    Loading a named worksheet should work correctly.
    """

    workbook = Workbook()

    workbook.active.title = "Ignore"

    worksheet = workbook.create_sheet(
        "GST"
    )

    worksheet.append(
        [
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
    )

    worksheet.append(
        [
            "29ABCDE1234F1ZW",
            "INV100",
            "2026-04-01",
            1000,
            90,
            90,
            0,
            0,
            1180,
        ]
    )

    workbook_path = _save_workbook(
        workbook,
        tmp_path / "named_sheet.xlsx",
    )

    result = load_workbook(
        workbook_path,
        sheet_name="GST",
    )

    assert result.loaded_rows == 1

    assert result.invoices[0].invoice_number == "INV100"


def test_invalid_sheet_name_raises(
    tmp_path: Path,
) -> None:
    """
    Invalid worksheet names should raise an exception.
    """

    workbook_path = _create_valid_workbook(
        tmp_path / "supplier.xlsx",
    )

    with pytest.raises(
        Exception,
    ):

        load_workbook(
            workbook_path,
            sheet_name="DoesNotExist",
        )


# ============================================================================
# EXPORTS
# ============================================================================


__all__ = [
    "test_load_valid_workbook",
    "test_load_with_header_aliases",
    "test_invalid_workbook_path",
    "test_empty_worksheet_raises_error",
    "test_missing_required_headers",
    "test_blank_rows_are_skipped",
    "test_invalid_gstin_row_is_skipped",
    "test_multiple_invoices_load_successfully",
    "test_load_specific_worksheet",
    "test_invalid_sheet_name_raises",
]
