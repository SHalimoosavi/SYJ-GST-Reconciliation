import json
from decimal import Decimal

import pytest

from core.gstr2b_importer import load_gstr2b_json


GSTIN = "29ABCDE1234F1ZW"
SUPPLIER = "27AAPFU0939F1ZV"


def _write(tmp_path, document, *, envelope=None):
    data = {
        "docdata": {
            "b2b": [{"ctin": SUPPLIER, "inv": [document]}],
        }
    }
    payload = {"data": data}
    if envelope:
        payload.update(envelope)
    path = tmp_path / "gstn.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _doc(**overrides):
    detail = {
        "txval": 100,
        "igst": 0,
        "cgst": 9,
        "sgst": 9,
        "cess": 0,
    }
    document = {
        "inum": "INV-1",
        "dt": "01-04-2026",
        "val": 118,
        "itms": [{"num": 1, "itm_det": detail}],
        "itcavl": "Y",
    }
    document.update(overrides)
    return document


def test_gstn_nested_metadata_dt_and_tax_head_names(tmp_path):
    path = _write(
        tmp_path,
        _doc(),
        envelope={"data": {"gstin": GSTIN, "rtnprd": "042026", "docdata": {
            "b2b": [{"ctin": SUPPLIER, "inv": [_doc()]}]
        }}},
    )
    result, metadata = load_gstr2b_json(
        path, expected_recipient_gstin=GSTIN, expected_period="042026"
    )
    invoice = result.invoices[0]
    assert invoice.invoice_date.isoformat() == "2026-04-01"
    assert (invoice.igst, invoice.cgst, invoice.sgst, invoice.cess) == (
        Decimal("0"), Decimal("9"), Decimal("9"), Decimal("0")
    )
    assert metadata.recipient_gstin == GSTIN
    assert metadata.return_period == "042026"


def test_itcavl_no_is_preserved_as_unavailable(tmp_path):
    path = _write(tmp_path, _doc(itcavl="N"), envelope={"gstin": GSTIN, "rtnprd": "042026"})
    result, _ = load_gstr2b_json(path)
    assert result.invoices[0].itc_availability == "unavailable"


@pytest.mark.parametrize("missing", ["val", "txval", "igst", "cgst", "sgst", "cess"])
def test_missing_mandatory_value_or_tax_rejects_row(tmp_path, missing):
    document = _doc()
    if missing == "val":
        document.pop("val")
    elif missing == "txval":
        document["itms"][0]["itm_det"].pop("txval")
    else:
        document["itms"][0]["itm_det"].pop(missing)
    path = _write(tmp_path, document, envelope={"gstin": GSTIN, "rtnprd": "042026"})
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["data"]["docdata"]["b2b"][0]["inv"].append(_doc(inum="VALID-SIBLING"))
    path.write_text(json.dumps(payload), encoding="utf-8")
    result, _ = load_gstr2b_json(path)
    assert result.loaded_rows == 1
    assert result.skipped_rows == 1
    assert result.rejected_rows
    assert "missing" in result.rejected_rows[0].reason.lower()


def test_unavailable_itc_is_not_counted_as_available(tmp_path):
    available = _doc(inum="AVAILABLE", itcavl="Y")
    unavailable = _doc(inum="UNAVAILABLE", itcavl="N")
    path = tmp_path / "itc.json"
    path.write_text(json.dumps({
        "gstin": GSTIN, "rtnprd": "042026",
        "data": {"docdata": {"b2b": [{"ctin": SUPPLIER, "inv": [available, unavailable]}]}}
    }), encoding="utf-8")
    result, _ = load_gstr2b_json(path)
    assert [item.itc_availability for item in result.invoices] == ["available", "unavailable"]
