#!/usr/bin/env python3
"""v3.5.18 release smoke - boots the REAL hub and probes the release.

v3.5.18 = the 3.5.17 code + THREE owner-ordered fixes:
  (1) the grey Hidden-printers card renders CHANGE-ONLY (no more
      per-poll blink - the DOM write is skipped when the list is
      unchanged, the slide-in animation only plays on a real change);
  (2) the locked History preview (?view=1) shrinks to ONE compact
      bar - job details in the <title> + one muted line (long title
      ellipsized with the tooltip) - while every v3.5.13 lock
      guarantee stays;
  (3) THE GUIDE REBUILT INSIDE THE PRODUCT: /docs serves the new
      A-to-Z guide with NINE real screenshots inline (data URIs),
      the console Docs modal loads the live page in an iframe, the
      installer finish-page + Start-menu old-guide links are gone.

This smoke proves on the real HTTP server, no printer and no browser
needed. Run:  python3 scripts/smoke_v3518.py
"""
import base64
import http.client
import json
import os
import socket
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.18"
OK, FAIL = [], []

STUB = ["Microsoft Print to PDF", "HP Laser 103 107 108",
        "OneNote (Desktop)", "Fax", "Microsoft XPS Document Writer"]

MIN_PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
           b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
           b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 100]>>endobj\n"
           b"trailer<</Root 1 0 R>>\n%%EOF\n")


def check(name, cond, extra=""):
    (OK if cond else FAIL).append(name + (" :: " + extra if extra and not cond else ""))
    print(("  [OK]   " if cond else "  [FAIL] ") + name +
          ("" if cond else "  " + extra))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def get(base, path, tok=None):
    url = base + path
    req = urllib.request.Request(url)
    if tok and "token=" not in path:
        req.add_header("X-AdvPrint-Token", tok)
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.getcode(), dict(r.headers), r.read()


def get_any(base, path, tok=None):
    """get() that tolerates non-2xx answers (the friendly 404 page
    of a mistyped docs slug IS the thing being tested)."""
    try:
        return get(base, path, tok=tok)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()


def post(base, path, body, tok=None):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(),
                                 method="POST")
    req.add_header("Content-Type", "application/json")
    if tok:
        req.add_header("X-AdvPrint-Token", tok)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3518-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.printers_status = lambda force=False: {
        n: "ready" for n in STUB}
    advprint.print_file = lambda path, kind="a4", printer="", *a, **k: \
        (printer or "Stub")
    advprint.print_raw = lambda data, printer="", *a, **k: printer or "Stub"
    advprint.db_init()
    advprint.RESUME_EVENT.set()
    advprint.start_worker()
    advprint.list_printers = lambda: list(STUB)
    advprint.list_printers_cached = lambda max_age=0.0: list(STUB)
    advprint.printers_status_cached = lambda: {n: "ready" for n in STUB}
    advprint.default_printer_cached = lambda: "HP Laser 103 107 108"

    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % port
    tok = advprint.CFG["token"]
    print("== AdvPrint Pro v%s smoke on %s ==" % (V, base))

    # ---- version ----
    code, hdr, body = get(base, "/health")
    h = json.loads(body.decode())
    check("health version 3.5.18",
          code == 200 and str(h.get("version", "")) == V,
          repr(h.get("version")))

    # ---- (1) the change-only hidden card lives in the served UI ----
    code, _h, ui = get(base, "/ui", tok=tok)
    ui = ui.decode("utf-8", "replace")
    check("/ui serves the ONE UI", code == 200 and "hiddenPrintersBox" in ui)
    check("/ui carries the change-only render guard (no blink)",
          "var _lastHiddenKey = null;" in ui and
          'if (key === _lastHiddenKey && '
          'box.style.display !== "none") return;' in ui)
    check("/ui stat card is v3.5.18",
          '<div class="v">v3.5.18</div>' in ui)

    # ---- (2) the compact locked preview ----
    long_title = ("127.0.0.1:9235/jobs/167/file?view=1&token="
                  "mPz5HFOsB9xaJ36isQ7kDfjaaNrERnXs-extra-tail")
    code, body = post(base, "/print", {
        "title": long_title,
        "pdf_base64": base64.b64encode(MIN_PDF).decode(),
        "printer": "HP Laser 103 107 108", "queue": False}, tok=tok)
    check("POST /print with the long URL title", code == 200, body[:120])
    jid = json.loads(body)["job_id"]
    deadline = time.time() + 8
    while time.time() < deadline:
        st = (advprint.db_get(jid) or {}).get("status")
        if st in ("printed", "saved"):
            break
        time.sleep(0.05)
    check("the job finished (printed/saved)", st in ("printed", "saved"), st)
    code, hdr, page = get(base, "/jobs/%d/file?view=1&token=%s"
                          % (jid, tok))
    page = page.decode("utf-8", "replace")
    check("?view=1 answers the locked HTML page",
          code == 200 and "VIEW LOCKED" in page and
          hdr.get("Content-Type", "").startswith("text/html"))
    check("the details are in the <title> (compact preview)",
          "<title>Job #%d - " % jid in page and
          "(HP Laser 103 107 108, " in page)
    check("the old second meta strip is GONE",
          '<div class="meta">' not in page and
          "open the raw PDF in the browser viewer" not in page)
    check("the long title is ellipsized with the full tooltip",
          'class="t" title="' in page and "..." in page.split("</title>")[1])
    check("the lock still answers every print attempt",
          "window.print=function(){say();}" in page and
          "Use the Reprint button in the History tab." in page and
          "Content-Security-Policy" in str(hdr))

    # ---- (3) the guide rebuilt inside the product ----
    code, hdr, docs = get(base, "/docs?token=" + tok)
    docs = docs.decode("utf-8", "replace")
    check("/docs serves the rebuilt guide (text/html)",
          code == 200 and hdr.get("Content-Type", "").startswith(
              "text/html"))
    n_imgs = docs.count("data:image/jpeg;base64,")
    check("the guide carries EIGHTEEN real screenshots / illustrated "
          "dialogs inline",
          n_imgs == 18, "found %d" % n_imgs)
    check("the guide announces itself as inside-the-product + current",
          "lives INSIDE your hub" in docs and
          "rebuilt with EVERY release" in docs and V in docs)
    for anchor in ("d-quick", "d-install", "d-print", "d-lan", "d-ipp",
                   "d-send", "d-security", "d-trouble", "d-api", "d-notes"):
        check("guide anchor #%s present" % anchor,
              'id="%s"' % anchor in docs)
    check("guide documents Hide Printers + the manual no-load mode",
          "Fully manual" in docs and "zero background load" in docs)
    check("guide keeps the Developer API section (9a-9e)",
          'id="devapi"' in docs and "9a." in docs and "9e." in docs)
    check("guide documents every console tab",
          all(a in docs for a in ("tab-dashboard", "tab-queue",
                                  "tab-printers", "tab-rules",
                                  "tab-history")))
    # the repo guide file is regenerated from the same content
    repo = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
    rb = open(repo, encoding="utf-8").read()
    check("docs/AdvPrint-Pro-Full-Guide.html is the SAME guide "
          "(18 shots)",
          os.path.exists(repo) and
          rb.count("data:image/jpeg;base64,") == 18 and V in rb)
    check("the installer has NO extra old-guide link (carried owner fix)",
          "MUI_FINISHPAGE_SHOWREADME" not in
          open(os.path.join(ROOT, "installer", "setup.nsi"),
               encoding="utf-8").read())

    # ---- (3b) every guide section has its own address (v3.5.18
    #      follow-up: /docs/<slug> + /content/<slug>) ----
    for slug in ("lan-sharing", "windows-11", "windows-10", "macos",
                 "linux", "android", "iphone", "rules"):
        code, hdr, body = get(base, "/docs/%s?token=%s" % (slug, tok))
        body = body.decode("utf-8", "replace")
        check("/docs/%s opens the guide at its own address" % slug,
              code == 200 and "doc-flash" in body and
              'id="d-ipp"' in body)
    code, hdr, body = get(base, "/content/windows-11?token=" + tok)
    check("/content/<slug> answers the same page",
          code == 200 and "IPP Device" in
          body.decode("utf-8", "replace"))
    code, hdr, body = get_any(base, "/docs/nope-not-here?token=" + tok)
    nb = body.decode("utf-8", "replace")
    check("a mistyped slug gets the friendly address list",
          code == 404 and "no such guide section" in nb.lower() and
          "/docs/lan-sharing" in nb)
    check("the connect walkthrough is in the guide",
          "Default Print Service" in docs and "IPP Device" in docs and
          "Select Printer" in docs and "Enter device URI" in docs)

    # ---- hidden printers: the 3.5.17 surface still works ----
    code, body = post(base, "/printers/hide", {"name": "OneNote (Desktop)"},
                      tok=tok)
    check("POST /printers/hide", code == 200, body[:120])
    code, body = post(base, "/printers/hide", {"name": "Fax"}, tok=tok)
    check("POST /printers/hide (second)", code == 200, body[:120])
    code, _h, body = get(base, "/printers", tok=tok)
    names = [p["name"] for p in json.loads(body)["printers"]]
    check("GET /printers filters the hidden ones",
          "OneNote (Desktop)" not in names and "Fax" not in names,
          repr(names))
    code, _h, body = get(base, "/printers?all=1", tok=tok)
    d = json.loads(body)
    hid = {p["name"]: p for p in d["printers"] if p.get("hidden")}
    check("?all=1 marks the hidden rows STATICALLY (no ipp_queue)",
          set(hid) == {"OneNote (Desktop)", "Fax"} and
          all(p["status"] == "hidden" and "ipp_queue" not in p
              for p in hid.values()), repr(hid))
    # still printable by exact name (unknown printers never block)
    code, body = post(base, "/print", {
        "title": "hidden-by-name",
        "pdf_base64": base64.b64encode(MIN_PDF).decode(),
        "printer": "Fax", "queue": False}, tok=tok)
    check("a job naming a HIDDEN printer still prints",
          code == 200, body[:120])

    # ---- console modal: the live /docs iframe ----
    check("the Docs modal loads the LIVE guide (iframe) + fallback",
          'id="docs-frame"' in ui and
          "BASE + \"/docs?token=\" + encodeURIComponent(TOKEN)" in ui and
          "function docsHtml()" in ui)

    httpd.shutdown()
    print("")
    print("smoke v%s: %d OK, %d FAIL" % (V, len(OK), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)
    print("SMOKE OK")


if __name__ == "__main__":
    main()
