<div align="center">

# ❓ Frequently Asked Questions

### SYJ GST Invoice Reconciliation Tool

*Straight answers, no fluff — if your question isn't here, open an issue and it will be.*

</div>

---

## 📖 General

### What does this tool actually do?

It takes your Supplier and Purchase GST invoice workbooks, detects duplicates, validates every invoice, reconciles the ones that match, and hands you back a single professional, multi-sheet Excel report — the kind you can put directly in front of an auditor.

---

### Who is this built for?

- Chartered Accountants
- Tax Consultants
- Auditors
- Finance Teams
- Small Businesses
- Enterprises
- Software Developers integrating GST workflows into their own systems

If you've ever manually cross-checked two invoice spreadsheets in Excel, this tool was built for exactly that moment.

---

### Which file formats are supported?

**Currently supported:**
- `.xlsx`

**Planned:**
- `.csv`
- Database imports
- REST API integration

---

## 📥 Input Workbooks

### How many workbooks do I need?

Two — no more, no less:

- **Supplier Workbook**
- **Purchase Workbook**

---

### Which columns are required?

- GSTIN
- Invoice Number
- Invoice Date
- Taxable Value
- CGST
- SGST
- IGST
- CESS
- Total Amount

The loader also recognizes common header aliases, so you don't have to rename your existing columns to match exactly.

---

### Are column headers case-sensitive?

**No.** Headers are normalized automatically.

```
GSTIN
gstin
Gstin
```

All three are treated identically — the loader doesn't care how your accountant capitalized things.

---

## ✅ Validation

### What does the validator actually check?

- GSTIN format
- Required fields present
- Positive monetary values
- General invoice integrity

Invoices that fail are **excluded from reconciliation** — but never silently discarded.

---

### What happens to an invoice with errors?

It's skipped from reconciliation and listed in the **Validation Errors** worksheet of the final report, so you always know exactly which rows need attention and why.

---

## 🔁 Duplicate Detection

### How are duplicates identified?

Invoices are grouped by a composite business key:

```
GSTIN + Invoice Number
```

Any invoices sharing that key are flagged as duplicates — before they ever reach the matching stage, so they can't inflate your reconciliation statistics.

---

## 🔗 Reconciliation

### Which fields get compared?

- Invoice Date
- Taxable Value
- CGST
- SGST
- IGST
- CESS
- Total Amount

---

### How are monetary amounts compared — won't rounding cause false mismatches?

Amounts are normalized using `Decimal` (not floating point) and compared against a configurable tolerance:

```
Default tolerance: 0.01
```

That tolerance exists specifically to absorb harmless rounding differences without letting real mismatches slip through unnoticed.

---

## 📊 Reports

### What worksheets does the report contain?

- Dashboard
- Summary
- Reconciliation
- Supplier Only
- Purchase Only
- Duplicate Report
- Validation Errors

---

### Can I set a custom output path?

Yes:

```bash
python main.py supplier.xlsx purchase.xlsx \
    --output reports/April_Report.xlsx
```

---

## ⚡ Benchmarking

### Can this handle large datasets?

Yes. The benchmark suite is tested at:

- 100
- 1,000
- 10,000
- 50,000
- 100,000

Synthetic datasets at any of these sizes can be generated automatically — no need to source real data just to stress-test the pipeline.

---

### Where do benchmark results get saved?

| Format | Path |
|---|---|
| CSV | `benchmarks/results.csv` |
| JSON | `benchmarks/results.json` |

---

## 🧪 Testing

### How much of the codebase is tested?

**137 automated tests · ~90% code coverage.**

Run the full suite yourself:

```bash
pytest -v
```

---

### Is there Continuous Integration?

Yes. GitHub Actions runs automatically on every push and pull request:

- Syntax checking
- Dependency installation
- Full automated testing
- Coverage generation

---

## 🚀 Performance

### Will this hold up on enterprise-scale data?

Yes — the benchmark suite is validated up to **100,000 invoices**. Actual throughput will still depend on your available CPU, memory, and storage, but the pipeline itself is built to scale linearly, not fall over past a certain row count.

---

## 🛠️ Troubleshooting

### `ModuleNotFoundError` when running benchmarks

Run benchmark tools as Python **modules**, not as scripts:

```bash
# ✅ Correct
python -m benchmarks.run_all

# ❌ Will fail
python benchmarks/run_all.py
```

---

### "Workbook cannot be opened"

Check the usual suspects:

- The workbook isn't currently open in Excel (Excel locks the file)
- The file path is correct and points to a real file
- The file is a genuinely valid `.xlsx` — not a renamed `.csv` or `.xls`

---

### I'm seeing unexpected validation errors

Open the **Validation Errors** worksheet in the generated report — it names the exact rows and the exact reason each one failed. Start there before assuming it's a bug.

---

### Benchmarks are running slowly

Large datasets take longer, especially during Excel report generation, which is typically the heaviest stage.

**To speed things up:**
- Close unnecessary applications before benchmarking
- Use `--skip-generation` when you already have a dataset — no need to regenerate it every run
- Benchmark on consistent hardware if you're comparing results across releases

---

## 🗺️ Future Plans

- [ ] CSV import/export
- [ ] REST API
- [ ] Web dashboard
- [ ] Database support
- [ ] Docker deployment
- [ ] Cloud-native execution
- [ ] Parallel processing

---

<div align="center">

**Still stuck? Open a [GitHub Issue](https://github.com/SHalimoosavi/SYJ-GST-Reconciliation/issues) — real questions make this FAQ better for the next person.**

</div>
