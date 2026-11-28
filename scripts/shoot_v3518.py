#!/usr/bin/env python3
"""v3.5.18 - take the REAL UI screenshots for the rebuilt in-app guide.

Boots the genuine hub (conftest pattern: real Handler, real endpoints,
OS print backends stubbed) with a realistic printer fleet, hides two
printers (the grey Hidden-printers card fills), seeds rules + history
jobs, then drives the console with Playwright and screenshots every
guide section: dashboard, queue, printers, hidden card, rules,
history, LAN sharing, extension + the /send phone portal.

Output: /tmp/ap3518_shots/*.png (full quality; the guide builder
resizes/compresses them into the /docs page).
"""
import json
import os
import shutil
import socket
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

OUT = "/tmp/ap3518_shots"
PORT = 9235

FLEET = [
    ("HP Laser 103 107 108", "ready", "HP Laser 103 107 108 · Laser"),
    ("XP-80C Thermal", "ready", "POS 80mm thermal printer"),
    ("Microsoft Print to PDF", "ready", "Virtual · prints to PDF"),
    ("Microsoft XPS Document Writer", "ready", "Virtual · XPS writer"),
    ("OneNote (Desktop)", "idle", "Virtual · sends to OneNote"),
    ("Fax", "idle", "Virtual fax · Microsoft Fax"),
]

TINY_PDF = ("JVBERi0xLjQKJcTl8uXrp/Og0MTGCjEgMCBvYmoKPDwvVHlwZS9DYXRhbG9n"
            "L1BhZ2VzIDIgMCBSPj4KZW5kb2JqCjIgMCBvYmoKPDwvVHlwZS9QYWdlcy9L"
            "aWRzWzMgMCBSXS9Db3VudCAxPj4KZW5kb2JqCjMgMCBvYmoKPDwvVHlwZS9Q"
            "YWdlL01lZGlhQm94WzAgMCA1OTUgODQyXS9QYXJlbnQgMiAwIFIvUmVzb3Vy"
            "Y2VzPDwvRm9udDw8L0YxIDQgMCBSPj4+Pi9Db250ZW50cyA1IDAgUj4+CmVu"
            "ZG9iago0IDAgb2JqCjw8L1R5cGUvRm9udC9TdWJ0eXBlL1R5cGUxL0Jhc2VG"
            "b250L0hlbHZldGljYT4+CmVuZG9iago1IDAgb2JqCjw8L0xlbmd0aCA0ND4+"
            "CnN0cmVhbQpCVCAvRjEgMjQgVGYgNzAgNzcwIFRkIChBZHZQcmludCBQcm8p"
            "IFRqIEVUCmVuZHN0cmVhbQplbmRvYmoKeHJlZgowIDYKMDAwMDAwMDAwMCA2"
            "NTUzNSBmIAowMDAwMDAwMDEwIDAwMDAwIG4gCjAwMDAwMDAwNTMgMDAwMDAg"
            "biAKMDAwMDAwMDEwMyAwMDAwMCBuIAowMDAwMDAwMTY0IDAwMDAwIG4gCjAw"
            "MDAwMDAyMzYgMDAwMDAgbiAKdHJhaWxlcgo8PC9TaXplIDYvUm9vdCAxIDAg"
            "Uj4+CnN0YXJ0eHJlZgozODIKJSVFT0YK")


def boot():
    global PORT
    for cand in (PORT, PORT + 1, PORT + 2, PORT + 3):
        try:
            s = socket.socket()
            s.bind(("127.0.0.1", cand)); s.close()
            PORT = cand
            break
        except OSError:
            continue
    shutil.rmtree("/tmp/ap3518-hubdata", ignore_errors=True)
    os.makedirs("/tmp/ap3518-hubdata", exist_ok=True)
    advprint.CFG["data_dir"] = "/tmp/ap3518-hubdata"
    advprint.CFG["port"] = PORT
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True          # the LAN tab shows the ON card
    advprint.CFG["allowed_ips"] = ["*"]
    advprint.CFG["rules_mirror"] = [
        {"id": 1, "name": "Lab reports to the laser", "pattern":
         "*htncr.org/lab*", "type": "glob", "match": "url", "kind": "",
         "printer": "HP Laser 103 107 108", "action": "auto", "copies": 1,
         "on": True, "auto": True, "priority": 1},
        {"id": 2, "name": "Invoices straight to PDF", "pattern":
         "*invoice*", "type": "contains", "match": "url", "kind": "",
         "printer": "Microsoft Print to PDF", "action": "auto", "copies": 1,
         "on": True, "auto": True, "priority": 1},
        {"id": 3, "name": "Thermal receipts", "pattern": "*receipt*",
         "type": "glob", "match": "url", "kind": "",
         "printer": "XP-80C Thermal", "action": "auto", "copies": 1,
         "on": True, "auto": True, "priority": 1},
    ]
    advprint.db_init()
    advprint.RESUME_EVENT.clear()              # freeze: queue shots first
    advprint.start_worker()

    advprint.list_printers = lambda: [n for n, _s, _m in FLEET]
    advprint.list_printers_cached = lambda max_age=60.0: [n for n, _s, _m in FLEET]
    advprint.printers_status = lambda force=False: {n: st for n, st, _m in FLEET}
    advprint.printers_status_cached = lambda: {n: st for n, st, _m in FLEET}
    advprint.default_printer_cached = lambda: "HP Laser 103 107 108"

    def fake_print_file(path, kind="a4", printer="", *a, **k):
        return printer or "HP Laser 103 107 108"

    def fake_print_raw(data, printer="", *a, **k):
        return printer or "XP-80C Thermal"

    advprint.print_file = fake_print_file
    advprint.print_raw = fake_print_raw

    from http.server import ThreadingHTTPServer
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def post(body):
    req = urllib.request.Request(
        "http://127.0.0.1:%d/print" % PORT, data=json.dumps(body).encode(),
        headers={"X-AdvPrint-Token": advprint.CFG["token"],
                 "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read())


def main():
    httpd = boot()
    tok = advprint.CFG["token"]
    os.makedirs(OUT, exist_ok=True)

    # two hidden printers -> the grey card has rows (OneNote + Fax)
    advprint.printer_hide("OneNote (Desktop)", actor="guide")
    advprint.printer_hide("Fax", actor="guide")

    # a few INSTANT jobs -> real history rows
    for title, pr in (("Invoice 1042 - Greenline Ltd", "Microsoft Print to PDF"),
                      ("Lab Report - Patient 2291", "HP Laser 103 107 108"),
                      ("Receipt #128 - counter sale", "XP-80C Thermal"),
                      ("Monthly statement October", "Microsoft Print to PDF")):
        post({"title": title, "pdf_base64": TINY_PDF, "printer": pr,
              "queue": False, "dedupe": False})
    time.sleep(1.0)

    # two WAITING jobs -> the live queue has rows (worker frozen)
    post({"title": "Batch labels - aisle 4", "pdf_base64": TINY_PDF,
          "printer": "XP-80C Thermal", "queue": True, "dedupe": False})
    post({"title": "Prescription slip - room 12", "pdf_base64": TINY_PDF,
          "printer": "HP Laser 103 107 108", "queue": True, "dedupe": False})
    time.sleep(0.4)

    from playwright.sync_api import sync_playwright
    base = "http://127.0.0.1:%d" % PORT
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1180, "height": 780})
        pg.goto(base + "/ui?token=" + tok)
        pg.wait_for_timeout(2200)          # boot + first poll

        pg.screenshot(path=OUT + "/dashboard.png")

        pg.evaluate("showTab('queue')"); pg.wait_for_timeout(900)
        pg.screenshot(path=OUT + "/queue.png")

        pg.evaluate("showTab('printers')"); pg.wait_for_timeout(1100)
        pg.screenshot(path=OUT + "/printers.png")
        card = pg.query_selector("#hidePrintersCard")
        if card:
            card.scroll_into_view_if_needed(); pg.wait_for_timeout(350)
            card.screenshot(path=OUT + "/hidden.png")
        # v3.5.18 follow-up: WHERE the printer URL lives - the first
        # printer card with its queue-URL chip + COPY button
        pcard = pg.query_selector("#p-printers .pgrid .pcard")
        if pcard:
            pcard.scroll_into_view_if_needed(); pg.wait_for_timeout(350)
            pcard.screenshot(path=OUT + "/printer_url.png")
        # and the IPP QR dialog (the ipp:// + http:// addresses)
        pg.evaluate("openQR('ipp')"); pg.wait_for_timeout(900)
        qmod = pg.query_selector("#qrmodal") or pg.query_selector(
            ".modal:visible")
        if qmod:
            qmod.screenshot(path=OUT + "/qr_ipp.png")
        else:
            pg.screenshot(path=OUT + "/qr_ipp.png")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400)

        pg.evaluate("showTab('rules')"); pg.wait_for_timeout(700)
        pg.screenshot(path=OUT + "/rules.png")

        pg.evaluate("showTab('history')"); pg.wait_for_timeout(1100)
        pg.screenshot(path=OUT + "/history.png")

        pg.evaluate("showTab('lan')"); pg.wait_for_timeout(900)
        pg.screenshot(path=OUT + "/lan.png")

        pg.evaluate("showTab('extension')"); pg.wait_for_timeout(700)
        pg.screenshot(path=OUT + "/extension.png")

        # the phone portal
        pg.goto(base + "/send?token=" + tok)
        pg.wait_for_timeout(1200)
        pg.screenshot(path=OUT + "/send.png")
        b.close()

    advprint.RESUME_EVENT.set()            # thaw; nothing left to pick
    httpd.shutdown()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)))
    print("SHOTS DONE")


if __name__ == "__main__":
    main()
