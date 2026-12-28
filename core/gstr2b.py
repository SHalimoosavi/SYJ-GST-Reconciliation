"""Experimental GSTR-2B import adapter; unverified with real files.

The JSON mapping is a synthetic contract, not a certified GSTN schema.
Unsupported tables must be reviewed rather than silently discarded.
"""
from dataclasses import dataclass, field


@dataclass
class ImportEnvelope:
    documents: list[dict] = field(default_factory=list)
    unsupported_tables: list[str] = field(default_factory=list)
    source: str = "synthetic"
    verification: str = "unverified with real files"


def inspect_gstr2b(payload: dict) -> ImportEnvelope:
    """Inventory tables without guessing document fields or ITC eligibility."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("Expected a data object")
    result = ImportEnvelope()
    for table, rows in data.items():
        if not isinstance(rows, list):
            raise ValueError(f"Expected list for table {table}")
        if table != "b2b":
            result.unsupported_tables.append(table)
            continue
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Expected supplier object")
            result.documents.append({"table": table, "raw": row})
    return result


def map_synthetic_b2b(envelope: ImportEnvelope):
    """Map our synthetic fixture contract only; not a GSTN schema adapter.

    Each supplier has ctin and inv; each invoice has invoice_number,
    invoice_date, taxable_value, cgst, sgst, igst, cess, total_amount.
    ITC status is retained in the raw envelope, never inferred here.
    """
    from utils.gst import ensure_valid_gstin
    from utils.dates import parse_invoice_date
    from utils.numbers import normalize_amount, amounts_equal
    from models.invoice import Invoice

    if envelope.unsupported_tables:
        raise ValueError("Unsupported tables require review")
    result = []
    for item in envelope.documents:
        supplier = item["raw"]
        gstin = ensure_valid_gstin(supplier["ctin"])
        invoices = supplier["inv"]
        if not isinstance(invoices, list):
            raise ValueError("Expected synthetic invoice list")
        for row in invoices:
            fields = ("taxable_value", "cgst", "sgst", "igst", "cess", "total_amount")
            if any(row.get(k) is None or row.get(k) == "" for k in fields):
                raise ValueError("Missing synthetic monetary field")
            number = str(row["invoice_number"]).strip()
            if not number:
                raise ValueError("Missing invoice number")
            invoice = Invoice(gstin=gstin, invoice_number=number,
                              invoice_date=parse_invoice_date(row["invoice_date"]),
                              **{k: normalize_amount(row[k]) for k in fields})
            if not amounts_equal(invoice.total_amount, invoice.expected_total()):
                raise ValueError("Synthetic invoice total mismatch")
            result.append(invoice)
    return result
