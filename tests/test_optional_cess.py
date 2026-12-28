from core.header_validator import validate_headers
from core.loader import _create_invoice


def test_optional_cess_and_supplier_name():
    headers = ["gstin", "invoice number", "invoice date", "taxable value",
               "cgst", "sgst", "igst", "total amount", "supplier name"]
    result = validate_headers(headers)
    assert result.is_valid
    mapping = {k: v - 1 for k, v in result.normalized_headers.items()}
    row = ("29ABCDE1234F1ZW", "INV001", "2026-04-01", 100, 9, 9, 0, 118, "Acme")
    invoice = _create_invoice(row, mapping)
    assert invoice.cess == 0
    assert invoice.supplier_name == "Acme"
