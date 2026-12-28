from openpyxl import Workbook
from core.loader import load_workbook


def test_rejected_row_provenance(tmp_path):
    book = Workbook()
    sheet = book.active
    sheet.title = "Invoices"
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["29ABCDE1234F1Z5", "INV1", "2026-04-01", 100, 9, 9, 0, 0, 118])
    path = tmp_path / "input.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert len(result.rejected_rows) == 1
    row = result.rejected_rows[0]
    assert row.file == str(path.resolve())
    assert row.worksheet == "Invoices"
    assert row.row == 2
    assert "GSTIN" in row.reason
