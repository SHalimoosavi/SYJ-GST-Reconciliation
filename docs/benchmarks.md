<div align="center">

# ⚡ Performance Benchmarks

### SYJ GST Invoice Reconciliation Tool

*Know exactly how fast it runs, at exactly what scale, before it ever touches production data*

</div>

---

## Overview

Reconciliation tools tend to work fine on a 50-row sample and quietly fall over at 50,000 rows. This project doesn't leave that to chance — it ships with a **dedicated benchmarking framework** that measures execution time and memory usage independently at every stage of the pipeline.

The benchmark suite exists to answer three questions with data, not guesswork:

- **Does it scale?** — from a 100-invoice functional test to a 100,000-invoice stress test
- **Where are the bottlenecks?** — measured per stage, not just as one opaque total
- **Did the last release make it slower?** — every run is comparable against the last

---

## What Gets Measured

Every benchmark run tracks these stages **independently**, plus a total:

| # | Stage |
|---|---|
| 1 | Workbook Loading |
| 2 | Invoice Cleaning |
| 3 | Invoice Validation |
| 4 | Duplicate Detection |
| 5 | Invoice Matching |
| 6 | Reconciliation |
| 7 | Statistics Calculation |
| 8 | Excel Report Generation |
| — | **Total Execution Time** |

**Peak memory usage** is recorded continuously across the entire run — not just sampled at the end — so a memory spike in one stage doesn't hide behind a low average.

---

## Running Benchmarks

### Benchmark an existing dataset

```bash
python benchmarks/benchmark.py \
    samples/supplier_sample.xlsx \
    samples/purchase_sample.xlsx
```

### Run the default benchmark sweep

```bash
python -m benchmarks.run_all
```

### Benchmark specific dataset sizes

```bash
python -m benchmarks.run_all \
    --sizes 100 1000 10000
```

### Reuse existing datasets (skip regeneration)

```bash
python -m benchmarks.run_all \
    --sizes 10000 \
    --skip-generation
```

### Export results

```bash
python -m benchmarks.run_all \
    --output benchmarks/results.csv \
    --json benchmarks/results.json
```

---

## Synthetic Dataset Generator

You don't need real invoice data to benchmark this tool — datasets are generated on demand.

```bash
python benchmarks/generator.py 1000
```

**Generated structure:**

```
benchmarks/
└── datasets/
    └── 1000/
        ├── supplier.xlsx
        └── purchase.xlsx
```

Every dataset size gets its own isolated folder, so you can benchmark 1,000 and 100,000 side by side without one overwriting the other.

---

## Supported Dataset Sizes

| Dataset | Intended Usage |
|---------:|----------------|
| 100 | Functional baseline |
| 1,000 | Small business |
| 10,000 | Medium enterprise |
| 50,000 | Large enterprise |
| 100,000 | Stress testing |

Custom sizes beyond this table can be generated at any time — these five are simply the tiers the project tracks by default.

---

## Sample Output

```
Stage                     Time(s)   Peak MB
-------------------------------------------
Load Workbooks            0.12      18.5
Clean                     0.01      18.6
Validate                  0.01      18.7
Duplicates                0.00      18.8
Matching                  0.00      18.9
Reconciliation            0.00      19.0
Statistics                0.00      19.0
Report Generation         0.45      24.3
-------------------------------------------
TOTAL                     0.59      24.3
```

At this scale, **Report Generation dominates total runtime** — worth knowing before you assume the bottleneck is the reconciliation logic itself.

---

## Benchmark Results & Exports

Results are exported automatically after every run:

| Format | Path |
|---|---|
| CSV | `benchmarks/results.csv` |
| JSON | `benchmarks/results.json` |

These exports are built to be consumed, not just archived:

- Track performance across releases over time
- Diff two releases against each other before merging
- Feed straight into a charting tool or dashboard
- Drop directly into documentation or a PR description

---

## How Performance Is Measured

**Execution time:**
High-resolution performance timers, isolated per stage — so timing one stage never bleeds into another's number.

**Memory usage:**
Python memory allocation tracking, sampled continuously through the run.

**Every result reports:**
- Elapsed time (per stage and total)
- Peak memory consumption (per stage and total)

---

## Best Practices for Reliable Benchmarks

Benchmark numbers are only useful if they're comparable. To keep them that way:

- Close other applications before running — background load skews timing
- Use the same Python version across comparison runs
- Benchmark on identical hardware when comparing across releases
- Run each benchmark multiple times and compare averages, not single runs

---

## Benchmark Goals

The framework exists to enforce a standard, not just to produce numbers:

- ✅ New features must **not** meaningfully regress performance
- ✅ Memory usage stays **predictable** as dataset size grows
- ✅ Processing time scales **proportionally**, not exponentially, with data volume
- ✅ Regressions are caught **early** — before they reach production

---

## Future Enhancements

Planned improvements to the benchmarking framework:

- [ ] Markdown benchmark reports
- [ ] HTML benchmark reports
- [ ] Performance trend charts
- [ ] Historical benchmark comparison across releases
- [ ] Parallel-processing benchmarks
- [ ] Continuous benchmark execution as part of GitHub Actions CI

---

<div align="center">

**Measured, not assumed — at every stage, at every scale.**

</div>
