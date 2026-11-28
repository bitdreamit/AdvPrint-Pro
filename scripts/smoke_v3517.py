#!/usr/bin/env python3
"""v3.5.17 release smoke - boots the REAL hub and probes the release.

v3.5.17 is the clean v3.5.16 code + ONE feature: HIDE PRINTERS (the
printer-section disable option the owner ordered, choices: lists
only - card + hidden row - one-click preset - full release). This
smoke proves on the real HTTP server, no printer and no browser
needed:

  - /health reports 3.5.17;
  - GET /printers drops a hidden printer; GET /printers?all=1 marks
    hidden:true/false and carries hidden_printers + hidden_max;
  - POST /printers/hide + /show + /hide-preset round-trip (idempotent,
    readable errors, audited printers.hidden / printers.hide_preset);
  - a hidden printer's IPP queue name stops resolving (generic
    landing page) while the visible one keeps its own page;
  - a hidden printer STILL PRINTS by exact name (enqueue + /print);
  - the config.json round-trip (0600) + the HARD cap 64;
  - the served /ui (embedded ONE UI) has the v3.5.17 stat card, the
    Hide buttons, the grey Hidden printers card + the one-click
    "Hide common virtuals (PDF / XPS / OneNote / Fax)" preset;
  - every v3.5.16/v3.5.13/v3.5.12/v3.5.11 carried guarantee still
    holds (no share_ip surface, locked history view, updates.xml,
    ext_prefs mirror round-trip, Referrer-Policy, config 0600 /
    dir 0700, chunked pre-auth gate).

Run:  python3 scripts/smoke_v3517.py
"""
import http.client
import json
import os
import socket
import stat
import sys
import tempfile
import threading
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.17"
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
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3517-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.printers_status = lambda force=False: {
        n: "ready" for n in STUB}
    advprint.print_file = lambda *a, **k: (a and k.get("printer")) or "Stub"
    advprint.print_raw = lambda data, printer="", **k: printer or "Stub"
    advprint.db_init()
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

    # ---- version + carried headers ----
    code, hdr, body = get(base, "/health")
    check("health answers", code == 200)
    check("Referrer-Policy on /health (v3.5.11 kept)",
          hdr.get("Referrer-Policy") == "no-referrer")
    h = json.loads(body.decode())
    check("health version 3.5.17",
          str(h.get("version", "")) == V, repr(h.get("version")))

    # ---- the v3.5.14/15 IP surface is still GONE ----
    code, body = post(base, "/config", {"share_ip_lock": "192.168.1.200"},
                      tok=tok)
    check("POST /config share_ip_lock -> 400 unknown key (carried)",
          code == 400 and b"unknown config key" in body,
          "%s %s" % (code, body[:120]))
    code, body = post(base, "/share/ip/retry", {}, tok=tok)
    check("POST /share/ip/retry -> 404 (carried removal)",
          code == 404, str(code))

    # ---- the NEW printers_hidden config key ----
    code, body = post(base, "/config",
                      {"printers_hidden": ["Fax", "  OneNote (Desktop)  ",
                                           "OneNote (Desktop)", ""]},
                      tok=tok)
    check("POST /config printers_hidden dedupes+trims",
          code == 200 and advprint.CFG["printers_hidden"] ==
          ["Fax", "OneNote (Desktop)"], body[:150])
    # bulk import is truncated to the HARD cap 64
    big = ["Bulk %02d" % i for i in range(80)]
    code, body = post(base, "/config", {"printers_hidden": big}, tok=tok)
    check("POST /config bulk import capped at 64",
          code == 200 and len(advprint.CFG["printers_hidden"]) == 64,
          str(len(advprint.CFG.get("printers_hidden") or [])))
    post(base, "/config", {"printers_hidden": []}, tok=tok)

    # ---- the ONE-click preset hides exactly the virtuals ----
    code, body = post(base, "/printers/hide-preset", {}, tok=tok)
    d = json.loads(body.decode())
    check("POST /printers/hide-preset hid 4 virtuals",
          code == 200 and d.get("ok") and
          sorted(d.get("hidden_now") or []) == sorted(
              ["Microsoft Print to PDF", "OneNote (Desktop)", "Fax",
               "Microsoft XPS Document Writer"]),
          body[:180])
    check("preset message is readable",
          "hid 4 virtual printer" in (d.get("message") or ""),
          repr(d.get("message")))

    # ---- hidden printers leave GET /printers ----
    code, hdr, body = get(base, "/printers", tok=tok)
    names = [p.get("name") for p in json.loads(body.decode())["printers"]]
    check("GET /printers drops every hidden printer",
          "Microsoft Print to PDF" not in names and "Fax" not in names
          and "HP Laser 103 107 108" in names, repr(names))
    check("plain view hides the hidden list (picker-safe)",
          json.loads(body.decode()).get("hidden_printers") == [])

    # ---- ?all=1 - the Printers tab view ----
    code, hdr, body = get(base, "/printers?all=1", tok=tok)
    d = json.loads(body.decode())
    hid = {p.get("name"): p.get("hidden") for p in d["printers"]}
    check("?all=1 marks hidden:true on hidden printers",
          hid.get("Microsoft Print to PDF") is True and
          hid.get("Fax") is True and
          hid.get("HP Laser 103 107 108") is False, repr(hid))
    check("?all=1 carries hidden_printers + hidden_max=64",
          sorted(d.get("hidden_printers") or []) == sorted(
              ["Microsoft Print to PDF", "OneNote (Desktop)", "Fax",
               "Microsoft XPS Document Writer"])
          and d.get("hidden_max") == 64, repr(d.get("hidden_printers")))
    _im = {p.get("name"): p for p in d["printers"]}
    _hi = _im.get("Microsoft Print to PDF") or {}
    _vi = _im.get("HP Laser 103 107 108") or {}
    check("?all=1 hidden item answers STATICALLY (status hidden, no"
          " ipp_queue/ipp_path - ZERO load calls)",
          _hi.get("status") == "hidden" and "ipp_queue" not in _hi
          and "ipp_path" not in _hi, repr(_hi))
    check("?all=1 visible item keeps its live status + queue URL",
          _vi.get("status") == "ready" and "ipp_queue" in _vi,
          repr(_vi))

    # ---- hide / show endpoints (idempotent + readable) ----
    code, body = post(base, "/printers/hide", {"name": "Fax"}, tok=tok)
    d = json.loads(body.decode())
    check("POST /printers/hide idempotent 'already hidden'",
          code == 200 and d.get("ok") and
          "already hidden" in (d.get("message") or ""), body[:150])
    code, body = post(base, "/printers/hide", {"name": "   "}, tok=tok)
    check("POST /printers/hide empty name -> readable 400",
          code == 400 and "empty" in body.decode(), body[:150])
    code, body = post(base, "/printers/show", {"name": "Fax"}, tok=tok)
    d = json.loads(body.decode())
    check("POST /printers/show brings it back",
          code == 200 and d.get("ok") and
          "Fax" not in (d.get("hidden_printers") or []), body[:150])
    # a FRESH hide + show through the endpoint (an idempotent re-hide
    # returns early and audits nothing - by design) -> both audit rows
    post(base, "/printers/hide", {"name": "HP Laser 103 107 108"},
         tok=tok)
    post(base, "/printers/show", {"name": "HP Laser 103 107 108"},
         tok=tok)

    # ---- still printable by name ----
    job_id, _dup = advprint.enqueue_print(
        "pdf", "smoke-hidden-by-name.pdf", MIN_PDF,
        printer="OneNote (Desktop)", dedupe=False,
        origin_ip="127.0.0.1", site="local")
    j = advprint.db_get(int(job_id))
    check("a HIDDEN printer still accepts jobs by exact name",
          bool(j) and j.get("printer") == "OneNote (Desktop)",
          repr(j and j.get("printer")))
    code, body = post(base, "/print",
                      {"title": "smoke-hidden-http",
                       "pdf_base64": "JVBERi0xLjQK",
                       "printer": "OneNote (Desktop)"}, tok=tok)
    check("POST /print with a hidden printer name still works",
          code == 200 and json.loads(body.decode()).get("ok"),
          "%s %s" % (code, body[:120]))

    # ---- the queue name stops resolving ----
    code, hdr, body = get(base, "/ipp/print/OneNote%20%28Desktop%29")
    page = body.decode("utf-8", "replace")
    check("hidden printer's IPP queue answers the GENERIC page",
          code == 200 and "IPP queue &ldquo;" not in page
          and "AdvPrint Pro" in page, str(code))
    code, hdr, body = get(base, "/ipp/print/HP%20Laser%20103%20107%20108")
    page = body.decode("utf-8", "replace")
    check("visible printer's IPP queue keeps its OWN page",
          code == 200 and "IPP queue &ldquo;" in page, str(code))

    # ---- the audit trail ----
    code, hdr, body = get(base, "/audit?limit=60", tok=tok)
    events = [a.get("event") for a in
              json.loads(body.decode()).get("entries", [])]
    check("audit carries printers.hide_preset",
          "printers.hide_preset" in events, repr(events[:8]))
    check("audit carries printers.hidden / printers.shown",
          "printers.hidden" in events and "printers.shown" in events,
          repr(events[:8]))

    # ---- the served ONE UI ----
    code, hdr, page = get(base, "/ui", tok=tok)
    ui = page.decode("utf-8", "replace")
    check("/ui v3.5.17 stat card", ("v%s" % V) in ui)
    check("/ui Hide button on every printer card",
          'data-hide="' in ui and ">Hide</button>" in ui)
    check("/ui grey Hidden printers card + Unhide rows",
          'id="hidePrintersCard"' in ui and
          'id="hiddenPrintersBox"' in ui and 'data-unhide="' in ui)
    check("/ui one-click virtuals preset button",
          'data-hpreset="1"' in ui and
          "Hide common virtuals (PDF / XPS / OneNote / Fax)" in ui)
    check("/ui Printers tab loads the ?all=1 view",
          'api("/printers?all=1")' in ui)
    check("/ui History Refresh button kept (v3.5.13 carried)",
          'id="histRefresh"' in ui)
    check("/ui has NO Share IP lock card (carried removal)",
          "Share IP lock" not in ui and "shareIpCard" not in ui)

    # ---- carried v3.5.12: the updater endpoints ----
    code, hdr, body = get(base, "/extension/info")
    info = json.loads(body.decode())
    check("/extension/info hub_version 3.5.17",
          info.get("hub_version") == V, repr(info.get("hub_version")))
    code, hdr, body = get(base, "/extension/updates.xml")
    check("updates.xml answers gupdate XML",
          code == 200 and b"gupdate" in body and b"updatecheck" in body,
          str(code))

    # ---- a KNOWN config key still round-trips (the allow-list works) ----
    code, body = post(base, "/config",
                      {"ext_prefs": {"hookPrintRateMax": 7,
                                     "hookPrintWindowSec": 20,
                                     "autoUpdate": True,
                                     "print_defaults": {}}}, tok=tok)
    ok = code == 200 and json.loads(body.decode()).get("ok") is True
    check("POST /config ext_prefs mirror round-trip (v3.5.12 kept)",
          ok, "%s %s" % (code, body[:120]))

    # ---- carried v3.5.11 guarantee: config 0600 / dir 0700 ----
    m = stat.S_IMODE(os.stat(os.path.join(data_dir, "config.json")).st_mode)
    check("config.json is 0600 (v3.5.11 S4 kept)", m == 0o600, oct(m))
    md = stat.S_IMODE(os.stat(data_dir).st_mode)
    check("data dir is 0700 (v3.5.11 S4 kept)", md == 0o700, oct(md))

    # ---- carried v3.5.11 guarantee: tokenless chunked dies pre-auth ----
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.putrequest("POST", "/print", skip_accept_encoding=True)
    c.putheader("Transfer-Encoding", "chunked")
    c.putheader("Content-Type", "application/json")
    c.endheaders()
    c.send(b"2\r\n{}\r\n0\r\n\r\n")
    r = c.getresponse()
    b1 = r.read()
    c.close()
    check("tokenless chunked POST -> 401 preauth (v3.5.11 S2 kept)",
          r.status == 401 and b"not read" in b1,
          "status=%s body=%s" % (r.status, b1[:120]))

    httpd.shutdown()
    print("== smoke v%s: %d OK / %d FAIL ==" % (V, len(OK), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print("   FAILED: " + f)
        sys.exit(1)
    print("[OK] ALL SMOKE CHECKS PASSED")


if __name__ == "__main__":
    main()
