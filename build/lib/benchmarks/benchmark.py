"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : benchmarks/benchmark.py
Purpose     : Performance Benchmark Suite

Measures execution time and memory usage for the reconciliation pipeline.

Author      : SYJ Open Source
License     : MIT
Version     : 1.1.0
==============================================================================
"""

from __future__ import annotations
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import time
import tracemalloc
from dataclasses import dataclass
from pathlib import Path

from core.cleaner import clean_invoices
from core.validator import validate_invoices
from core.duplicates import detect_duplicates
from core.matcher import match_invoices
from core.reconciler import reconcile
from core.calculator import calculate_statistics
from core.exporter import export_report
from core.loader import load_workbook


# ============================================================================
# MODELS
# ============================================================================


@dataclass(slots=True)
class BenchmarkResult:
    """
    Benchmark result for a single stage.
    """

    stage: str

    elapsed_seconds: float

    peak_memory_mb: float


# ============================================================================
# HELPERS
# ============================================================================


def _start_timer() -> float:
    """
    Start high-resolution timer.
    """

    return time.perf_counter()


def _elapsed(start: float) -> float:
    """
    Return elapsed seconds.
    """

    return round(
        time.perf_counter() - start,
        6,
    )


def _memory_mb() -> float:
    """
    Return current peak memory in MB.
    """

    _, peak = tracemalloc.get_traced_memory()

    return round(
        peak / (1024 * 1024),
        2,
    )

# ============================================================================
# BENCHMARK ENGINE
# ============================================================================


def benchmark_pipeline(
    supplier_file: str | Path,
    purchase_file: str | Path,
    output_file: str | Path = "reports/benchmark_report.xlsx",
) -> list[BenchmarkResult]:
    """
    Benchmark every stage of the reconciliation pipeline.
    """

    results: list[BenchmarkResult] = []

    tracemalloc.start()

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------

    start = _start_timer()

    supplier_result = load_workbook(
        supplier_file,
    )

    purchase_result = load_workbook(
        purchase_file,
    )

    results.append(
        BenchmarkResult(
            stage="Load Workbooks",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Clean
    # ------------------------------------------------------------------

    start = _start_timer()

    supplier_clean = clean_invoices(
        supplier_result.invoices,
    )

    purchase_clean = clean_invoices(
        purchase_result.invoices,
    )

    results.append(
        BenchmarkResult(
            stage="Clean Invoices",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Validate
    # ------------------------------------------------------------------

    start = _start_timer()

    supplier_valid = validate_invoices(
        supplier_clean,
    )

    purchase_valid = validate_invoices(
        purchase_clean,
    )

    results.append(
        BenchmarkResult(
            stage="Validate Invoices",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Duplicate Detection
    # ------------------------------------------------------------------

    start = _start_timer()

    supplier_duplicates = detect_duplicates(
        supplier_valid,
    )

    purchase_duplicates = detect_duplicates(
        purchase_valid,
    )

    results.append(
        BenchmarkResult(
            stage="Duplicate Detection",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Matching
    # ------------------------------------------------------------------

    start = _start_timer()

    matches = match_invoices(
        supplier_duplicates.unique_invoices,
        purchase_duplicates.unique_invoices,
    )

    results.append(
        BenchmarkResult(
            stage="Invoice Matching",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Reconciliation
    # ------------------------------------------------------------------

    start = _start_timer()

    reconciliation_results = reconcile(
        matches,
    )

    results.append(
        BenchmarkResult(
            stage="Reconciliation",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    start = _start_timer()

    statistics = calculate_statistics(
        matches,
        reconciliation_results,
    )

    results.append(
        BenchmarkResult(
            stage="Statistics",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    # ------------------------------------------------------------------
    # Report Generation
    # ------------------------------------------------------------------

    start = _start_timer()

    export_report(
        statistics=statistics,
        matches=matches,
        reconciliation_results=reconciliation_results,
        supplier_duplicates=supplier_duplicates,
        purchase_duplicates=purchase_duplicates,
        supplier_file=supplier_file,
        purchase_file=purchase_file,
        output_file=output_file,
    )

    results.append(
        BenchmarkResult(
            stage="Report Generation",
            elapsed_seconds=_elapsed(start),
            peak_memory_mb=_memory_mb(),
        )
    )

    total_time = round(
        sum(
            result.elapsed_seconds
            for result in results
        ),
        6,
    )

    peak_memory = max(
        result.peak_memory_mb
        for result in results
    )

    results.append(
        BenchmarkResult(
            stage="TOTAL",
            elapsed_seconds=total_time,
            peak_memory_mb=peak_memory,
        )
    )

    tracemalloc.stop()

    return results

# ============================================================================
# CONSOLE OUTPUT
# ============================================================================


def print_results(
    results: list[BenchmarkResult],
) -> None:
    """
    Print benchmark results in tabular format.
    """

    print()

    print("Stage".ljust(28), "Time(s)".rjust(10), "Peak MB".rjust(10))
    print("-" * 50)

    for result in results:
        print(
            result.stage.ljust(28),
            f"{result.elapsed_seconds:.6f}".rjust(10),
            f"{result.peak_memory_mb:.2f}".rjust(10),
        )


# ============================================================================
# CLI
# ============================================================================


def main() -> None:
    """
    Command-line entry point.
    """

    import argparse

    parser = argparse.ArgumentParser(
        description="Benchmark the SYJ GST reconciliation pipeline.",
    )

    parser.add_argument(
        "supplier",
        help="Supplier workbook",
    )

    parser.add_argument(
        "purchase",
        help="Purchase workbook",
    )

    parser.add_argument(
        "-o",
        "--output",
        default="reports/benchmark_report.xlsx",
        help="Generated benchmark report path",
    )

    args = parser.parse_args()

    results = benchmark_pipeline(
        args.supplier,
        args.purchase,
        args.output,
    )

    print_results(results)


if __name__ == "__main__":
    main()
