#!/usr/bin/env python3
"""v3.5.19 release smoke - boots the REAL hub and probes the release.

v3.5.19 = the 3.5.18 code + the guide/ installer polish, exactly as
the owner ordered:
  (1) THE MODERN VERSION-FREE GUIDE: /docs renders the owner's modern
      design (gradient hero + product illustration, glass top bar,
      start cards, About panel, collapsible address grid, window-
      framed screenshots, section rail, pager) and is a FRESH document
      with NO version info anywhere - no version badge/title, no
      release talk, no "(v3.5.x)" annotations, NO release-notes
      section (/docs/release-notes now answers the friendly 404).
  (2) THE INSTALL-COMPLETE FLOW 1-RUN 2-OPEN-THE-GUIDE: the setup
      finish page carries BOTH steps as checkboxes (both ticked by
      default) - Run starts the hub, Open-the-guide opens
      http://127.0.0.1:9235/docs (the guide the hub itself serves).
  (3) THE CONSOLE MATCHES: the About panel lost the stale
      "Release notes" button, the offline quick-start fallback lost
      its version-notes section.

This smoke proves it on the real HTTP server, no printer and no
browser needed. Run:  python3 scripts/smoke_v3519.py
"""
import base64
import http.client
import json
import os
import re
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

V = "3.5.19"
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
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3519-")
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
    check("health version 3.5.19",
          code == 200 and str(h.get("version", "")) == V,
          repr(h.get("version")))

    # ---- (carried) the change-only hidden card lives in the UI ----
    code, _h, ui = get(base, "/ui", tok=tok)
    ui = ui.decode("utf-8", "replace")
    check("/ui serves the ONE UI", code == 200 and "hiddenPrintersBox" in ui)
    check("/ui carries the change-only render guard (no blink)",
          "var _lastHiddenKey = null;" in ui and
          'if (key === _lastHiddenKey && '
          'box.style.display !== "none") return;' in ui)
    check("/ui stat card is v3.5.19",
          '<div class="v">v3.5.19</div>' in ui)
    check("/ui About panel has NO stale Release notes button",
          'Release notes</button>' not in ui and
          'openDocs("d-notes")' not in ui)

    # ---- (carried) the compact locked preview ----
    long_title = ("127.0.0.1:9235/jobs/167/file?view=1&token="
                  "mPz5HFOsB9xaJ36isQ7kDfjaaNrERnXs-extra-tail")
    code, body = post(base, "/print", {
        "title": long_title,
        "pdf_base64": base64.b64encode(MIN_PDF).decode(),
        "printer": "HP Laser 103 107 108", "queue": False}, tok=tok)
    check("POST /print with the long URL title", code == 200, body[:120])
    jid = json.loads(body)["job_id"]
    deadline = time.time() + 8
    st = None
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

    # ---- (1) the MODERN VERSION-FREE guide ----
    code, hdr, docs = get(base, "/docs?token=" + tok)
    docs = docs.decode("utf-8", "replace")
    check("/docs serves the fresh guide (text/html)",
          code == 200 and hdr.get("Content-Type", "").startswith(
              "text/html"))
    n_imgs = docs.count("data:image/jpeg;base64,")
    check("the guide carries EIGHTEEN real screenshots inline",
          n_imgs == 18, "found %d" % n_imgs)
    check("the guide is VERSION-FREE (no version number anywhere)",
          not re.search(r"3\.5\.\d", docs) and
          not re.search(r"[Vv]ersion 3\.", docs) and
          "EVERY release" not in docs)
    check("the guide title is the fresh professional one",
          "<title>AdvPrint Pro - Full Guide</title>" in docs)
    check("the modern design surfaces are in (owner's design)",
          all(s in docs for s in ('class="badge"', 'class="scard"',
                                  'class="about">', '<details class="addr">',
                                  'class="hero-art"', 'class="topbar"',
                                  "figure.shot::before", ".pg.next")))
    check("the guide carries NO release-notes surface",
          "release-notes" not in docs and 'id="d-notes"' not in docs)
    for anchor in ("d-quick", "d-install", "d-print", "d-lan", "d-ipp",
                   "d-send", "d-security", "d-trouble", "d-api", "files"):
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
    check("the guide's Quick start documents 1-Run 2-Open-the-guide",
          "1. Run" in docs and "2. Open the guide" in docs and
          "When Setup finishes" in docs)
    # the repo guide file is regenerated from the same content
    repo = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
    rb = open(repo, encoding="utf-8").read()
    check("docs/AdvPrint-Pro-Full-Guide.html is the SAME fresh guide",
          os.path.exists(repo) and
          rb.count("data:image/jpeg;base64,") == 18 and
          "<title>AdvPrint Pro - Full Guide</title>" in rb and
          not re.search(r"3\.5\.\d", rb) and "@@PORT@@" not in rb)

    # ---- (2) the installer 1-Run 2-Open-the-guide finish flow ----
    nsi = open(os.path.join(ROOT, "installer", "setup.nsi"),
               encoding="utf-8").read()
    check("the finish page carries 1. Run AdvPrint Pro",
          'MUI_FINISHPAGE_RUN_TEXT "1. Run AdvPrint Pro' in nsi and
          '!define MUI_FINISHPAGE_RUN_FUNCTION "LaunchHub"' in nsi)
    check("the finish page carries 2. Open the full guide -> /docs",
          ("!define MUI_FINISHPAGE_SHOWREADME" in nsi and
           'MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
           'http://127.0.0.1:9235/docs"' in nsi and
           '!define MUI_FINISHPAGE_SHOWREADME_FUNCTION "OpenGuide"' in nsi and
           'ExecShell "open" "http://127.0.0.1:9235/docs"' in nsi))
    check("still NO extra installed old-file link",
          "guide (A to Z).lnk" not in nsi)

    # ---- (1b) every guide section has its own address ----
    for slug in ("lan-sharing", "windows-11", "windows-10", "macos",
                 "linux", "android", "iphone", "rules", "quick-start"):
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
    code, hdr, body = get_any(base, "/docs/release-notes?token=" + tok)
    nb2 = body.decode("utf-8", "replace")
    check("/docs/release-notes is a friendly 404 now (no section)",
          code == 404 and "no such guide section" in nb2.lower() and
          "/docs/quick-start" in nb2)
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
