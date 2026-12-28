from openpyxl import Workbook, load_workbook
from core.pipeline import run_reconciliation


def test_report_contains_rejected_row(tmp_path):
    path = tmp_path / "input.xlsx"
    book = Workbook()
    sheet = book.active
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["29ABCDE1234F1Z5", "A", "2026-04-01", 100, 9, 9, 0, 0, 118])
    book.save(path)
    book.close()
    result = run_reconciliation(path, path, tmp_path / "report.xlsx")
    assert len(result.rejected_rows) == 2
    report = load_workbook(result.report_path)
    try:
        rows = list(report["Rejected Rows"].values)
        assert rows[0] == ("File", "Worksheet", "Row", "Reason")
        assert rows[1][0] == str(path.resolve())
        assert rows[1][2] == 2
        assert "GSTIN" in rows[1][3]
    finally:
        report.close()
