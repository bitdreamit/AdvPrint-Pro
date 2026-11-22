#!/usr/bin/env python3
"""v3.5.12 release smoke - boots the REAL hub and probes the new features.

The v3.5.12 change adds the owner's two asks on top of the v3.5.11
audit fixes (locked by tests/test_v3512.py). This smoke proves them on
the REAL HTTP server, no printer and no browser needed:

  - /health reports 3.5.12 (carried v3.5.11 guarantees untouched);
  - /extension/info answers with the update endpoints the extension's
    new auto-update check consumes (updates_url + hub_version 3.5.12);
  - /extension/updates.xml serves the gupdate 2.0 XML the manifest
    update_url points Chrome at;
  - the served /ui (embedded ONE UI) contains the NEW rate-limit
    fields (hookRateMax / hookRateWin) and the "Automatic extension
    updates" switch, and the version stat card carries v3.5.12;
  - ext_prefs mirror round-trip: POST the three new keys exactly the
    way the console's saveExtPrefs() does, GET them back the way the
    extension's adoptHubExtPrefs() reads them (hookPrintRateMax /
    hookPrintWindowSec / autoUpdate);
  - every v3.5.11 smoke guarantee still holds (Referrer-Policy,
    chunked pre-auth gate, config 0600 / dir 0700).

Run:  python3 scripts/smoke_v3512.py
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
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3512-")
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
    with urllib.request.urlopen(base + "/health", timeout=10) as r:
        check("health answers", r.getcode() == 200)
        check("Referrer-Policy on /health (v3.5.11 S5 kept)",
              r.headers.get("Referrer-Policy") == "no-referrer")
        body = json.loads(r.read().decode())
        check("health version " + V,
              str(body.get("version", "")) == V, repr(body.get("version")))

    # ---- v3.5.12 Path B: /extension/info consumed by the updater ----
    with urllib.request.urlopen(base + "/extension/info", timeout=10) as r:
        info = json.loads(r.read().decode())
    check("/extension/info answers ok", info.get("ok") is True)
    check("/extension/info hub_version " + V,
          info.get("hub_version") == V, repr(info.get("hub_version")))
    check("/extension/info carries updates_url",
          "/extension/updates.xml" in str(info.get("updates_url", "")),
          repr(info.get("updates_url")))
    check("/extension/info carries forcelist_value",
          "/extension/updates.xml" in str(info.get("forcelist_value", "")),
          repr(info.get("forcelist_value")))

    # ---- v3.5.12 Path A: gupdate XML the manifest update_url points to
    served = bool(info.get("served"))
    with urllib.request.urlopen(base + "/extension/updates.xml",
                                timeout=10) as r:
        xml = r.read().decode("utf-8", "replace")
        ct = r.headers.get("Content-Type", "")
    if served:
        check("updates.xml is gupdate 2.0 XML",
              "gupdate" in xml and "updatecheck" in xml, xml[:120])
        check("updates.xml Content-Type text/xml",
              ct.startswith("text/xml"), ct)
        check("updates.xml appid is the extension id",
              info.get("extension_id", "") in xml)
    else:
        check("updates.xml answers (no embedded CRX in this tree copy)",
              True)

    # ---- v3.5.12 UI: rate-limit fields + auto-update switch on /ui ----
    u = urllib.request.Request(base + "/ui",
                               headers={"X-AdvPrint-Token": tok})
    with urllib.request.urlopen(u, timeout=10) as r:
        page = r.read().decode("utf-8", "replace")
        check("Referrer-Policy on /ui (v3.5.11 S5 kept)",
              r.headers.get("Referrer-Policy") == "no-referrer")
    check("/ui brand title", "AdvPrint Pro by Bit Dream IT" in page)
    check("/ui v3.5.12 stat card", ("v%s" % V) in page)
    check("/ui rate-limit field: max jobs",
          'id="hookRateMax"' in page)
    check("/ui rate-limit field: window seconds",
          'id="hookRateWin"' in page)
    check("/ui rate-limit row is named",
          "Page-triggered silent print rate limit" in page)
    check("/ui explains the readable error",
          "rate limited" in page)
    check("/ui automatic-extension-updates switch row",
          "Automatic extension updates" in page)
    check("/ui maps autoUpdate to power switch index 6",
          'autoUpdate: swOn(6, "#p-power")' in page)
    check("/ui maps the limit fields into ext_prefs",
          "hookPrintRateMax" in page and "hookPrintWindowSec" in page)
    check("/ui esc2 dead code still gone (v3.5.11 B3 kept)",
          "esc2" not in page)

    # ---- v3.5.12 ext_prefs mirror round-trip (console -> extension) ----
    q = urllib.request.Request(base + "/config",
                               method="POST",
                               data=json.dumps({"ext_prefs": {
                                   "hookPrintRateMax": 7,
                                   "hookPrintWindowSec": 20,
                                   "autoUpdate": True,
                                   "print_defaults": {}}}).encode(),
                               headers={"Content-Type": "application/json",
                                        "X-AdvPrint-Token": tok})
    with urllib.request.urlopen(q, timeout=10) as r:
        check("POST /config ext_prefs (3 new keys) accepted",
              r.getcode() == 200)
    with urllib.request.urlopen(
            urllib.request.Request(base + "/config",
                                   headers={"X-AdvPrint-Token": tok}),
            timeout=10) as r:
        cfg = json.loads(r.read().decode())
    ep = cfg.get("ext_prefs") or {}
    check("mirror returns hookPrintRateMax=7", ep.get("hookPrintRateMax") == 7,
          repr(ep.get("hookPrintRateMax")))
    check("mirror returns hookPrintWindowSec=20",
          ep.get("hookPrintWindowSec") == 20,
          repr(ep.get("hookPrintWindowSec")))
    check("mirror returns autoUpdate=True", ep.get("autoUpdate") is True,
          repr(ep.get("autoUpdate")))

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
