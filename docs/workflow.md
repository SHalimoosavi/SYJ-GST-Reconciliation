<div align="center">

# 🔄 Processing Workflow

### SYJ GST Invoice Reconciliation Tool

*A deterministic, stage-by-stage walkthrough of how two workbooks become one trustworthy report*

</div>

---

## Overview

Every reconciliation run — whether it's 100 invoices or 100,000 — passes through the **same eight stages, in the same order, every time**. That determinism is deliberate: run the same two workbooks through the pipeline twice, and you get byte-for-byte the same result. No hidden state, no order-of-operations surprises, no "it depends."

This document walks through what actually happens to your data, stage by stage, from raw Excel rows to a finished audit-ready report.

---

## Complete Processing Pipeline

```
        Supplier Workbook          Purchase Workbook
                │                         │
                └────────────┬────────────┘
                             ▼
        ┌────────────────────────────────────────┐
        │  1. Workbook Loading                    │
        ├────────────────────────────────────────┤
        │  2. Data Cleaning                       │
        ├────────────────────────────────────────┤
        │  3. Invoice Validation                  │
        ├────────────────────────────────────────┤
        │  4. Duplicate Detection                 │
        ├────────────────────────────────────────┤
        │  5. Invoice Matching                    │
        ├────────────────────────────────────────┤
        │  6. Reconciliation                      │
        ├────────────────────────────────────────┤
        │  7. Statistics                          │
        ├────────────────────────────────────────┤
        │  8. Excel Report Generation             │
        └────────────────────────────────────────┘
                             │
                             ▼
                       Final Report
```

---

## Stage 1 — Workbook Loading

**Module:** `core/loader.py`

This is where raw Excel files become structured data the pipeline can actually work with.

**Responsibilities:**
- Open the Excel workbook
- Read the relevant worksheet
- Validate that expected headers are present
- Convert each row into a typed `Invoice` object
- Record any rows that had to be skipped, and why

**Output:** `LoadResult`

> If a workbook is malformed or a header is missing, the pipeline finds out here — before any downstream stage wastes time processing bad input.

---

## Stage 2 — Data Cleaning

**Module:** `core/cleaner.py`

Real invoice data is never as tidy as it should be. This stage makes it consistent.

**Cleaning operations:**
- Trim stray whitespace
- Normalize GSTIN formatting
- Normalize invoice number formatting
- Strip control characters
- Standardize general formatting

**Output:** Clean `Invoice` objects

---

## Stage 3 — Validation

**Module:** `core/validator.py`

Before two invoices are ever compared to each other, each one is checked on its own merits.

**Validation checks:**
- GSTIN format
- Invoice number present
- Positive taxable value
- Positive total amount
- All required fields present

Invoices that fail validation are **excluded from reconciliation** — but not discarded. They're captured and surfaced in the final report's **Validation Errors** sheet, so nothing disappears silently.

---

## Stage 4 — Duplicate Detection

**Module:** `core/duplicates.py`

**Duplicate key:**
```
GSTIN + Invoice Number
```

**Produces:**
- Duplicate groups
- Unique invoices

Duplicates are caught *before* matching — a repeated invoice that slipped through would otherwise inflate match counts and distort your statistics.

---

## Stage 5 — Invoice Matching

**Module:** `core/matcher.py`

Supplier and Purchase invoices are matched against each other using the same GSTIN + Invoice Number key.

**Produces:**
- **Matched invoices** — exist in both workbooks
- **Supplier-only invoices** — no counterpart in Purchase data
- **Purchase-only invoices** — no counterpart in Supplier data

---

## Stage 6 — Reconciliation

**Module:** `core/reconciler.py`

Every matched pair is compared field-by-field:

- Invoice Date
- Taxable Value
- CGST
- SGST
- IGST
- CESS
- Total Amount

Each matched invoice is tagged **MATCH** or **MISMATCH** — and every mismatch is recorded with the exact field, expected value, and actual value, not just a flag.

---

## Stage 7 — Statistics

**Module:** `core/calculator.py`

The reconciliation results are rolled up into run-level metrics:

- Total supplier invoices
- Total purchase invoices
- Matched invoices
- Perfect matches
- Mismatches
- Supplier-only count
- Purchase-only count
- Match percentage
- Mismatch percentage

---

## Stage 8 — Report Generation

**Module:** `core/exporter.py`

Everything the pipeline has produced is assembled into one workbook:

- Dashboard
- Summary
- Reconciliation
- Supplier Only
- Purchase Only
- Duplicate Report
- Validation Errors

**Default output:**
```
reports/Mismatch_Report.xlsx
```

Or any custom path supplied via `--output`.

---

## Error Handling

Errors are handled **at every stage**, not just caught at the end and dumped as a stack trace.

| Scenario | Handled At |
|---|---|
| Missing workbook | Stage 1 — Loading |
| Invalid worksheet | Stage 1 — Loading |
| Invalid headers | Stage 1 — Loading |
| Invalid GSTIN | Stage 3 — Validation |
| Invalid monetary values | Stage 3 — Validation |
| Duplicate invoices | Stage 4 — Duplicate Detection |

**Guiding rule:** the pipeline keeps running wherever it safely can, and records every issue for the final report — rather than aborting the entire run over one bad row.

---

## Performance at Scale

The workflow is built to scale from a small business's monthly filing to enterprise-volume reconciliation runs.

| Invoices | Scenario |
|---------:|----------|
| 100 | Functional testing |
| 1,000 | Small business |
| 10,000 | Medium enterprise |
| 50,000 | Large enterprise |
| 100,000 | Stress testing |

See `docs/benchmarks.md` for measured results at each of these tiers.

---

## Why This Workflow Works

- **Deterministic execution** — same input, same output, every time
- **Modular design** — each stage is independently replaceable
- **Testable components** — every stage has direct unit test coverage
- **Production-ready reporting** — nothing is silently dropped; everything shows up somewhere in the final report
- **Clear separation of responsibilities** — one module, one job, no overlap
- **Extensible architecture** — new stages (CSV input, API-triggered runs) slot in without disturbing this sequence

---

<div align="center">

**Same input. Same output. Every single run.**

</div>
