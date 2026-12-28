from openpyxl import Workbook
from core.loader import load_workbook


def test_inconsistent_total_is_rejected(tmp_path):
    book = Workbook()
    sheet = book.active
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["29ABCDE1234F1ZW", "INV1", "2026-04-01", 100, 9, 9, 0, 0, 119])
    path = tmp_path / "input.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert result.loaded_rows == 0
    assert "total" in result.rejected_rows[0].reason.lower()
