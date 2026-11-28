#!/usr/bin/env python3
"""Debug the 2-variant hidden-card capture: compare box innerHTML across
polls and locate the differing pixels."""
import os
import shutil
import socket
import sys
import threading

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

PORT = 9393
FLEET = ["HP Laser 103 107 108", "XP-80C Thermal",
         "Microsoft Print to PDF", "Microsoft XPS Document Writer",
         "OneNote (Desktop)", "Fax"]
OUT = "/tmp/ap3518_blink"
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

for cand in (PORT, PORT + 1):
    try:
        s = socket.socket(); s.bind(("127.0.0.1", cand)); s.close()
        PORT = cand; break
    except OSError:
        continue

advprint.CFG["data_dir"] = "/tmp/ap3518-blinkdata"
shutil.rmtree("/tmp/ap3518-blinkdata", ignore_errors=True)
os.makedirs("/tmp/ap3518-blinkdata", exist_ok=True)
advprint.CFG["port"] = PORT
advprint.CFG["host"] = "127.0.0.1"
advprint.db_init()
advprint.RESUME_EVENT.set()
advprint.start_worker()
advprint.list_printers = lambda: list(FLEET)
advprint.list_printers_cached = lambda max_age=60.0: list(FLEET)
advprint.printers_status = lambda force=False: {n: "ready" for n in FLEET}
advprint.printers_status_cached = lambda: {n: "ready" for n in FLEET}
advprint.default_printer_cached = lambda: FLEET[0]
advprint.print_file = lambda *a, **k: (k.get("printer") or "")
advprint.print_raw = lambda *a, **k: ""

from http.server import ThreadingHTTPServer
httpd = ThreadingHTTPServer(("127.0.0.1", PORT), advprint.Handler)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
tok = advprint.CFG["token"]
advprint.printer_hide("OneNote (Desktop)", actor="dbg")
advprint.printer_hide("Fax", actor="dbg")

from playwright.sync_api import sync_playwright
base = "http://127.0.0.1:%d" % PORT
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    pg.goto(base + "/ui?token=" + tok)
    pg.wait_for_timeout(1600)
    pg.evaluate("showTab('printers')")
    pg.wait_for_timeout(1500)
    for i in range(4):
        html = pg.evaluate(
            "document.getElementById('hiddenPrintersBox').innerHTML")
        display = pg.evaluate(
            "document.getElementById('hiddenPrintersBox').style.display")
        key = pg.evaluate("String(_lastHiddenKey).slice(0, 60)")
        open(OUT + "/html-%d.txt" % i, "w").write("disp=%s\nkey=%s\n%s"
                                                 % (display, key, html))
        card = pg.query_selector("#hidePrintersCard")
        card.screenshot(path=OUT + "/card-%d.png" % i)
        if i < 3:
            pg.evaluate("poll()")
            pg.wait_for_timeout(1200)
    b.close()
httpd.shutdown()
import hashlib
sigs = [hashlib.sha256(open(OUT + "/card-%d.png" % i, "rb").read())
        .hexdigest() for i in range(4)]
print("sigs:", sigs)
for i in range(4):
    print(i, open(OUT + "/html-%d.txt" % i).readline().strip(),
          open(OUT + "/html-%d.txt" % i).readlines()[1].strip())
