#!/usr/bin/env python3
"""v3.5.40 guide shots - the RAW DIAG PANEL v2 + THE RAW VIEWER.

Same technique as shoot_v3538.py: boots the GENUINE hub (real Handler,
OS print backends stubbed) with the owner's own fleet, seeds two
PRINTED "Sample label" RAW rows (the ZD230 case from 2026-12-19), and
stubs winspool_printer_diag with the owner's EXACT diagnosis numbers
(RAW accepted yes, 4 jobs stuck, ports USB001/USB003/USB005/USB006 -
the stale-port case). Playwright then:
  - clicks the Zebra card's RAW diag button and captures the panel
    (queue jobs with their pages printed, the port list, the
    stalled-queue verdict, Purge stuck jobs / Resume queue buttons),
  - opens the history RAW row's eye button (/jobs/<id>/file?text=1)
    and captures the RAW DATA viewer (glance chips + highlighted ZPL).

Output: /tmp/ap3540_shots/diag_panel_v2.png + raw_viewer.png
"""
import os
import shutil
import socket
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

OUT = "/tmp/ap3540_shots"
DATA = "/tmp/ap3540-hubdata"
PORT = 9235

FLEET = [
    ("HP Laser 103 107 108", "ready"),
    ("ZDesigner ZD230-203dpi ZPL", "ready"),
    ("XP-58 Thermal", "ready"),
    ("Microsoft Print to PDF", "ready"),
]

ZPL = ("^XA^CI28^PW609^LL304^SD12^FO40,40^A0N,30,30^FDSample label^FS"
       "^FO40,80^BY2^BCN,80,Y,N,N^FDABC-12345^FS^FO40,180^A0N,24,24"
       "^FDBit Dream IT - tube 7^FS^PQ02,0,0,N^XZ")

# The owner's 2026-12-19 AW diagnosis numbers, verbatim - the STALLED
# QUEUE case (RAW accepted, jobs sitting, stale USB port). The hints
# are what the REAL ladder produces for exactly these facts.
DIAG = {
    "ok": True, "printer": "ZDesigner ZD230-203dpi ZPL",
    "platform": "windows",
    "driver": "ZDesigner ZD230-203dpi ZPL",
    "driver_version": "0.409.8312.13950", "driver_date": "",
    "port": "USB005", "processor": "winprint", "datatype": "RAW",
    "datatypes": ["RAW", "RAW [FF appended]", "RAW [FF auto]",
                  "NT EMF 1.003", "NT EMF 1.006", "NT EMF 1.007",
                  "NT EMF 1.008", "TEXT", "XPS2GDI"],
    "raw_ok": True,
    "attributes": ["local"], "status": [],
    "jobs": 4, "user": "Admin",
    "queue_jobs": [
        {"id": 56, "doc": "Sample label", "status": "printing",
         "pages_printed": 0, "pages_total": 1},
        {"id": 55, "doc": "Sample label", "status": "printing",
         "pages_printed": 0, "pages_total": 1},
        {"id": 54, "doc": "Sample label", "status": "spooling",
         "pages_printed": 0, "pages_total": 1},
        {"id": 53, "doc": "Sample label", "status": "queued",
         "pages_printed": 0, "pages_total": 1}],
    "ports": [
        {"name": "USB001", "desc": "USB Virtual Printer Port"},
        {"name": "USB003", "desc": "USB Virtual Printer Port"},
        {"name": "USB005", "desc": "USB Virtual Printer Port"},
        {"name": "USB006", "desc": "USB Virtual Printer Port"}],
    "hints": [
        "the queue ACCEPTED the RAW job (4 spooled) but it is NOT"
        " draining to port USB005 (USB ports on this PC: USB001,"
        " USB003, USB005, USB006 - if a HIGHER-numbered one than USB005"
        " appeared, the device moved and THIS queue points at the stale"
        " port) - retick the port: Printer properties > Ports > tick"
        " the port the device is on NOW (unplug + re-plug the USB cable"
        " and watch which port lights up), then Purge the stuck jobs"
        " and send a fresh label; Browser Print keeps working because"
        " it talks to the device directly over USB",
        "still stalled? cancel the head job in 'See what's printing'"
        " (or click Purge stuck jobs in this panel), untick 'Enable"
        " bidirectional support' on the Ports tab (the status monitor"
        " can stall the port), try 'Print directly to the printer'"
        " (Advanced tab), restart the Print Spooler service +"
        " power-cycle the printer - guide 8.1: /docs/raw-denied",
        "Zebra Browser Print still prints because it drives the printer"
        " through its own service - the hub prints through the Windows"
        " spooler on purpose; fix the queue above and both tools work"
        " side by side (the hub's RAW listener already avoids port"
        " 9100)"],
}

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
    shutil.rmtree(DATA, ignore_errors=True)
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(os.path.join(DATA, "jobs"), exist_ok=True)
    advprint.CFG["data_dir"] = DATA
    advprint.CFG["port"] = PORT
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = False
    advprint.CFG["ipp_mdns"] = False
    advprint.CFG["allowed_ips"] = ["*"]

    # two PRINTED Sample-label RAW rows - the owner's history #55/#56
    prn = os.path.join(DATA, "jobs", "20261219_1712_Sample-label.prn")
    with open(prn, "w", newline="") as fh:
        fh.write(ZPL)
    advprint.db_init()
    for title in ("Sample label", "Sample label-reprint"):
        advprint.db_add("raw", title, "ZDesigner ZD230-203dpi ZPL", 1,
                        prn, "extension", "127.0.0.1", status="printed",
                        duration_ms=210)

    # stub the OS layer + the diagnosis (the owner's verbatim numbers)
    names = [n for n, _s in FLEET]
    advprint.list_printers = lambda: names
    advprint.list_printers_cached = lambda max_age=60.0: names
    advprint.printers_status = lambda force=False: {
        n: st for n, st in FLEET}
    advprint.printers_status_cached = lambda max_age=60.0: {
        n: st for n, st in FLEET}
    advprint.default_printer_cached = lambda max_age=60.0: names[0]
    advprint.winspool_printer_diag = lambda name: dict(DIAG)

    advprint.RESUME_EVENT.clear()
    advprint.start_worker()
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
        pg = b.new_page(viewport={"width": 1180, "height": 1000})
        pg.goto(base + "/ui?token=" + tok)
        pg.wait_for_timeout(2400)          # boot + first poll
        pg.evaluate(BLANK_VERSION); pg.wait_for_timeout(150)

        # ---- shot 1: the RAW diag panel v2 (the stalled queue) ----
        pg.evaluate("showTab('printers')"); pg.wait_for_timeout(900)
        pg.evaluate("""
          (function(){
            var btn = document.querySelector('#p-printers .pgrid' +
              ' .pcard:nth-child(2) [data-rawdiag]');
            if (btn) btn.click();
          })();""")
        pg.wait_for_timeout(1100)
        box = pg.query_selector("#rawdiagbox > div")
        if box:
            box.screenshot(path=OUT + "/diag_panel_v2.png")
            print("shot diag_panel_v2.png", flush=True)
        else:
            print("WARN: no #rawdiagbox", flush=True)
        pg.evaluate("(function(){var o=document.getElementById"
                    "('rawdiagbox'); if(o) o.remove();})();")

        # ---- shot 2: the RAW DATA viewer (the eye button target) ----
        pg.goto(base + "/jobs/1/file?text=1&token=" + tok)
        pg.wait_for_timeout(900)
        pg.screenshot(path=OUT + "/raw_viewer.png")
        print("shot raw_viewer.png", flush=True)
        b.close()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)))


if __name__ == "__main__":
    main()
