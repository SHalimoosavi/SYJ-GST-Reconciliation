import pytest
from openpyxl import Workbook

from core.loader import load_workbook
from utils.gst import is_valid_gstin


@pytest.mark.parametrize("gstin,valid", [
    ("29ABCDE1234F1ZW", True),
    ("29ABCDE1234F1Z5", False),
    ("29abcde1234f1zw", True),
    ("29ABCDE1234F1Z", False),
])
def test_checksum(gstin, valid):
    assert is_valid_gstin(gstin) is valid


def test_bad_checksum_rejected_at_import(tmp_path):
    book = Workbook()
    sheet = book.active
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["29ABCDE1234F1Z5", "INV1", "2026-04-01", 100, 9, 9, 0, 0, 118])
    path = tmp_path / "input.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert result.loaded_rows == 0
    assert result.skipped_rows == 1
