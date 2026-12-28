from openpyxl import Workbook
from core.loader import load_workbook


def test_missing_number_is_in_ledger(tmp_path):
    book = Workbook()
    book.active.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                        "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    book.active.append(["29ABCDE1234F1ZW", None, "2026-04-01", 100, 9, 9, 0, 0, 118])
    path = tmp_path / "input.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert result.loaded_rows == 0
    assert result.rejected_rows[0].row == 2
    assert "Invoice number" in result.rejected_rows[0].reason
