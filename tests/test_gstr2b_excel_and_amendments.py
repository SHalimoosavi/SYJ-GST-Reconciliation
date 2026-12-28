import json
from openpyxl import Workbook
import pytest

from core.gstr2b_importer import load_gstr2b_excel, load_gstr2b_json


def _excel_row(ws, invoice_number, original=""):
    ws.append(["GSTIN of supplier", "Invoice number", "Invoice date", "Taxable value",
               "Central tax", "State/UT tax", "Integrated tax", "Cess", "Invoice value",
               "IMS Status", "Original invoice number"])
    ws.append(["27AAPFU0939F1ZV", invoice_number, "01/04/2026", 100, 9, 9, 0, 0, 118,
               "Accepted", original])


def test_gstr2b_excel_metadata_and_amendment(tmp_path):
    path = tmp_path / "gstr2b.xlsx"
    book = Workbook()
    summary = book.active
    summary.title = "Summary"
    summary.append(["GSTIN of Recipient", "29ABCDE1234F1ZW"])
    summary.append(["Return Period", "042026"])
    _excel_row(book.create_sheet("B2B"), "ORIGINAL")
    _excel_row(book.create_sheet("B2BA Amendment"), "AMENDED", "ORIGINAL")
    book.save(path)
    book.close()

    result, metadata = load_gstr2b_excel(
        path, expected_recipient_gstin="29ABCDE1234F1ZW", expected_period="042026"
    )
    assert [item.invoice_number for item in result.invoices] == ["AMENDED"]
    assert result.invoices[0].ims_status == "Accepted"
    assert result.invoices[0].original_invoice_number == "ORIGINAL"
    assert result.invoices[0].amendment_table == "B2BA Amendment"
    assert metadata.recipient_gstin == "29ABCDE1234F1ZW"
    assert metadata.return_period == "042026"


def test_gstr2b_excel_rejects_metadata_mismatch(tmp_path):
    path = tmp_path / "gstr2b.xlsx"
    book = Workbook()
    summary = book.active
    summary.append(["GSTIN of Recipient", "29ABCDE1234F1ZW"])
    summary.append(["Return Period", "042026"])
    _excel_row(book.create_sheet("B2B"), "INV-1")
    book.save(path)
    book.close()
    with pytest.raises(ValueError, match="Recipient GSTIN mismatch"):
        load_gstr2b_excel(path, expected_recipient_gstin="27AAPFU0939F1ZV")
    with pytest.raises(ValueError, match="Return period mismatch"):
        load_gstr2b_excel(path, expected_period="052026")


def test_gstr2b_json_amendment_replaces_original(tmp_path):
    payload = {
        "gstin": "29ABCDE1234F1ZW", "rtnprd": "042026",
        "data": {"docdata": {
            "b2b": [{"ctin": "27AAPFU0939F1ZV", "inv": [
                {"inum": "OLD", "idt": "01-04-2026", "val": 118,
                 "itms": [{"itm_det": {"txval": 100, "camt": 9, "samt": 9, "iamt": 0, "csamt": 0}}]}
            ]}],
            "b2ba": [{"ctin": "27AAPFU0939F1ZV", "inv": [
                {"inum": "NEW", "idt": "02-04-2026", "oinum": "OLD", "oidt": "01-04-2026",
                 "val": 118, "ims_status": "Accepted",
                 "itms": [{"itm_det": {"txval": 100, "camt": 9, "samt": 9, "iamt": 0, "csamt": 0}}]}
            ]}]
        }}
    }
    path = tmp_path / "amended.json"
    path.write_text(json.dumps(payload))
    result, _ = load_gstr2b_json(path)
    assert [item.invoice_number for item in result.invoices] == ["NEW"]
    assert result.invoices[0].original_invoice_number == "OLD"
    assert result.invoices[0].amendment_table == "b2ba"
    assert result.invoices[0].ims_status == "Accepted"


def test_gstr2b_json_credit_note_is_negative(tmp_path):
    payload = {
        "gstin": "29ABCDE1234F1ZW", "rtnprd": "042026",
        "data": {"docdata": {"cdnr": [{"ctin": "27AAPFU0939F1ZV", "nt": [
            {"nt_num": "CN-1", "nt_dt": "03-04-2026", "ntty": "C", "val": 118,
             "ims_status": "Rejected",
             "itms": [{"itm_det": {"txval": 100, "camt": 9, "samt": 9, "iamt": 0, "csamt": 0}}]}
        ]}]}}
    }
    path = tmp_path / "credit.json"
    path.write_text(json.dumps(payload))
    result, _ = load_gstr2b_json(path)
    invoice = result.invoices[0]
    assert invoice.document_type == "CREDIT_NOTE"
    assert invoice.taxable_value == -100
    assert invoice.total_amount == -118
    assert invoice.ims_status == "Rejected"
