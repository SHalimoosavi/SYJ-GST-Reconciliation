import pytest
from openpyxl import Workbook
from core.loader import load_workbook
from core.matcher import match_invoices
from models.invoice import Invoice


@pytest.mark.parametrize("kind,sign,expected", [
    ("CREDIT_NOTE", -1, 1), ("CREDIT_NOTE", 1, 0),
    ("DEBIT_NOTE", 1, 1), ("DEBIT_NOTE", -1, 0),
])
def test_signed_note_import(tmp_path, kind, sign, expected):
    book = Workbook()
    sheet = book.active
    sheet.append(["GSTIN", "Invoice Number", "Invoice Date", "Taxable Value",
                  "CGST", "SGST", "IGST", "CESS", "Total Amount", "Document Type"])
    sheet.append(["29ABCDE1234F1ZW", "N1", "2026-04-01", 100*sign, 9*sign, 9*sign, 0, 0, 118*sign, kind])
    path = tmp_path / "notes.xlsx"
    book.save(path)
    book.close()
    result = load_workbook(path)
    assert result.loaded_rows == expected


def test_note_does_not_match_invoice():
    a = Invoice(gstin="29ABCDE1234F1ZW", invoice_number="N1")
    b = Invoice(gstin=a.gstin, invoice_number="N1", document_type="CREDIT_NOTE")
    result = match_invoices([a], [b])
    assert not result.matched
    assert result.supplier_only == [a]
    assert result.purchase_only == [b]
