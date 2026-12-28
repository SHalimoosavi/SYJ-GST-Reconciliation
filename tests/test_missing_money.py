import pytest
from openpyxl import Workbook
from core.loader import load_workbook


@pytest.mark.parametrize("value,loaded", [(None, 0), (" ", 0), (0, 1)])
def test_missing_amount_not_zero(tmp_path, value, loaded):
    book = Workbook()
    sheet = book.active
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["29ABCDE1234F1ZW", "INV1", "2026-04-01", 100, 9, 9, value, 0, 118])
    path = tmp_path / "input.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert result.loaded_rows == loaded
    assert result.skipped_rows == 1 - loaded
