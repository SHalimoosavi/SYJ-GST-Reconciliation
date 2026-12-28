# SYJ GST Invoice Reconciliation

An offline Python reconciliation tool in active development for comparing supplier and purchase workbooks. **Not production-ready or a substitute for tax review.** The GSTR-2B importer is **unverified with real files**; native GSTN import is not yet implemented.

## Install and test

Python 3.11 is the supported version.

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python samples/create_samples.py
python -m pytest -v
python main.py compare samples/supplier_sample.xlsx samples/purchase_sample.xlsx --output reports/sample.xlsx
```

The sample generator creates synthetic workbooks. Regenerate them before use; the checked-in binary samples may predate checksum validation. CI runs the test suite and publishes a synthetic report and coverage artifact. See [Actions](https://github.com/SHalimoosavi/SYJ-GST-Reconciliation/actions) for actual results.

## Input contract

The first worksheet is read by default, with headers on the first row. Required fields: GSTIN, invoice number, invoice date, taxable value, CGST, SGST, IGST, cess and total amount. Supply explicit zeroes for zero amounts; blank monetary cells are rejected. Dates use YYYY-MM-DD or Indian DD/MM/YYYY or DD-MM-YYYY. Slash dates are always day-first. GSTIN structure and checksum are checked.

Optional Document Type is INVOICE (default), CREDIT_NOTE or DEBIT_NOTE. Credit notes use non-positive signed amounts; invoices and debit notes use non-negative amounts. Totals must equal taxable value plus taxes within the configured tolerance. Other charges and alternative note conventions are not yet supported.

Matching uses GSTIN, invoice number and document type. Duplicate groups are excluded from automatic matching. Rejected import rows are recorded in the Rejected Rows report sheet with file, worksheet, row and reason. Blank rows are skipped. Review all exceptions and source records before making tax decisions.

## Limitations

Native GSTR-2B Excel/JSON, IMS, amendments and ITC eligibility workflows remain future work; the synthetic JSON adapter is not a GSTN-certified importer. No real GSTN files have been tested. Benchmark tooling exists but production capacity is not established. Match percentage describes matched pairs, not overall reconciliation completeness. A generated report includes timestamps and is not byte-for-byte deterministic.

Reports are never overwritten by default. Use `--overwrite` only when replacement is intended.

## License

MIT; see [LICENSE](LICENSE).
