<div align="center">

# 🏗️ Architecture

### SYJ GST Invoice Reconciliation Tool

*A modular, pipeline-driven engine for GST invoice reconciliation*

</div>

---

## Overview

SYJ GST Invoice Reconciliation is built as a **linear, modular pipeline**. Every processing stage — loading, cleaning, validating, matching, reconciling, and reporting — has exactly one responsibility, and each stage hands off a well-defined, immutable result to the next.

This design isn't incidental — it's the whole point. It means:

- Any single stage can be tested, replaced, or optimized in isolation
- Failures are traceable to a specific stage, not buried in a monolithic script
- The pipeline scales from a 100-invoice sample to a 100,000-invoice enterprise dataset without changing its shape
- New capabilities (CSV input, a REST API, a web dashboard) can be added as new entry points around the same core, instead of rewrites

---

## High-Level Architecture

```
        Supplier Workbook         Purchase Workbook
                │                        │
                └───────────┬────────────┘
                            ▼
                     Workbook Loader
                            │
                            ▼
                      Data Cleaner
                            │
                            ▼
                    Invoice Validator
                            │
                            ▼
                  Duplicate Detection
                            │
                            ▼
                    Invoice Matcher
                            │
                            ▼
                 Reconciliation Engine
                            │
                            ▼
                 Statistics Calculator
                            │
                            ▼
                Excel Report Generator
                            │
                            ▼
                   Final Excel Report
```

Data flows in **one direction only**. Nothing downstream ever mutates a result produced upstream — each stage consumes an immutable result and produces a new one.

---

## Pipeline Stages & Module Responsibilities

### 1. `core/loader.py` — Workbook Loader

The entry point for all data into the system.

- Reads Excel (`.xlsx`) workbooks for both Supplier and Purchase sources
- Validates worksheet structure before anything downstream touches it
- Converts raw rows into typed `Invoice` objects

> Nothing enters the pipeline until it's been shaped into a known, structured type.

---

### 2. `core/cleaner.py` — Data Cleaner

Normalizes real-world messy data into a consistent shape.

- Strips stray whitespace
- Normalizes GSTIN formatting (casing, spacing, punctuation)
- Normalizes invoice number formatting
- Guarantees every downstream stage receives consistent, comparable data

---

### 3. `core/validator.py` — Invoice Validator

Business-rule validation, run before any matching happens.

| Check | Purpose |
|---|---|
| GSTIN validation | Confirms structural/format correctness |
| Required fields | Ensures no invoice is missing critical data |
| Positive monetary values | Rejects impossible negative or zero amounts where invalid |
| Invoice integrity | Confirms the record is internally consistent |

Invoices that fail validation are flagged and routed to the **Validation Errors** sheet in the final report — they're never silently dropped.

---

### 4. `core/duplicates.py` — Duplicate Detection

Groups invoices by a composite business key:

```
Business Key = GSTIN + Invoice Number
```

**Outputs:**
- Duplicate groups (invoices sharing a business key)
- Unique invoices (safe to proceed to matching)

Catching duplicates *before* matching prevents inflated or incorrect reconciliation results downstream.

---

### 5. `core/matcher.py` — Invoice Matcher

Matches Supplier invoices against Purchase invoices using the same GSTIN + Invoice Number key.

**Outputs:**
- **Matched invoices** — present in both workbooks, ready for reconciliation
- **Supplier-only invoices** — present in Supplier data, missing from Purchase
- **Purchase-only invoices** — present in Purchase data, missing from Supplier

---

### 6. `core/reconciler.py` — Reconciliation Engine

Performs field-by-field comparison on every matched pair.

**Fields checked:**
- Invoice Date
- Taxable Value
- CGST
- SGST
- IGST
- CESS
- Total Amount

Any discrepancy in any field is captured as a structured `ReconciliationResult` — not a vague pass/fail, but a precise record of *what* mismatched and by *how much*.

---

### 7. `core/calculator.py` — Statistics Calculator

Aggregates pipeline results into summary-level metrics:

- Match percentage
- Mismatch percentage
- Total invoice counts
- Full summary statistics for the run

---

### 8. `core/exporter.py` — Excel Report Generator

The final stage — turns every upstream result into one professional, multi-sheet workbook:

- Dashboard
- Summary
- Reconciliation
- Unmatched invoices (Supplier-only / Purchase-only)
- Duplicate reports
- Validation errors

---

## Data Models

The entire pipeline is built on **typed, immutable dataclasses** — every stage boundary is a real Python type, not a loose dictionary.

| Model | Represents |
|---|---|
| `Invoice` | A single, cleaned, structured invoice record |
| `LoadResult` | Output of the Workbook Loader stage |
| `MatchResult` | Matched / Supplier-only / Purchase-only invoice sets |
| `DuplicateResult` | Duplicate groups and unique invoices |
| `ReconciliationResult` | Field-by-field comparison outcome for a matched pair |
| `ReportContext` | All data required to generate the final Excel report |
| `PipelineResult` | The complete, end-to-end result of a full pipeline run |

Because every stage boundary is typed, refactoring one module can't silently break another — the type contract catches it.

---

## Testing Strategy

Every module in the pipeline is tested **independently**, in addition to end-to-end pipeline tests.

| Test Type | Purpose |
|---|---|
| Unit tests | Verify each module in isolation |
| Integration tests | Verify correct hand-off between adjacent stages |
| Pipeline tests | Verify the full pipeline end-to-end |
| Real-world dataset tests | Validate against realistic, messy invoice data |
| Benchmark validation | Confirm performance holds at scale |

**Current status:** 137 passing tests · ~90% code coverage · enforced on every push via GitHub Actions.

---

## Design Principles

The architecture is deliberately opinionated. Every module follows the same rules:

- **Single Responsibility Principle** — one stage, one job
- **Modular architecture** — stages can be tested, swapped, or extended independently
- **Immutable processing stages** — no stage mutates another stage's output
- **Type-safe APIs** — dataclasses at every boundary, not loose dicts
- **Test-first development** — new logic ships with tests, not after them
- **Production-ready error handling** — failures are captured and reported, never swallowed silently

---

## Future Architecture

The current pipeline is intentionally the stable core that future capabilities will be built *around*, not rewritten *on top of*:

- **REST API** — expose the pipeline as a service, not just a CLI
- **Database storage** — persist reconciliation history instead of file-only output
- **Multi-user support** — concurrent reconciliation runs across teams
- **Docker deployment** — containerized, reproducible runtime
- **Web dashboard** — visual, browser-based reconciliation and reporting
- **Cloud-native execution** — horizontal scaling for enterprise-volume datasets

---

<div align="center">

**One direction. One responsibility per stage. Nothing silently dropped.**

</div>
