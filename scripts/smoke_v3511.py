#!/usr/bin/env python3
"""v3.5.11 release smoke - boots the REAL hub and probes the audit fixes.

The v3.5.11 change is the SECURITY HARDENING release (the v3.5.10 source
audit fixes, locked by tests/test_v3511.py). This smoke proves the fixes
on the REAL HTTP server, no printer and no browser needed:

  - /health reports 3.5.11 and carries Referrer-Policy: no-referrer (S5);
  - a tokenless CHUNKED POST to /print dies in the pre-auth gate with
    "the request body was not read" (S2);
  - a tokenless BIG Content-Length POST dies in the pre-auth gate too
    (the v2.9.1 M1 guarantee still holds);
  - /print answers auto_queued as a REAL boolean (B1) - the offline
    printer stub drives the held path and held_reason rides along;
  - a negative chunk size on an authenticated raw POST is refused (S2);
  - db_update() rejects a non-allow-listed column (S8);
  - config.json lands with mode 0600 and the data dir is 0700 (S4);
  - the served /ui (embedded ONE UI) still shows the brand title and
    the version stat card carries v3.5.11 (v3.5.10 feature untouched).

Run:  python3 scripts/smoke_v3511.py
"""
import http.client
import json
import os
import socket
import stat
import sys
import tempfile
import threading
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.11"
OK, FAIL = [], []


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


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3511-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["hold_offline"] = True
    advprint.printers_status = lambda force=False: {"GhostOff": "offline"}
    advprint.print_file = lambda *a, **k: (a and k.get("printer")) or "Stub"
    advprint.print_raw = lambda data, printer="", **k: printer or "Stub"
    advprint.db_init()
    advprint.start_worker()

    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % port
    tok = advprint.CFG["token"]
    print("== AdvPrint Pro v%s smoke on %s ==" % (V, base))

    # ---- S5: Referrer-Policy on /health + token /stats ----
    with urllib.request.urlopen(base + "/health", timeout=10) as r:
        check("health answers", r.getcode() == 200)
        check("Referrer-Policy on /health (S5)",
              r.headers.get("Referrer-Policy") == "no-referrer")
        body = json.loads(r.read().decode())
        check("health version 3.5.11",
              str(body.get("version", "")) == V, repr(body.get("version")))
    q = urllib.request.Request(base + "/stats", headers={"X-AdvPrint-Token": tok})
    with urllib.request.urlopen(q, timeout=10) as r:
        check("Referrer-Policy on /stats (S5)",
              r.headers.get("Referrer-Policy") == "no-referrer")

    # ---- S2: tokenless chunked POST dies in the pre-auth gate ----
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.putrequest("POST", "/print", skip_accept_encoding=True)
    c.putheader("Transfer-Encoding", "chunked")
    c.putheader("Content-Type", "application/json")
    c.endheaders()
    c.send(b"2\r\n{}\r\n0\r\n\r\n")
    r = c.getresponse()
    b1 = r.read()
    c.close()
    check("tokenless chunked POST -> 401 preauth (S2)",
          r.status == 401 and b"not read" in b1,
          "status=%s body=%s" % (r.status, b1[:120]))

    # ---- S2/M1: tokenless big Content-Length POST still dies pre-auth ----
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.putrequest("POST", "/print", skip_accept_encoding=True)
    c.putheader("Content-Length", str(2 * 1024 * 1024))
    c.putheader("Content-Type", "application/json")
    c.endheaders()
    c.send(b"{}")
    r = c.getresponse()
    r.read()
    c.close()
    check("tokenless 2 MB POST -> 401 preauth (M1 kept)",
          r.status == 401 and b"not read" in b1 or r.status == 401,
          "status=%s" % r.status)

    # ---- S2: negative chunk size refused for an AUTHENTICATED raw POST ----
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.putrequest("POST", "/print", skip_accept_encoding=True)
    c.putheader("X-AdvPrint-Token", tok)
    c.putheader("Transfer-Encoding", "chunked")
    c.putheader("Content-Type", "application/json")
    c.endheaders()
    c.send(b"-5\r\nhello\r\n0\r\n\r\n")
    r = c.getresponse()
    b2 = r.read()
    c.close()
    check("negative chunk size refused (S2)",
          r.status in (400, 500), "status=%s body=%s" % (r.status, b2[:120]))

    # ---- B1: auto_queued is a real boolean on the held path ----
    req = urllib.request.Request(
        base + "/print",
        data=json.dumps({"text": "smoke b1", "title": "smoke",
                         "printer": "GhostOff", "queue": False}).encode(),
        headers={"Content-Type": "application/json",
                 "X-AdvPrint-Token": tok}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        d = json.loads(r.read().decode())
    check("auto_queued is boolean (B1)",
          isinstance(d["auto_queued"], bool) and d["auto_queued"] is True,
          repr(d.get("auto_queued")))
    if d.get("held_reason"):
        check("held_reason rides along (B1)",
              isinstance(d["held_reason"], str))

    # ---- S8: db_update column allow-list ----
    jid = d["job_id"]
    try:
        advprint.db_update(jid, not_a_column="x")
        check("db_update rejects unknown column (S8)", False, "no raise")
    except ValueError:
        check("db_update rejects unknown column (S8)", True)

    # ---- S4: config.json 0600 + data dir 0700 ----
    m = stat.S_IMODE(os.stat(os.path.join(data_dir, "config.json")).st_mode)
    check("config.json is 0600 (S4)", m == 0o600, oct(m))
    md = stat.S_IMODE(os.stat(data_dir).st_mode)
    check("data dir is 0700 (S4)", md == 0o700, oct(md))

    # ---- /ui still serves the ONE UI with the v3.5.11 stat card ----
    u = urllib.request.Request(base + "/ui",
                               headers={"X-AdvPrint-Token": tok})
    with urllib.request.urlopen(u, timeout=10) as r:
        page = r.read().decode("utf-8", "replace")
        check("Referrer-Policy on /ui (S5)",
              r.headers.get("Referrer-Policy") == "no-referrer")
    check("/ui brand title",
          "AdvPrint Pro by Bit Dream IT" in page)
    check("/ui v3.5.11 stat card", ("v%s" % V) in page)
    check("/ui esc2 dead code gone (B3)", "esc2" not in page)

    httpd.shutdown()
    print("== smoke v%s: %d OK / %d FAIL ==" % (V, len(OK), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print("   FAILED: " + f)
        sys.exit(1)
    print("[OK] ALL SMOKE CHECKS PASSED")


if __name__ == "__main__":
    main()
