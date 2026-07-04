<div align="center">

# 🧾 SYJ GST Invoice Reconciliation

### Automated, Auditor-Grade GST Reconciliation for Modern Finance Teams

**Stop reconciling GST invoices by hand. Let the engine find every mismatch, duplicate, and validation error — in seconds.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)]()
[![Tests](https://img.shields.io/badge/tests-137%20passing-brightgreen)]()
[![Coverage](https://img.shields.io/badge/coverage-~90%25-brightgreen)]()
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)]()
[![License](https://img.shields.io/badge/license-MIT-blue)]()
[![Status](https://img.shields.io/badge/status-production--ready-success)]()

[Quick Start](#-quick-start) · [Why This Exists](#-the-problem) · [Installation](#-installation) · [Reports](#-what-you-get) · [Author](#-author)

</div>

---

## 📌 The Problem

Every business dealing with GST faces the same painful ritual every filing cycle:

- Supplier invoices and purchase records live in **separate spreadsheets** that never quite agree.
- **Duplicate invoices** slip through and inflate input tax credit claims.
- **GSTIN mismatches**, wrong invoice numbers, and typos cause reconciliation failures at filing time.
- Manually cross-checking hundreds (or thousands) of rows in Excel is slow, error-prone, and impossible to scale.
- Auditors and accountants need a **defensible, documented trail** — not a pile of unlabeled spreadsheets.

**SYJ GST Invoice Reconciliation** exists to remove that pain entirely. Point it at two workbooks — Supplier and Purchase — and it does the rest: cleans the data, validates every invoice, detects duplicates, matches records on GSTIN + Invoice Number, reconciles every field, and hands you back a single, professional, multi-sheet Excel report you can hand straight to an auditor or your finance lead.

Built for **accountants, tax professionals, auditors, and businesses** who need reconciliation that's fast, correct, and repeatable — not a manual VLOOKUP marathon every month.

---

## ⚙️ Processing Pipeline

```
Supplier Workbook + Purchase Workbook
        │
        ▼
   Load Workbooks
        │
        ▼
   Clean & Normalize Data
        │
        ▼
   Validate Invoices
        │
        ▼
   Detect Duplicates
        │
        ▼
   Match (GSTIN + Invoice No.)
        │
        ▼
   Field-by-Field Reconciliation
        │
        ▼
   Calculate Statistics
        │
        ▼
   Generate Professional Excel Report
```

---

## ✨ Features

| Category | What It Does |
|---|---|
| 📥 **Ingestion** | Reads Excel (`.xlsx`) supplier and purchase workbooks directly |
| 🧹 **Data Cleaning** | Normalizes inconsistent formatting, whitespace, and casing automatically |
| ✅ **Validation** | Flags invalid GSTINs, malformed invoice numbers, and missing fields |
| 🔁 **Duplicate Detection** | Catches repeated invoices before they distort your ITC claims |
| 🔗 **Smart Matching** | Matches records using GSTIN + Invoice Number as a composite key |
| 📊 **Reconciliation** | Field-by-field comparison of every matched invoice pair |
| 📈 **Statistics Engine** | Match %, mismatch %, duplicate summaries, validation summaries |
| 📤 **Professional Reports** | Multi-sheet Excel output — dashboard-ready, audit-ready |
| ⚡ **Performance Benchmarking** | Built-in tooling to test at 100 → 100,000 invoice scale |
| 🤖 **CI/CD** | GitHub Actions runs the full test suite on every push |
| 🧪 **Test Coverage** | 137 automated tests, ~90% coverage |

---

## 🚀 Installation

### Prerequisites

- Python **3.10+**
- `pip` (or your preferred Python package manager)
- Git

### Step 1 — Clone the repository

```bash
git clone https://github.com/SHalimoosavi/SYJ-GST-Reconciliation.git
cd SYJ-GST-Reconciliation
```

### Step 2 — Set up a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

Or install it as a standalone package:

```bash
pip install .
```

### Step 4 — Verify the install

```bash
pytest -v
```

You should see the full suite (137 tests) pass. If it does, you're ready to reconcile.

---

## 🏁 Quick Start

Run the reconciliation pipeline against the bundled sample data:

```bash
python main.py \
    samples/supplier_sample.xlsx \
    samples/purchase_sample.xlsx
```

Your report lands here by default:

```
reports/Mismatch_Report.xlsx
```

### Custom output location

```bash
python main.py \
    samples/supplier_sample.xlsx \
    samples/purchase_sample.xlsx \
    --output reports/April_Report.xlsx
```

That's it — no config files to edit, no manual mapping required.

---

## 📊 What You Get

Every run produces a single, professional multi-sheet Excel workbook:

| Sheet | Purpose |
|---|---|
| **Dashboard** | At-a-glance visual summary of the reconciliation run |
| **Summary** | Match %, mismatch %, and top-line statistics |
| **Reconciliation** | Full field-by-field comparison of matched invoices |
| **Supplier Only Invoices** | Invoices present in Supplier data but missing from Purchase data |
| **Purchase Only Invoices** | Invoices present in Purchase data but missing from Supplier data |
| **Duplicate Invoices** | Every duplicate caught, with source references |
| **Validation Errors** | GSTIN/format/field errors flagged before reconciliation even runs |

Each report includes a timestamp and source-workbook metadata, so every export is traceable back to the exact files that produced it — no more "which version is this?" in your inbox.

---

## 📁 Project Structure

```
SYJ-GST-Reconciliation/
├── benchmarks/          # Performance benchmarking suite
├── config/              # Configuration
├── core/                # Reconciliation engine
├── docs/                # Architecture, workflow, FAQ docs
├── models/              # Data models
├── reports/             # Generated output
├── samples/             # Sample supplier/purchase workbooks
├── tests/               # 137 automated tests
├── utils/               # Shared utilities
├── .github/workflows/   # CI pipeline
├── README.md
└── pyproject.toml
```

---

## ⚡ Benchmarking

Test performance at scale before you trust it with production volumes.

```bash
# Generate a synthetic dataset
python benchmarks/generator.py 1000

# Run a single benchmark
python benchmarks/benchmark.py \
    samples/supplier_sample.xlsx \
    samples/purchase_sample.xlsx

# Run multiple dataset sizes at once
python -m benchmarks.run_all --sizes 100 1000 10000

# Reuse existing datasets (skip regeneration)
python -m benchmarks.run_all --sizes 10000 --skip-generation

# Export results
python -m benchmarks.run_all \
    --sizes 1000 \
    --output benchmarks/results.csv \
    --json benchmarks/results.json
```

Benchmarks measure every stage independently — loading, cleaning, validation, duplicate detection, matching, reconciliation, statistics, report generation, and peak memory — at dataset sizes from **100** (functional baseline) up to **100,000** (stress test).

---

## 🧪 Testing

```bash
# Full suite
pytest -v

# A single module
pytest tests/test_pipeline.py -v

# With coverage report
pytest --cov=. --cov-report=term
```

**Current status:** 137 automated tests · ~90% code coverage · validated on every push via GitHub Actions.

---

## 🗺️ Roadmap

**v1.1.0 — Current**
Configurable outputs · GitHub Actions CI · Benchmark suite · Synthetic dataset generator · CSV/JSON export · Packaging improvements

**Planned**
- [ ] CSV input support
- [ ] PDF summary reports
- [ ] Web dashboard
- [ ] REST API
- [ ] Multi-user reconciliation
- [ ] Database integration
- [ ] Docker deployment
- [ ] Cloud-native execution

---

## 🤝 Contributing

Contributions are welcome — this is an open-source SYJ project.

```bash
git clone https://github.com/SHalimoosavi/SYJ-GST-Reconciliation.git
cd SYJ-GST-Reconciliation
pip install -r requirements.txt
pytest -v
```

Before opening a Pull Request:
- Ensure the full test suite passes
- Run benchmarks if you've touched performance-sensitive code
- Follow existing code style and structure
- Keep documentation in `docs/` in sync with your changes

---

## 👤 Author

<div align="center">

### Syed Ali Hasan Moosavi

**Founder & Managing Director — SAYANJALI NEXUS PRIVATE LIMITED**
*Solo full-stack technical founder building across AI/SaaS, cybersecurity, blockchain, and automation.*

[![GitHub](https://img.shields.io/badge/GitHub-SHalimoosavi-181717?logo=github&logoColor=white)](https://github.com/SHalimoosavi)
[![Portfolio](https://img.shields.io/badge/Portfolio-shalimoosavi.github.io-000000?logo=vercel&logoColor=white)](https://shalimoosavi.github.io/moosavi/)
[![X](https://img.shields.io/badge/X-@SHAliMoosavi-000000?logo=x&logoColor=white)](https://x.com/SHAliMoosavi)

</div>

Syed builds production software end-to-end — backend, frontend, infrastructure, and go-to-market — under **SAYANJALI NEXUS PRIVATE LIMITED**, a Hyderabad-based technology company operating across AI/SaaS, cybersecurity, blockchain, and business automation. His core stack: **Python, FastAPI, Next.js, React, TypeScript, PostgreSQL, and Docker**, with a strong parallel focus on OSINT, API security, and bug bounty research.

If this project saves your finance team time, a ⭐ on the repo goes a long way.

---

## 🛠️ Other Tools & Projects by SYJ

| Project | What It Is |
|---|---|
| **[SAYANJALI OSINT — Sentinel Intelligence](https://github.com/SHalimoosavi)** | Geolocation and open-source intelligence toolkit for security research |
| **NexusRank AI** | AI-powered SEO/GEO platform — multi-provider AI (Claude, GPT-4o, Gemini), Stripe billing, AWS S3, full async FastAPI backend |
| **Real Estate CRM SaaS** | Multi-tenant CRM with WhatsApp automation, AI-driven lead qualification, and Celery-scheduled workflows |
| **SYJ MOMENTUM** | Combined automation suite — WhatsApp outreach, LinkedIn prospecting, review monitoring, and GST compliance in one stack |
| **Termux OSINT/Security Tools** | Open-source command-line tools for OSINT, API hacking, and mobile-first security research |

---

## 🚀 Coming Soon: SYJ NexusIntel AI

**Enterprise SaaS Foundation for Autonomous Revenue Intelligence**

A production-grade, multi-tenant platform combining **CRM, executive revenue intelligence, and full enterprise infrastructure** (organizations, subscriptions, RBAC, feature flags, audit logging) — engineered as the foundation for a future autonomous multi-agent revenue system.

- **Backend:** FastAPI + SQLAlchemy on Railway (95% complete)
- **Frontend:** Next.js 16 / React 19 on Vercel (90% complete)
- **Auth & Infra:** JWT + RBAC + org isolation — 100% live

**Roadmap ahead:** autonomous AI agents (Research, Opportunity, Sales, Executive, Memory), an OSINT engine, automated outreach, and multi-tenant collaboration tooling — currently in **Phase 2: Production Hardening**, heading toward public launch.

Follow progress: [github.com/SHalimoosavi](https://github.com/SHalimoosavi)

---

## 📄 License

```
MIT License
© 2026 SYJ Open Source
Developed as part of the SYJ Open Source initiative by Syed Ali Hasan Moosavi.
```

See the `LICENSE` file for full details.

---

<div align="center">

**Built with precision. Reconciled without compromise.**

⭐ Star this repo if it saved you an afternoon of spreadsheet pain.

</div>
