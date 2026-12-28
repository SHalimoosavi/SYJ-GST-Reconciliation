"""Browser adapter: call the shared Python pipeline and report writer."""
from dataclasses import asdict
import json
from core.pipeline import run_reconciliation
from config.constants import VERSION


def run(supplier_path, purchase_path, report_path, supplier_format="auto", recipient_gstin=None, period=None):
    result = run_reconciliation(
        supplier_path, purchase_path, report_path, overwrite=True,
        supplier_format=supplier_format, recipient_gstin=recipient_gstin, period=period,
    )
    rows = []
    for item in result.reconciliation_results:
        if not item.is_match:
            rows.append({"invoice": item.supplier.invoice_number, "gstin": item.supplier.gstin,
                         "status": item.status, "details": ", ".join(item.mismatches)})
    for label, invoices in (("Supplier only", result.matches.supplier_only),
                            ("Purchase only", result.matches.purchase_only)):
        for item in invoices:
            rows.append({"invoice": item.invoice_number, "gstin": item.gstin,
                         "status": label, "details": "No counterpart"})
    metadata = result.source_metadata
    return json.dumps({
        "version": VERSION, "statistics": asdict(result.statistics), "rows": rows,
        "rejected_rows": len(result.rejected_rows),
        "source_metadata": ({"recipient_gstin": metadata.recipient_gstin,
                             "return_period": metadata.return_period,
                             "verification": metadata.verification} if metadata else None),
    })
