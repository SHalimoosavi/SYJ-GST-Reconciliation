import pytest
from core.exceptions import DuplicateInvoiceError
from core.matcher import match_invoices
from models.invoice import Invoice


def test_duplicate_keys_not_silently_overwritten():
    invoice = Invoice(gstin="29ABCDE1234F1ZW", invoice_number="A")
    with pytest.raises(DuplicateInvoiceError):
        match_invoices([invoice, invoice], [])
