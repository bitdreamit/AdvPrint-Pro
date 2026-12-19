#!/usr/bin/env python3
"""v3.5.38 guide shots - the PRINTER TYPES + TYPE ROUTES UI.

Same technique as shoot_v3519.py: boots the GENUINE hub (real Handler,
OS print backends stubbed), a realistic printer fleet with the owner's
own machines (HP Laser = All/default, ZDesigner ZD230 = ZPL, XP-58 =
Text/ESC-POS, Microsoft Print to PDF = PDF), sets CFG["type_routes"]
(the ONE source of truth), then drives the console with Playwright and
captures:
  printers_types.png - the whole Printers tab (Type selects on cards +
                       the TYPE ROUTES card below the grid)
  type_routes.png    - the TYPE ROUTES card close-up
  zebra_card.png     - one printer card close-up (Type select = ZPL)

Output: /tmp/ap3538_shots/*.png
"""
import os
import shutil
import socket
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

OUT = "/tmp/ap3538_shots"
PORT = 9235

FLEET = [
    ("HP Laser 103 107 108", "ready"),
    ("ZDesigner ZD230-203dpi ZPL", "ready"),
    ("XP-58 Thermal", "ready"),
    ("Microsoft Print to PDF", "ready"),
]

ROUTES = [
    {"kind": "zpl", "printer": "ZDesigner ZD230-203dpi ZPL"},
    {"kind": "text", "printer": "XP-58 Thermal"},
    {"kind": "pdf", "printer": "Microsoft Print to PDF"},
]

# blank the status-bar version badge in the CAPTURED frame only
# (evergreen screenshots - the guide carries no version info)
BLANK_VERSION = """
(function(){
  var sb = document.querySelectorAll(".statusbar .sb-pane");
  if (sb[9]) sb[9].innerHTML = "<b>Printing Hub</b> \\u00b7 Bit Dream IT";
})();
"""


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
    shutil.rmtree("/tmp/ap3538-hubdata", ignore_errors=True)
    os.makedirs("/tmp/ap3538-hubdata", exist_ok=True)
    advprint.CFG["data_dir"] = "/tmp/ap3538-hubdata"
    advprint.CFG["port"] = PORT
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = False
    advprint.CFG["ipp_mdns"] = False
    advprint.CFG["allowed_ips"] = ["*"]
    advprint.CFG["type_routes"] = ROUTES
    advprint.db_init()
    advprint.RESUME_EVENT.clear()
    advprint.start_worker()

    names = [n for n, _s in FLEET]
    advprint.list_printers = lambda: names
    advprint.list_printers_cached = lambda max_age=60.0: names
    advprint.printers_status = lambda force=False: {
        n: st for n, st in FLEET}
    advprint.printers_status_cached = lambda max_age=60.0: {
        n: st for n, st in FLEET}
    advprint.default_printer_cached = lambda max_age=60.0: names[0]

    from http.server import ThreadingHTTPServer
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    boot()
    tok = advprint.CFG["token"]
    os.makedirs(OUT, exist_ok=True)
    from playwright.sync_api import sync_playwright
    base = "http://127.0.0.1:%d" % PORT
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1180, "height": 1750})
        pg.goto(base + "/ui?token=" + tok)
        pg.wait_for_timeout(2400)          # boot + first poll
        pg.evaluate(BLANK_VERSION); pg.wait_for_timeout(150)

        pg.evaluate("showTab('printers')"); pg.wait_for_timeout(1200)
        pg.evaluate(BLANK_VERSION); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT + "/printers_types.png",
                      full_page=True)

        card = pg.query_selector("#typeRoutesCard")
        if card:
            card.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
            pg.evaluate(BLANK_VERSION); pg.wait_for_timeout(120)
            card.screenshot(path=OUT + "/type_routes.png")

        zc = pg.query_selector("#p-printers .pgrid .pcard:nth-child(2)")
        if zc:
            zc.scroll_into_view_if_needed(); pg.wait_for_timeout(350)
            pg.evaluate(BLANK_VERSION); pg.wait_for_timeout(120)
            zc.screenshot(path=OUT + "/zebra_card.png")

        b.close()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)))


if __name__ == "__main__":
    main()
