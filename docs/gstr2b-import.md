# GSTR-2B import — unverified with real files

GSTN's public portal manual confirms that GSTR-2B document details can be downloaded in JSON or Excel format. GSTN's matching-tool guide displays document date, taxable value, total tax, the four tax heads and ITC availability. GSTN's GSTR-2B FAQ separately explains ITC Available and ITC Not Available. These public documents establish the business meaning of the imported values, but do not publish the complete developer JSON schema or the exact JSON property paths below. The exact envelope/property names must still be checked against the authenticated GSTN developer-portal schema and a genuine portal export before production validation.

## JSON fields and source traceability

| Imported property | Meaning used by this importer | Official GSTN source / qualification |
|---|---|---|
| `data.gstin` | Recipient GSTIN metadata | GSTN's GSTR-2B manual describes the taxpayer's statement and recipient context; this nested JSON path is not shown in the public manual. Exact path remains unverified against the developer schema. |
| `data.rtnprd` | Return period metadata (MMYYYY or YYYYMM accepted) | GSTN's GSTR-2B manual describes period-specific statement downloads; this nested JSON path is not shown in the public manual. Exact path remains unverified against the developer schema. |
| `dt` | Document date | GSTN Matching Offline Tool displays a Document date field. Public manual does not publish this JSON key name. |
| `val` | Document/invoice value | Required numeric document-value field in the importer contract. The public-facing matching-tool material does not expose the corresponding JSON key; validate against developer schema and real export. |
| `itms[].itm_det.txval` | Taxable value | GSTN Matching Offline Tool displays Taxable value. Exact nested key path is not in the public guide. |
| `itms[].itm_det.igst` | Integrated tax | GSTN return formats and GSTR-3B user guidance name Integrated tax. Exact JSON key/path is not in the public guide. |
| `itms[].itm_det.cgst` | Central tax | GSTN return formats and GSTR-3B user guidance name Central tax. Exact JSON key/path is not in the public guide. |
| `itms[].itm_det.sgst` | State/UT tax | GSTN return formats and GSTR-3B user guidance name State/UT tax. Exact JSON key/path is not in the public guide. |
| `itms[].itm_det.cess` | Cess | GSTN return formats and GSTR-3B user guidance name Cess. Exact JSON key/path is not in the public guide. |
| `itcavl` | ITC availability: `Y` maps to available; `N` maps to unavailable | GSTN Matching Offline Tool displays ITC Availability; GSTN FAQ explains the Available and Not Available categories. The public guide does not publish the JSON code mapping. |

Sources:
- [GSTN GSTR-2B Manual — JSON/Excel download and document details](https://tutorial.gst.gov.in/userguide/returns/Manual_gstr2b.htm)
- [GSTN GSTR-2B FAQ — ITC Available and ITC Not Available](https://tutorial.gst.gov.in/userguide/returns/FAQ_gstr2b.htm)
- [GSTN Matching Offline Tool — document date, taxable value, tax heads and ITC Availability](https://tutorial.gst.gov.in/downloads/matchingtool.pdf)
- [GSTN GSTR-3B user guidance — Integrated, Central, State/UT tax and Cess](https://tutorial.gst.gov.in/userguide/returns/Create_and_Submit_GSTR3B.htm)
- [GST Developer Portal](https://developer.gst.gov.in/) — authenticated developer documentation is required to confirm the precise JSON contract.

## Import and validation behaviour

The current JSON adapter supports B2B, B2BA, CDNR and CDNRA only. It reads `dt` and the item-level tax-head names above, while retaining the earlier `idt`, `iamt`, `camt`, `samt` and `csamt` aliases for compatibility. Recipient GSTIN and return period may be read from the top-level envelope or the `data` object. A row with a missing document value, taxable value or any tax head is rejected with a row-level reason; absent fields are never silently converted to zero. Explicit zero values are valid.

`itcavl=N` is retained as unavailable ITC and disclosed separately from estimated risk. Missing `itcavl` is labelled "not supplied by source"; the importer does not infer availability. IMS state and amendment provenance are also preserved. Non-empty JSON tables outside the supported subset fail closed.

## ITC exposure rule

- **Estimated ITC at risk** = the non-negative sum of positive tax exposure on unmatched GSTR-2B invoices not marked unavailable, plus absolute per-tax-head differences for mismatched matched invoice pairs. Credit notes and rows explicitly marked unavailable are excluded. The final value is clamped at zero and can never be negative.
- **Unavailable ITC** = the positive tax amount on source rows explicitly marked unavailable (`itcavl=N`).
- **Credit note exposure** = the absolute tax amount on credit-note documents, disclosed separately and not subtracted from or allowed to make the risk KPI negative.

These are reconciliation indicators, not statutory eligibility calculations. They do not account for every legal restriction, reversal, blocked-credit rule, cut-off or supplier filing condition.

**GSTR-2B support: unverified with real files.** No real GSTN export has been used for validation. Test fixtures are synthetic. In particular, exact JSON property paths and code values must be confirmed against the authenticated GSTN developer schema and genuine exports before production use. Review every import and consult a qualified GST practitioner before relying on ITC estimates.
