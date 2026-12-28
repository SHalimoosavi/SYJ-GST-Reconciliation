"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : main.py
Purpose     : Command Line Interface

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from config.constants import (
    APP_NAME,
    VERSION,
)
from core.pipeline import run_reconciliation

app = typer.Typer(
    add_completion=False,
    help="Offline GST Invoice Reconciliation Tool",
)

console = Console()


def _banner() -> None:
    """
    Display application banner.
    """

    console.print(
        Panel.fit(
            f"[bold cyan]{APP_NAME}[/bold cyan]\n"
            f"Version {VERSION}",
            border_style="cyan",
        )
    )

@app.command()
def compare(
    supplier: Path = typer.Argument(
        ...,
        help="Supplier Excel workbook",
        exists=True,
        readable=True,
        resolve_path=True,
    ),
    purchase: Path = typer.Argument(
        ...,
        help="Purchase Excel workbook",
        exists=True,
        readable=True,
        resolve_path=True,
    ),
    output: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Output report path",
    ),
    overwrite: bool = typer.Option(False, "--overwrite", help="Replace an existing report"),
    gstr2b_excel: bool = typer.Option(False, "--gstr2b-excel", help="Treat supplier workbook as a GSTR-2B multi-sheet export"),
    recipient_gstin: str | None = typer.Option(None, "--recipient-gstin", help="Expected recipient GSTIN for GSTR-2B JSON validation"),
    period: str | None = typer.Option(None, "--period", help="Expected GSTR-2B tax period in MMYYYY format"),
) -> None:
    """
    Compare supplier and purchase GST invoices.
    """

    _banner()

    console.print()

    console.print(
        "[cyan]Starting reconciliation...[/cyan]"
    )

    console.print(
        f"[white]Supplier :[/white] {supplier}"
    )

    console.print(
        f"[white]Purchase :[/white] {purchase}"
    )

    if output is not None:

        console.print(
            f"[white]Output :[/white] {output}"
        )

    console.print()

    try:

        result = run_reconciliation(
            supplier_file=supplier,
            purchase_file=purchase,
            output_file=output,
            overwrite=overwrite,
            supplier_format="gstr2b" if gstr2b_excel else "auto",
            recipient_gstin=recipient_gstin,
            period=period,
        )

    except Exception as exc:

        console.print()

        console.print(
            Panel.fit(
                str(exc),
                title="ERROR",
                border_style="red",
            )
        )

        raise typer.Exit(code=1)

    stats = result.statistics

    console.print()

    console.print(
        Panel.fit(
            "\n".join(
                [
                    f"Supplier Invoices : {stats.supplier_total}",
                    f"Purchase Invoices : {stats.purchase_total}",
                    f"Matched           : {stats.matched_total}",
                    f"Perfect Matches   : {stats.perfect_matches}",
                    f"Mismatches        : {stats.mismatches}",
                    f"Supplier Only     : {stats.supplier_only}",
                    f"Purchase Only     : {stats.purchase_only}",
                    f"Pair accuracy %   : {stats.match_percentage}",
                    f"Supplier coverage : {stats.supplier_match_rate}%",
                    f"Purchase coverage : {stats.purchase_match_rate}%",
                ]
            ),
            title="Summary",
            border_style="green",
        )
    )

    if stats.estimated_itc_at_risk is not None:
        console.print(f"Estimated ITC at risk (reconciliation estimate): ₹{stats.estimated_itc_at_risk:,.2f}")
        if stats.unavailable_itc is not None:
            console.print(f"Unavailable ITC (source marked unavailable): ₹{stats.unavailable_itc:,.2f}")
        if stats.credit_note_exposure is not None:
            console.print(f"Credit note exposure (reported separately): ₹{stats.credit_note_exposure:,.2f}")

    console.print()

    console.print(
        "[bold green]✔ Report Generated Successfully[/bold green]"
    )

    console.print(
        f"[cyan]{result.report_path}[/cyan]"
    )

@app.command()
def version() -> None:
    """
    Display application version.
    """

    _banner()


def main() -> None:
    """
    Application entry point.
    """

    app()


if __name__ == "__main__":
    main()
