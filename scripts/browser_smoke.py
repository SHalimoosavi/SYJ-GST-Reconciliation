"""Exercise real Pyodide in Chromium and compare against the CLI report."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    report = Path(tmp) / "cli.xlsx"
    subprocess.run([sys.executable, str(root / "main.py"), "compare",
                    str(root / "samples/supplier_sample.xlsx"),
                    str(root / "samples/purchase_sample.xlsx"), "--output", str(report)], check=True)
    book = load_workbook(report, read_only=True)
    try:
        summary = {row[0]: row[1] for row in book["Dashboard"].values if len(row) >= 2 and row[0]}
    finally:
        book.close()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(root / "dashboard")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.click("#sample")
            page.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Failed')", timeout=180000)
            assert page.locator("#status").inner_text().startswith("Completed"), page.locator("#status").inner_text()
            mapping = {"Supplier invoices":"Supplier Invoices", "Purchase invoices":"Purchase Invoices",
                       "Matched pairs":"Matched", "Perfect matches":"Perfect Matches", "Mismatches":"Mismatches",
                       "Supplier only":"Supplier Only", "Purchase only":"Purchase Only"}
            for label, key in mapping.items():
                actual = page.locator(f'[data-metric="{label}"] strong').inner_text()
                assert int(actual) == summary[key], (label, actual, summary[key])
            page.screenshot(path=str(root / "browser-smoke.png"), full_page=True)
            with page.expect_download() as download:
                page.click("#download")
            downloaded = Path(tmp) / "browser.xlsx"
            download.value.save_as(downloaded)
            wb = load_workbook(downloaded, read_only=True)
            assert "Dashboard" in wb.sheetnames
            wb.close()
            page.set_input_files("#supplier", str(root / "samples/supplier_sample.xlsx"))
            page.set_input_files("#purchase", str(root / "samples/purchase_sample.xlsx"))
            page.click("#compare")
            page.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Failed')", timeout=180000)
            assert page.locator("#status").inner_text().startswith("Completed"), page.locator("#status").inner_text()
            for label, key in mapping.items():
                assert int(page.locator(f'[data-metric="{label}"] strong').inner_text()) == summary[key]
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
