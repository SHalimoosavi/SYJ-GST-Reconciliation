# GSTR-2B import — unverified with real files

GSTN publishes GSTR-2B downloads in Excel and JSON. Its official guidance describes B2B invoices, amendments, debit/credit notes, and other table families; IMS actions include No Action, Accepted, Rejected and Pending.

This implementation supports a narrow GSTN-shaped JSON subset (B2B, B2BA, CDNR and CDNRA) and multi-sheet Excel tabs with recognised document headers. It preserves a supplied IMS status and amendment provenance. It does not infer an IMS action when the source omits it. Non-empty JSON tables outside the supported subset fail closed rather than being silently ignored. Excel exports whose recipient/period metadata cannot be located cannot be checked against expected values and are rejected when those checks are requested.

CLI examples:

    python main.py compare gstr2b.json purchase.xlsx --recipient-gstin 29ABCDE1234F1ZW --period 042026
    python main.py compare gstr2b.xlsx purchase.xlsx --gstr2b-excel

Estimated ITC at risk is a reconciliation indicator only: (1) sum of IGST, CGST, SGST and cess on GSTR-2B-only records, plus (2) absolute per-tax-head differences for matched pairs flagged as mismatches. Purchase-register-only records are excluded. It is not a statutory eligibility determination and does not account for every legal restriction, reversal, blocked-credit rule, cut-off or supplier filing condition.

**GSTR-2B support: unverified with real files.** No real GSTN export has been used for validation. Test fixtures are synthetic. Review every import and consult a qualified GST practitioner before relying on ITC estimates.

References:
- https://tutorial.gst.gov.in/userguide/returns/Manual_gstr2b.htm
- https://tutorial.gst.gov.in/userguide/returns/Manual_IMS_Dashboard.htm
