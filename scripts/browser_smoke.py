"""Desktop/mobile browser smoke plus synthetic GSTR-2B JSON pipeline check."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import threading
from openpyxl import Workbook, load_workbook
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
mapping = {"Supplier invoices": "Supplier Invoices", "Purchase invoices": "Purchase Invoices",
           "Matched pairs": "Matched", "Perfect matches": "Perfect Matches", "Mismatches": "Mismatches",
           "Supplier only": "Supplier Only", "Purchase only": "Purchase Only"}

with tempfile.TemporaryDirectory() as tmp:
    tmp_path = Path(tmp)
    report = tmp_path / "cli.xlsx"
    subprocess.run([sys.executable, str(root / "main.py"), "compare",
                    str(root / "samples/supplier_sample.xlsx"),
                    str(root / "samples/purchase_sample.xlsx"), "--output", str(report)], check=True)
    book = load_workbook(report, read_only=True)
    try:
        summary = {row[0]: row[1] for row in book["Dashboard"].values if len(row) >= 2 and row[0]}
    finally:
        book.close()

    # Synthetic GSTN-shaped GSTR-2B JSON and a matching purchase register.
    payload = {
        "gstin": "29ABCDE1234F1ZW", "rtnprd": "042026",
        "data": {"docdata": {"b2b": [{"ctin": "27AAPFU0939F1ZV", "trdnm": "Synthetic Supplier",
            "inv": [
                {"inum": "G2B-1", "idt": "01-04-2026", "val": 118,
                 "itms": [{"num": 1, "itm_det": {"txval": 100, "camt": 9, "samt": 9, "iamt": 0, "csamt": 0}}],
                 "ims_status": "Accepted", "itcavl": "N"},
                {"inum": "G2B-2", "idt": "02-04-2026", "val": 59,
                 "itms": [{"num": 1, "itm_det": {"txval": 50, "camt": 4.5, "samt": 4.5, "iamt": 0, "csamt": 0}}],
                 "ims_status": "Accepted", "itcavl": "Y"}
            ]}]}}
    }
    gstr_json = tmp_path / "gstr2b.json"
    gstr_json.write_text(json.dumps(payload), encoding="utf-8")

    # Synthetic multi-sheet GSTR-2B Excel export for the browser file path.
    gstr_excel = tmp_path / "gstr2b.xlsx"
    excel_book = Workbook()
    summary_ws = excel_book.active
    summary_ws.title = "Summary"
    summary_ws.append(["GSTIN of Recipient", "29ABCDE1234F1ZW"])
    summary_ws.append(["Return Period", "042026"])
    b2b_ws = excel_book.create_sheet("B2B")
    b2b_ws.append(["GSTIN of supplier", "Invoice number", "Invoice date", "Taxable value",
                    "Central tax", "State/UT tax", "Integrated tax", "Cess", "Invoice value",
                    "IMS Status", "ITC Availability", "Original invoice number", "Original invoice date"])
    b2b_ws.append(["27AAPFU0939F1ZV", "G2B-XLSX-1", "01/04/2026", 100, 9, 9, 0, 0, 118,
                   "Accepted", "available", "", ""])
    excel_book.save(gstr_excel)
    excel_book.close()
    purchase = tmp_path / "purchase.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.append(["GSTIN", "Invoice No", "Invoice Date", "Taxable Value", "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    ws.append(["27AAPFU0939F1ZV", "G2B-1", "01/04/2026", 100, 8, 8, 0, 0, 116])
    wb.save(purchase)
    wb.close()
    gstr_cli_report = tmp_path / "gstr-cli.xlsx"
    subprocess.run([sys.executable, str(root / "main.py"), "compare", str(gstr_json), str(purchase),
                    "--recipient-gstin", "29ABCDE1234F1ZW", "--period", "042026",
                    "--output", str(gstr_cli_report)], check=True)

    server = ThreadingHTTPServer(("127.0.0.1", 0),
        partial(SimpleHTTPRequestHandler, directory=str(root / "dashboard")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            demo_frames = []
            frame_before = tmp_path / "demo-before.png"
            page.screenshot(path=str(frame_before), full_page=True)
            demo_frames.append(frame_before)
            page.click("#sample")
            page.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Import or reconciliation failed')", timeout=180000)
            assert page.locator("#status").inner_text().startswith("Completed"), page.locator("#status").inner_text()
            for label, key in mapping.items():
                assert int(page.locator(f'[data-metric="{label}"] strong').inner_text()) == summary[key]
            page.screenshot(path=str(root / "browser-smoke-desktop.png"), full_page=True)
            frame_results = tmp_path / "demo-results.png"
            page.screenshot(path=str(frame_results), full_page=True)
            demo_frames.append(frame_results)
            with page.expect_download() as download:
                page.click("#download")
            downloaded = tmp_path / "browser.xlsx"
            download.value.save_as(downloaded)
            frame_export = tmp_path / "demo-export.png"
            page.screenshot(path=str(frame_export), full_page=True)
            demo_frames.append(frame_export)
            wb = load_workbook(downloaded, read_only=True)
            assert "Dashboard" in wb.sheetnames
            wb.close()

            # Use a fresh browser context for the GSTR-2B upload so the
            # completion assertion cannot observe a previous sample result.
            gstr_page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            gstr_page.goto(f"http://127.0.0.1:{server.server_port}/")
            gstr_page.set_input_files("#supplier", str(gstr_json))
            gstr_page.set_input_files("#purchase", str(purchase))
            gstr_page.fill("#recipient", "29ABCDE1234F1ZW")
            gstr_page.fill("#period", "042026")
            gstr_page.click("#compare")
            gstr_page.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Import or reconciliation failed')", timeout=180000)
            assert gstr_page.locator("#status").inner_text().startswith("Completed"), gstr_page.locator("#status").inner_text()
            assert gstr_page.locator('[data-metric="Supplier only"] strong').inner_text() == "1"
            risk = gstr_page.locator('[data-metric="Estimated ITC at risk (reconciliation estimate)"] strong').inner_text()
            assert "9.00" in risk, risk
            unavailable = gstr_page.locator('[data-metric="Unavailable ITC (source marked unavailable)"] strong').inner_text()
            assert "18.00" in unavailable, unavailable
            unavailable_row = gstr_page.locator("#rows tr").filter(has_text="G2B-1")
            assert unavailable_row.locator("td").nth(5).inner_text() == "unavailable"
            gstr_page.close()

            # Exercise the browser's explicit GSTR-2B Excel selector and importer.
            excel_page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            excel_page.goto(f"http://127.0.0.1:{server.server_port}/")
            excel_page.set_input_files("#supplier", str(gstr_excel))
            excel_page.set_input_files("#purchase", str(purchase))
            excel_page.locator("#gstr2bExcel").check()
            excel_page.fill("#recipient", "29ABCDE1234F1ZW")
            excel_page.fill("#period", "042026")
            excel_page.click("#compare")
            excel_page.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Import or reconciliation failed')", timeout=180000)
            assert excel_page.locator("#status").inner_text().startswith("Completed"), excel_page.locator("#status").inner_text()
            assert excel_page.locator('[data-metric="Supplier only"] strong').inner_text() == "1"
            with excel_page.expect_download() as excel_download:
                excel_page.click("#download")
            excel_report = tmp_path / "gstr2b-excel-report.xlsx"
            excel_download.value.save_as(excel_report)
            exported = load_workbook(excel_report, read_only=True)
            try:
                reconciliation_headers = [cell.value for cell in exported["Reconciliation"][2]]
                unmatched_headers = [cell.value for cell in exported["Supplier Only"][2]]
                assert "Supplier IMS Status" in reconciliation_headers
                assert "Supplier ITC Availability" in reconciliation_headers
                assert "Original Invoice Number" in reconciliation_headers
                assert "IMS Status" in unmatched_headers
                assert "ITC Availability" in unmatched_headers
            finally:
                exported.close()
            excel_page.close()

            mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            mobile.goto(f"http://127.0.0.1:{server.server_port}/")
            mobile.click("#sample")
            mobile.wait_for_function("document.querySelector('#status').textContent.startsWith('Completed') || document.querySelector('#status').textContent.startsWith('Import or reconciliation failed')", timeout=180000)
            assert mobile.locator("#status").inner_text().startswith("Completed"), mobile.locator("#status").inner_text()
            card_bg, page_bg = mobile.evaluate("() => [getComputedStyle(document.querySelector('.card')).backgroundColor, getComputedStyle(document.body).backgroundColor]")
            assert card_bg != page_bg, (card_bg, page_bg)
            chart_font = mobile.locator("#chart text").first.evaluate("(node) => parseFloat(getComputedStyle(node).fontSize)")
            assert chart_font >= 16, chart_font
            mobile.screenshot(path=str(root / "browser-smoke-mobile.png"), full_page=True)
            gif_frames = [Image.open(path).convert("RGB") for path in demo_frames]
            gif_frames[0].save(root / "browser-smoke-demo.gif", save_all=True,
                               append_images=gif_frames[1:], duration=[900, 1400, 1100],
                               loop=0, optimize=True)
            for frame in gif_frames:
                frame.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
