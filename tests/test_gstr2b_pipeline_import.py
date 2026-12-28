import json
from pathlib import Path
import pytest
from core.gstr2b_importer import load_gstr2b_json


def _payload():
    return {
        "gstin": "29ABCDE1234F1ZW", "rtnprd": "042026",
        "data": {"docdata": {"b2b": [
            {"ctin": "27AAPFU0939F1ZV", "trdnm": "Supplier",
             "inv": [{"inum": "INV-1", "idt": "01-04-2026", "val": 118,
                      "itms": [{"num": 1, "itm_det": {"txval": 100, "camt": 9, "samt": 9, "iamt": 0, "csamt": 0}},
                               ], "ims_status": "Accepted"}]}
        ]}}
    }


def test_gstr2b_json_maps_document_and_ims_status(tmp_path):
    path = tmp_path / "gstr2b.json"
    path.write_text(json.dumps(_payload()))
    result, metadata = load_gstr2b_json(path, expected_recipient_gstin="29ABCDE1234F1ZW", expected_period="042026")
    invoice = result.invoices[0]
    assert invoice.invoice_number == "INV-1"
    assert invoice.gstin == "27AAPFU0939F1ZV"
    assert invoice.ims_status == "Accepted"
    assert metadata.recipient_gstin == "29ABCDE1234F1ZW"
    assert metadata.return_period == "042026"
    assert metadata.verification == "unverified with real files"


def test_gstr2b_json_rejects_wrong_recipient_and_period(tmp_path):
    path = tmp_path / "gstr2b.json"
    path.write_text(json.dumps(_payload()))
    with pytest.raises(ValueError, match="Recipient GSTIN mismatch"):
        load_gstr2b_json(path, expected_recipient_gstin="27AAPFU0939F1ZV")
    with pytest.raises(ValueError, match="Return period mismatch"):
        load_gstr2b_json(path, expected_period="052026")


def test_gstr2b_json_fails_closed_on_unmapped_tables(tmp_path):
    payload = _payload()
    payload["data"]["docdata"]["impg"] = [{"docs": []}]
    path = tmp_path / "gstr2b.json"
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="Unsupported non-empty"):
        load_gstr2b_json(path)
