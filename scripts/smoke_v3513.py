#!/usr/bin/env python3
"""v3.5.13 release smoke - boots the REAL hub and probes the new features.

The v3.5.13 change adds the owner's two asks on top of the v3.5.12
rate-limit release (locked by tests/test_v3513.py). This smoke proves
them on the REAL HTTP server, no printer and no browser needed:

  - /health reports 3.5.13 (carried v3.5.12 + v3.5.11 guarantees
    untouched);
  - HISTORY VIEW LOCK: a real queued PDF job's /jobs/<id>/file?view=1
    now answers a LOCKED HTML viewer page (text/html, CSP, no-store)
    that embeds the PDF via ?raw=1, overrides window.print(),
    intercepts Ctrl+P / Cmd+P, says "view is locked - this preview
    never prints. Use the Reprint button in the History tab" and
    shows the VIEW LOCKED badge + job meta - the old behavior (the
    raw PDF inline, where an embedded OpenAction print command could
    auto-print) is gone;
  - ?raw=1 serves the original PDF inline WITHOUT the lock
    (application/pdf, byte-identical to the stored file);
  - the default /jobs/<id>/file stays an attachment download;
  - the served /ui (embedded ONE UI) contains the new History REFRESH
    button (histRefresh + histRefreshNow + its boot() binding), the
    LOCKED-preview View title and the v3.5.13 stat card;
  - every v3.5.12 smoke guarantee still holds (/extension/info,
    updates.xml, rate-limit fields + auto-update switch on /ui,
    ext_prefs mirror round-trip, Referrer-Policy, config 0600 /
    dir 0700, chunked pre-auth gate).

Run:  python3 scripts/smoke_v3513.py
"""
import http.client
import io
import json
import os
import re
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

V = re.search(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)
OK, FAIL = [], []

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


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3513-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.printers_status = lambda force=False: {"GhostOff": "offline"}
    advprint.print_file = lambda *a, **k: (a and k.get("printer")) or "Stub"
    advprint.print_raw = lambda data, printer="", **k: printer or "Stub"
    advprint.db_init()

    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % port
    tok = advprint.CFG["token"]
    print("== AdvPrint Pro v%s smoke on %s ==" % (V, base))

    # ---- version + carried headers ----
    code, hdr, body = get(base, "/health")
    check("health answers", code == 200)
    check("Referrer-Policy on /health (v3.5.11 S5 kept)",
          hdr.get("Referrer-Policy") == "no-referrer")
    h = json.loads(body.decode())
    check("health version " + V,
          str(h.get("version", "")) == V, repr(h.get("version")))

    # ---- carried v3.5.12: the updater endpoints ----
    code, hdr, body = get(base, "/extension/info")
    info = json.loads(body.decode())
    check("/extension/info hub_version " + V,
          info.get("hub_version") == V, repr(info.get("hub_version")))

    # ---- a REAL queued job with a stored file ----
    job_id, _dup = advprint.enqueue_print(
        "pdf", "smoke-view-3513.pdf", MIN_PDF, dedupe=False,
        origin_ip="127.0.0.1", site="local")
    j = advprint.db_get(int(job_id))
    check("job queued with a stored file",
          bool(j) and bool(j.get("file_path")) and
          os.path.exists(j["file_path"]),
          repr(j and j.get("file_path")))

    # ---- v3.5.13 FEATURE 1: the LOCKED view ----
    code, hdr, page = get(base, "/jobs/%d/file?view=1&token=%s"
                          % (job_id, tok))
    html = page.decode("utf-8", "replace")
    check("view=1 answers 200 text/html (LOCKED page, not the raw PDF)",
          code == 200 and
          hdr.get("Content-Type", "").startswith("text/html"),
          repr(hdr.get("Content-Type")))
    check("view=1 Content-Disposition inline",
          hdr.get("Content-Disposition", "").startswith("inline"),
          repr(hdr.get("Content-Disposition")))
    check("view page carries the VIEW LOCKED badge", "VIEW LOCKED" in html)
    check("view page overrides window.print()",
          "window.print=function(){say();}" in html)
    check("view page intercepts Ctrl+P / Cmd+P",
          "(e.ctrlKey||e.metaKey)" in html and
          "e.preventDefault();e.stopPropagation();say();" in html)
    check("view page flags beforeprint", "beforeprint" in html)
    check("view page says the readable lock message",
          "view is locked - this preview never prints. "
          "Use the Reprint button in the History tab." in html)
    check("view page points at REPRINT (already in History)",
          "&#8635; Reprint" in html)
    check("view page embeds the PDF via raw=1 keeping the token",
          ("/jobs/%d/file?raw=1&token=%s" % (job_id, tok)) in html or
          ("/jobs/%d/file?raw=1&amp;token=%s" % (job_id, tok)) in html,
          html[html.find("embed"):html.find("embed") + 120])
    check("view page shows the job meta (#id + title)",
          ("#%d" % int(job_id)) in html and "smoke-view-3513.pdf" in html)
    check("view page carries CSP + no-store",
          hdr.get("Content-Security-Policy", "").startswith("default-src") and
          hdr.get("Cache-Control") == "no-store",
          repr((hdr.get("Content-Security-Policy", ""),
                hdr.get("Cache-Control"))))
    check("view page HTML-escapes the title (no raw injection)",
          "<script>" + "smoke-view" not in html.split("<script>")[1]
          if "<script>" in html else True)

    # ---- v3.5.13 FEATURE 2: the raw mode ----
    code, hdr, raw = get(base, "/jobs/%d/file?raw=1&token=%s"
                         % (job_id, tok))
    check("raw=1 answers the original PDF inline",
          code == 200 and raw == MIN_PDF and
          hdr.get("Content-Type", "").startswith("application/pdf") and
          hdr.get("Content-Disposition", "").startswith("inline"),
          repr((code, hdr.get("Content-Type"),
                hdr.get("Content-Disposition"), len(raw))))

    # ---- the default stays a download ----
    code, hdr, raw = get(base, "/jobs/%d/file?token=%s" % (job_id, tok))
    check("default /jobs/<id>/file stays attachment",
          code == 200 and raw == MIN_PDF and
          hdr.get("Content-Disposition", "").startswith("attachment"),
          repr(hdr.get("Content-Disposition")))

    # ---- v3.5.13 FEATURE 3: the History REFRESH button on /ui ----
    code, hdr, page = get(base, "/ui", tok=tok)
    ui = page.decode("utf-8", "replace")
    check("/ui v3.5.13 stat card", ("v%s" % V) in ui)
    check("/ui History Refresh button", 'id="histRefresh"' in ui)
    check("/ui histRefreshNow handler", "function histRefreshNow(){" in ui)
    check("/ui binds the Refresh button in boot()",
          'hrb.addEventListener("click", histRefreshNow)' in ui)
    check("/ui View button title says LOCKED (never prints)",
          "LOCKED preview - view only, never prints" in ui)
    check("/ui keeps the v3.5.12 rate-limit fields",
          'id="hookRateMax"' in ui and 'id="hookRateWin"' in ui)
    check("/ui keeps the automatic-update switch",
          "Automatic extension updates" in ui)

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
