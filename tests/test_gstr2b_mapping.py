import pytest
from core.gstr2b import inspect_gstr2b, map_synthetic_b2b


def test_synthetic_b2b_mapping():
    row = dict(invoice_number="A", invoice_date="2026-04-01", taxable_value=100,
               cgst=9, sgst=9, igst=0, cess=0, total_amount=118, itc="unknown")
    env = inspect_gstr2b({"data": {"b2b": [{"ctin": "29ABCDE1234F1ZW", "inv": [row]}]}})
    invoices = map_synthetic_b2b(env)
    assert len(invoices) == 1
    assert invoices[0].invoice_number == "A"
    assert env.documents[0]["raw"]["inv"][0]["itc"] == "unknown"


def test_unknown_tables_block_mapping():
    env = inspect_gstr2b({"data": {"cdnr": []}})
    with pytest.raises(ValueError, match="Unsupported"):
        map_synthetic_b2b(env)
