"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : core/loader.py
Purpose     : Production Excel Workbook Loader

Loads Excel workbooks, validates worksheet headers,
and converts worksheet rows into Invoice objects.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import load_workbook as openpyxl_load_workbook
from openpyxl.worksheet.worksheet import Worksheet

from config.settings import settings

from core.exceptions import (
    ValidationError,
    EmptyWorksheetError,
    WorkbookLoadError,
    WorksheetNotFoundError,
)

from core.header_validator import (
    validate_headers,
)

from core.logger import logger
from core.validator import validate_invoice

from models.invoice import Invoice
from models.load_result import LoadResult, RejectedRow

from utils.files import ensure_readable
from utils.gst import ensure_valid_gstin
from utils.dates import parse_invoice_date
from utils.numbers import normalize_amount, amounts_equal

# ============================================================================
# PRIVATE HELPERS
# ============================================================================


def _open_workbook(
    path: Path,
):
    """
    Open an Excel workbook.
    """

    try:

        return openpyxl_load_workbook(
            filename=path,
            data_only=True,
            read_only=settings.read_only_excel,
        )

    except Exception as exc:

        raise WorkbookLoadError(
            f"Unable to open workbook: {path}"
        ) from exc


def _get_worksheet(
    workbook,
    sheet_name: str | None,
) -> Worksheet:
    """
    Return requested worksheet.
    """

    if sheet_name is None:

        if not workbook.worksheets:

            raise EmptyWorksheetError(
                "Workbook contains no worksheets."
            )

        return workbook.worksheets[
            settings.default_sheet_index
        ]

    if sheet_name not in workbook.sheetnames:

        raise WorksheetNotFoundError(
            f"Worksheet not found: {sheet_name}"
        )

    return workbook[sheet_name]


def _read_headers(
    worksheet: Worksheet,
) -> dict[str, int]:
    """
    Read and validate worksheet headers.

    Returns
    -------
    dict[str, int]
        Canonical header -> zero-based column index.
    """

    row = next(
        worksheet.iter_rows(
            min_row=settings.header_row,
            max_row=settings.header_row,
            values_only=True,
        ),
        None,
    )

    if row is None:

        raise EmptyWorksheetError(
            "Worksheet contains no header row."
        )

    validation = validate_headers(
        list(row)
    )

    if validation.duplicate_columns:
        raise ValueError(f"Duplicate columns: {', '.join(validation.duplicate_columns)}")

    if not validation.is_valid:

        missing = ", ".join(
            validation.missing_columns
        )

        raise ValueError(
            f"Missing required columns: {missing}"
        )

    header_map: dict[str, int] = {}

    for name, position in (
        validation.normalized_headers.items()
    ):

        header_map[name] = position - 1

    return header_map

# ============================================================================
# ROW PROCESSING
# ============================================================================


def _create_invoice(
    row: tuple[Any, ...],
    header_map: dict[str, int],
) -> Invoice:
    """
    Create an Invoice object from a worksheet row.
    """

    def value(
        column: str,
    ) -> Any:

        index = header_map.get(
            column,
        )

        if index is None:
            return None

        if index >= len(row):
            return None

        return row[index]

    def amount(column: str):
        raw = value(column)
        if column == "cess" and column not in header_map:
            return normalize_amount(0)
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            raise ValidationError(f"Missing monetary value: {column}")
        return normalize_amount(raw)

    kind = str(value("document_type") or "INVOICE").strip().upper()
    if kind not in {"INVOICE", "CREDIT_NOTE", "DEBIT_NOTE"}:
        raise ValidationError(f"Unsupported document type: {kind}")
    invoice = Invoice(
        document_type=kind,
        supplier_name=str(value("supplier_name") or "").strip(),
        gstin=ensure_valid_gstin(
            value("gstin")
        ),

        invoice_number=str(
            value("invoice_number") or ""
        ).strip(),

        invoice_date=parse_invoice_date(
            value("invoice_date")
        ),

        taxable_value=amount("taxable_value"),

        cgst=amount("cgst"),

        sgst=amount("sgst"),

        igst=amount("igst"),

        cess=amount("cess"),

        total_amount=amount("total_amount"),
    )
    amounts = (invoice.taxable_value, invoice.cgst, invoice.sgst, invoice.igst, invoice.cess, invoice.total_amount)
    if kind == "CREDIT_NOTE" and any(x > 0 for x in amounts):
        raise ValidationError("Credit note amounts must be non-positive")
    if kind != "CREDIT_NOTE" and any(x < 0 for x in amounts):
        raise ValidationError("Invoice/debit note amounts must be non-negative")
    if not amounts_equal(invoice.total_amount, invoice.expected_total()):
        raise ValidationError("Invoice total does not equal taxable value plus taxes")
    return invoice


def _load_rows(
    worksheet: Worksheet,
    header_map: dict[str, int],
    source: str = "",
) -> LoadResult:
    """
    Load worksheet rows into Invoice objects.
    """

    result = LoadResult()

    result.worksheet_name = (
        worksheet.title
    )

    for row_number, row in enumerate(
        worksheet.iter_rows(
            min_row=settings.header_row + 1,
            values_only=True,
        ),
        start=settings.header_row + 1,
    ):

        result.total_rows += 1

        if row is None:

            result.skipped_rows += 1

            continue

        if all(
            cell is None
            for cell in row
        ):

            result.skipped_rows += 1

            continue

        try:

            invoice = _create_invoice(
                row,
                header_map,
            )

            validate_invoice(invoice)
            invoice.source = source
            invoice.row_number = row_number
            result.invoices.append(invoice)

            result.loaded_rows += 1

        except Exception as exc:

            logger.warning(
                "Skipping worksheet row %s: %s",
                row_number,
                exc,
            )

            result.skipped_rows += 1
            result.rejected_rows.append(RejectedRow(source, worksheet.title, row_number, str(exc)))

    return result

# ============================================================================
# PUBLIC API
# ============================================================================


def load_workbook(
    file_path: str | Path,
    sheet_name: str | None = None,
) -> LoadResult:
    """
    Load an Excel workbook.

    Parameters
    ----------
    file_path
        Workbook path.

    sheet_name
        Optional worksheet name.

    Returns
    -------
    LoadResult
    """

    path = ensure_readable(
        file_path,
    )

    logger.info(
        "Loading workbook: %s",
        path,
    )

    workbook = _open_workbook(
        path,
    )

    try:

        worksheet = _get_worksheet(
            workbook,
            sheet_name,
        )

        header_map = _read_headers(
            worksheet,
        )

        result = _load_rows(
            worksheet,
            header_map,
            str(path),
        )

        logger.info(
            "Workbook loaded successfully. "
            "Invoices=%s "
            "Skipped=%s",
            result.loaded_rows,
            result.skipped_rows,
        )

        return result

    finally:

        try:
            workbook.close()
        except Exception:
            pass


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================


__all__ = [
    "load_workbook",
]
