from openpyxl import load_workbook
from core.pipeline import run_reconciliation


def test_user_strings_are_text_in_every_report_sheet(tmp_path):
    from samples.create_samples import create_workbook, SUPPLIER_ROWS, PURCHASE_ROWS
    supplier_rows = [list(row) for row in SUPPLIER_ROWS]
    supplier_rows[1][1] = "=1+1"
    supplier = tmp_path / "supplier.xlsx"
    purchase = tmp_path / "purchase.xlsx"
    # Use the same canonical workbook headers as the supported CLI samples.
    from samples.create_samples import HEADERS
    from openpyxl import Workbook
    for path, rows in ((supplier, supplier_rows), (purchase, PURCHASE_ROWS)):
        wb = Workbook()
        ws = wb.active
        ws.title = "Invoices"
        ws.append(HEADERS)
        for row in rows:
            ws.append(row)
        if path == supplier:
            # Preserve an adversarial literal string in the source workbook.
            ws["B3"].data_type = "s"
        wb.save(path)
        wb.close()

    report = tmp_path / "report.xlsx"
    run_reconciliation(supplier, purchase, report)
    wb = load_workbook(report, data_only=False)
    try:
        assert "Supplier Only" in wb.sheetnames
        cell = wb["Supplier Only"]["A3"]
        assert cell.value == "=1+1"
        assert cell.data_type == "s"
        # No worksheet may contain a formula cell originating from any
        # string value, including diagnostics, duplicate and summary sheets.
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    assert cell.data_type != "f", f"Unexpected formula at {ws.title}!{cell.coordinate}"
    finally:
        wb.close()
