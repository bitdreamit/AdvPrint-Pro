#!/usr/bin/env python3
"""v3.5.16 release smoke - boots the REAL hub and probes the release.

v3.5.16 is the FRESH CLEAN 3.5.13 source re-numbered (the owner
rolled back to 3.5.13 after the v3.5.14/v3.5.15 IP-lock features
ended with a blank Windows IPv4/DNS setting) with the USER-INITIATED
FIX-MY-NETWORK-DHCP.bat repair tool added. This smoke proves on the
real HTTP server, no printer and no browser needed:

  - /health reports 3.5.16 and carries NO share_ip object;
  - POST /config {"share_ip_lock": ...} answers 400 unknown key
    (the v3.5.14 keys are gone from the config allow-list);
  - POST /share/ip/retry answers 404 (the v3.5.14 endpoint is gone);
  - the served /ui (embedded ONE UI) has the v3.5.16 stat card, the
    History Refresh button + LOCKED-preview View title, and NO
    "Share IP lock" card / static-IP how-to anywhere;
  - the v3.5.13 HISTORY VIEW LOCK still works on a real queued PDF
    (?view=1 locked HTML page, ?raw=1 inline, default = download);
  - every v3.5.12/v3.5.11 carried guarantee still holds
    (/extension/info + updates.xml, rate-limit fields + auto-update
    switch, ext_prefs mirror round-trip, Referrer-Policy, config
    0600 / dir 0700, chunked pre-auth gate).

Run:  python3 scripts/smoke_v3516.py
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

V = "3.5.16"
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
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3516-")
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
    check("Referrer-Policy on /health (v3.5.11 kept)",
          hdr.get("Referrer-Policy") == "no-referrer")
    h = json.loads(body.decode())
    check("health version 3.5.16",
          str(h.get("version", "")) == V, repr(h.get("version")))
    check("health carries NO share_ip object (v3.5.14/15 removed)",
          "share_ip" not in h, repr(sorted(h.keys())))

    # ---- the v3.5.14/15 IP surface is GONE ----
    code, body = post(base, "/config", {"share_ip_lock": "192.168.1.200"},
                      tok=tok)
    check("POST /config share_ip_lock -> 400 unknown key",
          code == 400 and b"unknown config key" in body,
          "%s %s" % (code, body[:120]))
    code, body = post(base, "/config", {"share_use_mdns": False}, tok=tok)
    check("POST /config share_use_mdns -> 400 unknown key",
          code == 400 and b"unknown config key" in body,
          "%s %s" % (code, body[:120]))
    code, body = post(base, "/share/ip/retry", {}, tok=tok)
    check("POST /share/ip/retry -> 404 (endpoint removed)",
          code == 404, str(code))

    # ---- a REAL queued job with a stored file ----
    job_id, _dup = advprint.enqueue_print(
        "pdf", "smoke-view-3516.pdf", MIN_PDF, dedupe=False,
        origin_ip="127.0.0.1", site="local")
    j = advprint.db_get(int(job_id))
    check("job queued with a stored file",
          bool(j) and bool(j.get("file_path")) and
          os.path.exists(j["file_path"]),
          repr(j and j.get("file_path")))

    # ---- carried v3.5.13 FEATURE 1: the LOCKED view ----
    code, hdr, page = get(base, "/jobs/%d/file?view=1&token=%s"
                          % (job_id, tok))
    html = page.decode("utf-8", "replace")
    check("view=1 answers 200 text/html (LOCKED page, not the raw PDF)",
          code == 200 and
          hdr.get("Content-Type", "").startswith("text/html"),
          repr(hdr.get("Content-Type")))
    check("view page carries the VIEW LOCKED badge", "VIEW LOCKED" in html)
    check("view page says the readable lock message",
          "view is locked - this preview never prints." in html and
          "Use the Reprint button in the History tab." in html)
    check("view page intercepts Ctrl+P / Cmd+P",
          "(e.ctrlKey||e.metaKey)" in html and
          "e.preventDefault();e.stopPropagation();say();" in html)

    # ---- carried v3.5.13: raw + default modes ----
    code, hdr, raw = get(base, "/jobs/%d/file?raw=1&token=%s"
                         % (job_id, tok))
    check("raw=1 answers the original PDF inline",
          code == 200 and raw == MIN_PDF and
          hdr.get("Content-Type", "").startswith("application/pdf") and
          hdr.get("Content-Disposition", "").startswith("inline"),
          repr((code, hdr.get("Content-Type"))))
    code, hdr, raw = get(base, "/jobs/%d/file?token=%s" % (job_id, tok))
    check("default /jobs/<id>/file stays attachment",
          code == 200 and raw == MIN_PDF and
          hdr.get("Content-Disposition", "").startswith("attachment"),
          repr(hdr.get("Content-Disposition")))

    # ---- the served ONE UI: 3.5.16 card, refresh kept, IP card gone ----
    code, hdr, page = get(base, "/ui", tok=tok)
    ui = page.decode("utf-8", "replace")
    check("/ui v3.5.16 stat card", ("v%s" % V) in ui)
    check("/ui History Refresh button kept", 'id="histRefresh"' in ui)
    check("/ui View button title says LOCKED (never prints)",
          "LOCKED preview - view only, never prints" in ui)
    check("/ui has NO Share IP lock card (removed)",
          "Share IP lock" not in ui and "shareIpCard" not in ui)
    check("/ui has NO static-IP how-to (removed)",
          "set a static IP" not in ui)
    check("/ui keeps the v3.5.12 rate-limit fields",
          'id="hookRateMax"' in ui and 'id="hookRateWin"' in ui)
    check("/ui keeps the automatic-update switch",
          "Automatic extension updates" in ui)

    # ---- carried v3.5.12: the updater endpoints ----
    code, hdr, body = get(base, "/extension/info")
    info = json.loads(body.decode())
    check("/extension/info hub_version 3.5.16",
          info.get("hub_version") == V, repr(info.get("hub_version")))
    code, hdr, body = get(base, "/extension/updates.xml")
    # version inside = the EMBEDDED CRX's version (build-all's CRX
    # version guard pins it to the hub version at pack time)
    check("updates.xml answers gupdate XML",
          code == 200 and b"gupdate" in body and b"updatecheck" in body,
          str(code))

    # ---- a KNOWN config key still round-trips (the allow-list works) ----
    # hookPrintRateMax rides the ext_prefs mirror (v3.5.12) - POST it
    # exactly the way the console's saveExtPrefs() does
    code, body = post(base, "/config",
                      {"ext_prefs": {"hookPrintRateMax": 7,
                                     "hookPrintWindowSec": 20,
                                     "autoUpdate": True,
                                     "print_defaults": {}}}, tok=tok)
    ok = code == 200 and json.loads(body.decode()).get("ok") is True
    check("POST /config ext_prefs mirror round-trip (v3.5.12 kept)",
          ok, "%s %s" % (code, body[:120]))
    code, hdr, body = get(base, "/config", tok=tok)
    cfg = json.loads(body.decode())
    ep = cfg.get("ext_prefs") or {}
    check("GET /config ext_prefs carries the posted keys (v3.5.12 kept)",
          ep.get("hookPrintRateMax") == 7 and
          ep.get("hookPrintWindowSec") == 20 and
          ep.get("autoUpdate") is True,
          repr(ep))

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
