#!/usr/bin/env python3
"""v3.5.13 visual proof - boots the real hub with a queued PDF job and
screenshots (a) the LOCKED history view page and (b) the console
History tab with the new Refresh button."""
import os
import socket
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
sys.path.insert(0, os.path.join(HERE))

import advprint  # noqa: E402
from smoke_v3513 import MIN_PDF  # noqa: E402

OUT = "/tmp/render3513"
os.makedirs(OUT, exist_ok=True)

MIN_PDF2 = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]"
            b"/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
            b"4 0 obj<</Length 90>>stream\nBT /F1 18 Tf 72 700 Td "
            b"(AdvPrint Pro - locked view preview sample) Tj ET\n"
            b"endstream endobj\n"
            b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
            b"trailer<</Root 1 0 R>>\n%%EOF\n")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-shot-3513-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.printers_status = lambda force=False: {"HP Laser 103": "ready"}
    advprint.print_file = lambda *a, **k: "HP Laser 103"
    advprint.print_raw = lambda data, printer="", **k: printer or "Stub"
    advprint.db_init()
    j1, _ = advprint.enqueue_print("pdf", "invoice-2026-11.pdf", MIN_PDF2,
                                   dedupe=False, origin_ip="127.0.0.1",
                                   site="local")
    j2, _ = advprint.enqueue_print("pdf", "receipt-881.pdf", MIN_PDF,
                                   dedupe=False, origin_ip="127.0.0.1",
                                   site="local")
    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    tok = advprint.CFG["token"]

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})

        # (a) the LOCKED view page
        pg.goto("http://127.0.0.1:%d/jobs/%d/file?view=1&token=%s"
                % (port, j1, tok), wait_until="networkidle")
        pg.screenshot(path="%s/3513-view-locked.png" % OUT)
        # prove the lock: window.print is overridden, Ctrl+P is trapped
        pg.keyboard.press("Control+p")
        pg.wait_for_timeout(600)
        pg.screenshot(path="%s/3513-view-locked-ctrlp.png" % OUT)
        wprint = pg.evaluate("String(window.print).slice(0, 40)")
        print("window.print is now:", wprint)

        # (b) the console History tab with the Refresh button
        pg2 = b.new_page(viewport={"width": 1280, "height": 900})
        pg2.goto("http://127.0.0.1:%d/ui?token=%s" % (port, tok),
                 wait_until="networkidle")
        pg2.evaluate("showTab('history')")
        pg2.wait_for_timeout(1200)
        el = pg2.query_selector("#histRefresh")
        print("histRefresh button present:", bool(el))
        if el:
            el.scroll_into_view_if_needed()
        pg2.screenshot(path="%s/3513-history-refresh.png" % OUT)
        # click it - the list re-fetches and a toast shows
        if el:
            el.click()
            pg2.wait_for_timeout(900)
            pg2.screenshot(path="%s/3513-history-refreshed-toast.png" % OUT)
        b.close()
    httpd.shutdown()
    print("screenshots in %s" % OUT)


if __name__ == "__main__":
    main()
