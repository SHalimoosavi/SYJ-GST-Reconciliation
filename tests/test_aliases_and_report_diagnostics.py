from config.aliases import normalize_header, is_supported_header, canonical_headers
from config.constants import VERSION
from core.pipeline import run_reconciliation
from openpyxl import load_workbook


def test_aliases():
    assert normalize_header(" Vendor GST No ") == "gstin"
    assert normalize_header("Bill Number") == "invoice_number"
    assert normalize_header("Unknown Field") == "unknown_field"
    assert is_supported_header("Bill Number")
    assert not is_supported_header("Unknown Field")
    assert "gstin" in canonical_headers()


def test_report_version_and_diagnostics(tmp_path):
    result = run_reconciliation("samples/supplier_sample.xlsx", "samples/purchase_sample.xlsx", tmp_path / "report.xlsx")
    book = load_workbook(result.report_path, read_only=True)
    try:
        dashboard = dict((r[0], r[1]) for r in book["Dashboard"].values if len(r) >= 2 and r[0])
        assert dashboard["Version"] == VERSION == "1.1.0"
        assert "Supplier coverage % (unique valid)" in dashboard
        assert "Purchase coverage % (unique valid)" in dashboard
        errors = list(book["Errors"].values)[2:]
        assert all(r[0] in ("Supplier duplicate", "Purchase duplicate", "Invoice mismatch") for r in errors)
    finally:
        book.close()
