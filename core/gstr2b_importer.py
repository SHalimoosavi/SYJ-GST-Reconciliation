"""GSTR-2B document importer; support remains unverified with real GSTN files."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from models.invoice import Invoice
from models.load_result import LoadResult, RejectedRow
from utils.dates import parse_invoice_date
from utils.gst import ensure_valid_gstin
from utils.numbers import normalize_amount


@dataclass(frozen=True, slots=True)
class GSTR2BMetadata:
    recipient_gstin: str = ""
    return_period: str = ""
    verification: str = "unverified with real files"


def _period(value: object) -> str:
    text = str(value or "").strip().replace("-", "").replace("/", "")
    if re.fullmatch(r"(0[1-9]|1[0-2])\d{4}", text):
        return text
    if re.fullmatch(r"\d{4}(0[1-9]|1[0-2])", text):
        return text[4:] + text[:4]
    raise ValueError(f"Invalid GSTR-2B return period: {value!r}; expected MMYYYY or YYYYMM")


def _check_metadata(recipient: str, period: str, expected_gstin: str | None,
                    expected_period: str | None) -> GSTR2BMetadata:
    normalized_gstin = ensure_valid_gstin(recipient) if recipient else ""
    normalized_period = _period(period) if period else ""
    if expected_gstin:
        expected = ensure_valid_gstin(expected_gstin)
        if not normalized_gstin:
            raise ValueError("GSTR-2B recipient GSTIN is missing; cannot verify requested recipient.")
        if normalized_gstin != expected:
            raise ValueError(f"Recipient GSTIN mismatch: file has {normalized_gstin}, expected {expected}.")
    if expected_period:
        expected = _period(expected_period)
        if not normalized_period:
            raise ValueError("GSTR-2B return period is missing; cannot verify requested period.")
        if normalized_period != expected:
            raise ValueError(f"Return period mismatch: file has {normalized_period}, expected {expected}.")
    return GSTR2BMetadata(normalized_gstin, normalized_period)


def _decimal(value: object) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    return normalize_amount(value)


def _required_decimal(value: object, field: str) -> Decimal:
    if value is None or value == "":
        raise ValueError(f"required value field '{field}' is missing")
    try:
        return normalize_amount(value)
    except Exception as exc:
        raise ValueError(f"invalid numeric value for required field '{field}': {value!r}") from exc


def _first_present(mapping: dict, *keys: str):
    for key in keys:
        if key in mapping and mapping[key] is not None and mapping[key] != "":
            return mapping[key]
    return None


def _taxes(document: dict) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal]:
    """Read each tax head explicitly; absent fields are not treated as zero."""
    totals = {key: Decimal("0") for key in ("txval", "cgst", "sgst", "igst", "cess")}
    items = document.get("itms")
    if isinstance(items, list) and items:
        for item_index, item in enumerate(items, 1):
            detail = item.get("itm_det", item) if isinstance(item, dict) else {}
            if not isinstance(detail, dict):
                raise ValueError(f"item {item_index} tax detail is invalid")
            aliases = {
                "txval": ("txval",),
                "cgst": ("cgst", "camt"),
                "sgst": ("sgst", "samt"),
                "igst": ("igst", "iamt"),
                "cess": ("cess", "csamt"),
            }
            for field, keys in aliases.items():
                value = _first_present(detail, *keys)
                totals[field] += _required_decimal(value, field)
    else:
        aliases = {
            "txval": ("txval",),
            "cgst": ("cgst", "camt"),
            "sgst": ("sgst", "samt"),
            "igst": ("igst", "iamt"),
            "cess": ("cess", "csamt"),
        }
        for field, keys in aliases.items():
            totals[field] = _required_decimal(_first_present(document, *keys), field)
    return totals["txval"], totals["cgst"], totals["sgst"], totals["igst"], totals["cess"]


def _itc_availability(document: dict) -> str:
    raw = str(document.get("itcavl") or "").strip().upper()
    if raw == "Y":
        return "available"
    if raw == "N":
        return "unavailable"
    return "not supplied by source"


def _invoice(supplier: dict, document: dict, table: str, note: bool = False) -> Invoice:
    if not isinstance(document, dict):
        raise ValueError(f"{table}: document row is not an object")
    gstin = ensure_valid_gstin(supplier.get("ctin") or supplier.get("gstin"))
    number = _first_present(document, "inum", "nt_num", "ntnum", "invoice_number")
    date_value = _first_present(document, "dt", "idt", "nt_dt", "ntdt", "invoice_date")
    if not number or not date_value:
        raise ValueError(f"{table}: document number/date missing")
    taxable, cgst, sgst, igst, cess = _taxes(document)
    total_amount = _required_decimal(document.get("val"), "val")
    doc_kind = "INVOICE"
    sign = Decimal("1")
    if note:
        note_type = str(document.get("ntty") or "C").strip().upper()
        doc_kind = "CREDIT_NOTE" if note_type.startswith("C") else "DEBIT_NOTE"
        if doc_kind == "CREDIT_NOTE":
            sign = Decimal("-1")
    ims = (document.get("ims_status") or document.get("imsSt") or
           document.get("status") or document.get("action") or "Not supplied by source")
    original_number = document.get("oinum") or document.get("ont_num") or ""
    original_date = document.get("oidt") or document.get("ont_dt") or ""
    return Invoice(
        gstin=gstin,
        supplier_name=str(supplier.get("trdnm") or supplier.get("supplier_name") or ""),
        invoice_number=str(number).strip(),
        invoice_date=parse_invoice_date(date_value),
        taxable_value=taxable * sign,
        cgst=cgst * sign, sgst=sgst * sign, igst=igst * sign, cess=cess * sign,
        total_amount=total_amount * sign,
        document_type=doc_kind,
        source=f"GSTR-2B:{table}",
        ims_status=str(ims),
        itc_availability=_itc_availability(document),
        original_invoice_number=str(original_number),
        original_invoice_date=str(original_date),
        amendment_table=table if table in {"b2ba", "cdnra"} else "",
    )


def load_gstr2b_json(path: str | Path, *, expected_recipient_gstin: str | None = None,
                     expected_period: str | None = None) -> tuple[LoadResult, GSTR2BMetadata]:
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        raise ValueError(f"Unable to read GSTR-2B JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("GSTR-2B JSON root must be an object")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("GSTR-2B JSON is missing its data object")
    metadata = _check_metadata(
        payload.get("gstin") or data.get("gstin") or payload.get("recipient_gstin") or "",
        payload.get("rtnprd") or data.get("rtnprd") or payload.get("fp") or data.get("fp") or payload.get("period") or data.get("period") or "",
        expected_recipient_gstin, expected_period,
    )
    tables = data.get("docdata") if isinstance(data.get("docdata"), dict) else data
    supported = {"b2b": (False, "inv"), "b2ba": (False, "inv"),
                  "cdnr": (True, "nt"), "cdnra": (True, "nt")}
    result = LoadResult()
    pending_amendments: list[Invoice] = []
    for table, rows in tables.items():
        if table in {"gstin", "rtnprd", "fp", "period"}:
            continue
        if not isinstance(rows, list):
            if rows in (None, {}, ""):
                continue
            raise ValueError(f"Unsupported GSTR-2B table shape: {table}")
        if not rows:
            continue
        if table not in supported:
            raise ValueError(f"Unsupported non-empty GSTR-2B table '{table}'; refusing to silently omit documents.")
        is_note, document_key = supported[table]
        for supplier in rows:
            if not isinstance(supplier, dict):
                raise ValueError(f"Invalid supplier group in {table}")
            docs = supplier.get(document_key) or []
            if not isinstance(docs, list):
                raise ValueError(f"Invalid document list in {table}")
            for document in docs:
                try:
                    invoice = _invoice(supplier, document, table, is_note)
                    result.invoices.append(invoice)
                    if table in {"b2ba", "cdnra"}:
                        pending_amendments.append(invoice)
                    result.loaded_rows += 1
                    result.total_rows += 1
                except Exception as exc:
                    result.total_rows += 1
                    result.skipped_rows += 1
                    result.rejected_rows.append(RejectedRow(str(source), table, result.total_rows, str(exc)))
    for amendment in pending_amendments:
        if amendment.original_invoice_number:
            result.invoices = [item for item in result.invoices if not (
                item is not amendment and item.gstin == amendment.gstin
                and item.document_type == amendment.document_type
                and item.invoice_number.upper() == amendment.original_invoice_number.upper()
            )]
    if not result.invoices:
        raise ValueError("No supported GSTR-2B documents were imported.")
    return result, metadata


_EXCEL_ALIASES = {
    "gstin of supplier": "gstin", "gstin": "gstin", "supplier gstin": "gstin",
    "invoice number": "invoice_number", "invoice no": "invoice_number",
    "document number": "invoice_number", "note number": "invoice_number",
    "invoice date": "invoice_date", "document date": "invoice_date", "note date": "invoice_date",
    "taxable value": "taxable_value", "total taxable value": "taxable_value",
    "central tax": "cgst", "central tax amount": "cgst", "cgst": "cgst",
    "state/ut tax": "sgst", "state tax": "sgst", "sgst": "sgst",
    "integrated tax": "igst", "igst": "igst", "cess": "cess",
    "invoice value": "total_amount", "document value": "total_amount",
    "total amount": "total_amount", "ims status": "ims_status",
    "status": "ims_status", "original invoice number": "original_invoice_number",
    "original invoice date": "original_invoice_date", "document type": "document_type",
    "itc availability": "itc_availability", "itcavl": "itc_availability",
}


def load_gstr2b_excel(path: str | Path, *, expected_recipient_gstin: str | None = None,
                      expected_period: str | None = None) -> tuple[LoadResult, GSTR2BMetadata]:
    source = Path(path)
    book = load_workbook(source, data_only=True, read_only=True)
    result = LoadResult()
    try:
        for ws in book.worksheets:
            header_row = None
            mapping = {}
            for row_no, row in enumerate(ws.iter_rows(min_row=1, max_row=min(ws.max_row, 25), values_only=True), 1):
                normalized = {str(v).strip().lower(): i for i, v in enumerate(row) if v is not None}
                candidate = {key: _EXCEL_ALIASES[key] for key in normalized if key in _EXCEL_ALIASES}
                if {"gstin", "invoice_number", "invoice_date", "taxable_value", "cgst", "sgst", "igst", "cess", "total_amount"}.issubset(set(candidate.values())):
                    header_row, mapping = row_no, {canonical: normalized[raw] for raw, canonical in candidate.items()}
                    break
            if header_row is None:
                continue
            for row_no, row in enumerate(ws.iter_rows(min_row=header_row + 1, values_only=True), header_row + 1):
                if not row or all(value is None for value in row):
                    continue
                result.total_rows += 1
                try:
                    get = lambda key, default=None: row[mapping[key]] if key in mapping and mapping[key] < len(row) else default
                    required = ("gstin", "invoice_number", "invoice_date", "taxable_value", "cgst", "sgst", "igst", "cess", "total_amount")
                    missing = [key for key in required if get(key) is None or get(key) == ""]
                    if missing:
                        raise ValueError("required fields missing: " + ", ".join(missing))
                    kind = str(get("document_type", "INVOICE") or "INVOICE").upper()
                    raw_itc = str(get("itc_availability", "") or "").strip().upper()
                    itc_availability = {"Y": "available", "N": "unavailable"}.get(
                        raw_itc, raw_itc.lower() or "not supplied by source"
                    )
                    invoice = Invoice(
                        gstin=ensure_valid_gstin(get("gstin")),
                        invoice_number=str(get("invoice_number")).strip(),
                        invoice_date=parse_invoice_date(get("invoice_date")),
                        taxable_value=_required_decimal(get("taxable_value"), "taxable_value"),
                        cgst=_required_decimal(get("cgst"), "cgst"),
                        sgst=_required_decimal(get("sgst"), "sgst"),
                        igst=_required_decimal(get("igst"), "igst"),
                        cess=_required_decimal(get("cess"), "cess"),
                        total_amount=_required_decimal(get("total_amount"), "total_amount"),
                        document_type=kind,
                        source=f"GSTR-2B:{ws.title}",
                        ims_status=str(get("ims_status", "Not supplied by source") or "Not supplied by source"),
                        itc_availability=itc_availability,
                        original_invoice_number=str(get("original_invoice_number", "") or ""),
                        original_invoice_date=str(get("original_invoice_date", "") or ""),
                        amendment_table=ws.title if "amend" in ws.title.lower() else "",
                    )
                    result.invoices.append(invoice)
                    result.loaded_rows += 1
                except Exception as exc:
                    result.skipped_rows += 1
                    result.rejected_rows.append(RejectedRow(str(source), ws.title, row_no, str(exc)))
    finally:
        pass
    if not result.invoices:
        raise ValueError("No GSTR-2B document table with recognised headers was found in the Excel workbook.")
    recipient = ""
    return_period = ""
    recipient_labels = {"gstin of recipient", "recipient gstin", "gstin of taxpayer"}
    period_labels = {"return period", "tax period", "gstr-2b period"}
    for meta_ws in book.worksheets:
        for meta_row in meta_ws.iter_rows(min_row=1, max_row=min(meta_ws.max_row, 30), values_only=True):
            for index, value in enumerate(meta_row):
                if not isinstance(value, str):
                    continue
                label = value.strip().lower().rstrip(":")
                next_value = meta_row[index + 1] if index + 1 < len(meta_row) else None
                if label in recipient_labels and next_value:
                    recipient = str(next_value).strip()
                if label in period_labels and next_value:
                    return_period = str(next_value).strip()
    metadata = _check_metadata(recipient, return_period, expected_recipient_gstin, expected_period)
    amendments = [item for item in result.invoices if item.original_invoice_number]
    for amendment in amendments:
        result.invoices = [item for item in result.invoices if not (
            item is not amendment and item.gstin == amendment.gstin
            and item.document_type == amendment.document_type
            and item.invoice_number.upper() == amendment.original_invoice_number.upper()
        )]
    book.close()
    return result, metadata
