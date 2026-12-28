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



def test_itc_risk_is_nonnegative_and_discloses_unavailable_and_credit_notes(tmp_path):
    from openpyxl import Workbook
    from core.pipeline import run_reconciliation

    payload = {
        "gstin": "29ABCDE1234F1ZW", "rtnprd": "042026",
        "data": {"docdata": {"b2b": [{"ctin": "27AAPFU0939F1ZV", "inv": [
            {"inum": "UNAVAILABLE", "dt": "01-04-2026", "val": 118, "itcavl": "N",
             "itms": [{"itm_det": {"txval": 100, "igst": 0, "cgst": 9, "sgst": 9, "cess": 0}}]},
            {"inum": "UNAVAILABLE-MATCHED", "dt": "01-04-2026", "val": 118, "itcavl": "N",
             "itms": [{"itm_det": {"txval": 100, "igst": 0, "cgst": 9, "sgst": 9, "cess": 0}}]}
        ]}], "cdnr": [{"ctin": "27AAPFU0939F1ZV", "nt": [
            {"nt_num": "CN-1", "nt_dt": "02-04-2026", "ntty": "C", "val": 118, "itcavl": "Y",
             "itms": [{"itm_det": {"txval": 100, "igst": 0, "cgst": 9, "sgst": 9, "cess": 0}}]}
        ]}]}}
    }
    supplier = tmp_path / "gstr2b.json"
    supplier.write_text(json.dumps(payload))
    purchase = tmp_path / "purchase.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["GSTIN", "Invoice No", "Invoice Date", "Taxable Value", "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    sheet.append(["27AAPFU0939F1ZV", "PUR-1", "03/04/2026", 50, 4.5, 4.5, 0, 0, 59])
    sheet.append(["27AAPFU0939F1ZV", "UNAVAILABLE-MATCHED", "01/04/2026", 100, 8, 8, 0, 0, 116])
    workbook.save(purchase)
    workbook.close()

    result = run_reconciliation(supplier, purchase, tmp_path / "report.xlsx", overwrite=True)
    assert result.statistics.estimated_itc_at_risk == 0
    assert result.statistics.estimated_itc_at_risk >= 0
    assert result.statistics.unavailable_itc == 36
    assert result.statistics.credit_note_exposure == 18
