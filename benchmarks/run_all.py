"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : benchmarks/run_all.py
Purpose     : Complete Benchmark Runner

Generates benchmark datasets (if necessary), runs benchmarks for each
dataset size, and exports results to CSV.

Author      : SYJ Open Source
License     : MIT
Version     : 1.1.0
==============================================================================
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.benchmark import benchmark_pipeline
from benchmarks.generator import generate_dataset

# ============================================================================
# CONFIGURATION
# ============================================================================

DEFAULT_DATASET_SIZES = [
    100,
    1000,
    10000,
    50000,
    100000,
]

# ============================================================================
# HELPERS
# ============================================================================


def ensure_dataset(size: int) -> tuple[Path, Path]:
    """
    Ensure a benchmark dataset exists.
    """

    directory = Path("benchmarks/datasets") / str(size)

    supplier = directory / "supplier.xlsx"
    purchase = directory / "purchase.xlsx"

    if supplier.exists() and purchase.exists():
        return supplier, purchase

    return generate_dataset(
        size,
        directory,
    )


# ============================================================================
# MAIN
# ============================================================================


def run_all(
    *,
    sizes: list[int],
    skip_generation: bool,
    output_csv: Path,
    output_json: Path | None,
) -> None:
    """
    Execute benchmarks for the requested dataset sizes.
    """

    output_csv.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    json_results: list[dict] = []

    with output_csv.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow(
            [
                "Dataset",
                "Stage",
                "Time (s)",
                "Peak Memory (MB)",
            ]
        )

        for size in sizes:

            print()
            print("=" * 60)
            print(f"Benchmarking {size:,} invoices")
            print("=" * 60)

            directory = (
                Path("benchmarks")
                / "datasets"
                / str(size)
            )

            supplier = directory / "supplier.xlsx"
            purchase = directory / "purchase.xlsx"

            if (
                not skip_generation
                or not supplier.exists()
                or not purchase.exists()
            ):
                supplier, purchase = generate_dataset(
                    size,
                    directory,
                )

            results = benchmark_pipeline(
                supplier,
                purchase,
                output_file=(
                    Path("reports")
                    / f"benchmark_{size}.xlsx"
                ),
            )

            for result in results:

                writer.writerow(
                    [
                        size,
                        result.stage,
                        result.elapsed_seconds,
                        result.peak_memory_mb,
                    ]
                )

                json_results.append(
                    {
                        "dataset": size,
                        "stage": result.stage,
                        "time_seconds": result.elapsed_seconds,
                        "peak_memory_mb": result.peak_memory_mb,
                    }
                )

    if output_json is not None:

        output_json.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with output_json.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                json_results,
                file,
                indent=4,
            )

    print()
    print("Benchmark completed successfully.")
    print(f"CSV Results : {output_csv}")

    if output_json is not None:
        print(f"JSON Results: {output_json}")

# ============================================================================
# CLI
# ============================================================================

def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.
    """

    parser = argparse.ArgumentParser(
        description="SYJ GST Benchmark Runner",
    )

    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=DEFAULT_DATASET_SIZES,
        help=(
            "Dataset sizes to benchmark "
            "(default: 100 1000 10000 50000 100000)"
        ),
    )

    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="Reuse existing benchmark datasets.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("benchmarks/results.csv"),
        help="CSV output file.",
    )

    parser.add_argument(
        "--json",
        type=Path,
        default=None,
        help="Optional JSON output file.",
    )

    return parser.parse_args()


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":

    args = parse_args()

    run_all(
        sizes=args.sizes,
        skip_generation=args.skip_generation,
        output_csv=args.output,
        output_json=args.json,
    )
