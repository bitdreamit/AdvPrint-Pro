#!/usr/bin/env python3
"""v3.5.14 release smoke - boots the REAL hub and probes the new features.

The v3.5.14 change adds the owner's SHARE IP LOCK + IP-CHANGE RECOVERY
on top of the v3.5.13 history-lock release (locked by
tests/test_v3514.py). This smoke proves them on the REAL HTTP server,
no printer and no browser needed:

  - /health reports 3.5.14 and carries the new share_ip object
    (lock / lock_active / current / ips / last_ip / last_run_same /
    changed / changed_from / verdict / history / mdns_name / urls);
  - POST /share/ip/retry (token) answers ok + a fresh share_ip state;
    the tokenless call stays 401;
  - POST /config share_ip_lock round-trip: a valid IPv4 is saved (and
    PERSISTED into config.json on disk, 0600), the current IP locks
    active, an absent IP falls back with the readable note, a garbage
    value is rejected 400, empty clears the lock;
  - the boot diagnosis really persists share_last_ip + the
    share_ip_history ring and produces the readable verdicts;
  - the served /ui (embedded ONE UI) contains the LAN tab Share IP
    lock card (sip* ids, renderShareIp, Try last IP) + the v3.5.14
    stat card;
  - a foreign-Host request answers 421 with the v3.5.14 hint naming
    the mDNS name;
  - every v3.5.13 + v3.5.12 guarantee still holds (view lock page,
    raw mode, refresh button, /extension/info 3.5.14, updates.xml,
    rate-limit fields, Referrer-Policy, config 0600 / dir 0700,
    chunked pre-auth gate).

Run:  python3 scripts/smoke_v3514.py
"""
import http.client
import io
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

V = "3.5.14"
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


def post_json(base, path, body, tok=None, host=None):
    """POST JSON; returns (status, body-bytes). Host header overridable."""
    data = json.dumps(body or {}).encode()
    hdrs = {"Content-Type": "application/json"}
    if tok:
        hdrs["X-AdvPrint-Token"] = tok
    c = http.client.HTTPConnection(base.split("//")[1], timeout=10)
    c.putrequest("POST", path, skip_host=True)
    c.putheader("Host", host or base.split("//")[1])
    for k, val in hdrs.items():
        c.putheader(k, val)
    c.putheader("Content-Length", str(len(data)))
    c.endheaders()
    c.send(data)
    r = c.getresponse()
    b = r.read()
    c.close()
    return r.status, b


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3514-")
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

    # ---- version + the new share_ip health object ----
    code, hdr, body = get(base, "/health")
    check("health answers", code == 200)
    check("Referrer-Policy on /health (v3.5.11 S5 kept)",
          hdr.get("Referrer-Policy") == "no-referrer")
    h = json.loads(body.decode())
    check("health version 3.5.14",
          str(h.get("version", "")) == V, repr(h.get("version")))
    sip = h.get("share_ip") or {}
    check("health carries the share_ip object", bool(sip), repr(list(h)))
    for k in ("lock", "lock_active", "lock_note", "current", "ips",
              "last_ip", "last_run_same", "changed", "changed_from",
              "verdict", "history", "mdns_name", "port", "urls"):
        check("share_ip.%s present" % k, k in sip)
    check("share_ip.current is a real address", bool(sip.get("current")))
    check("share_ip.mdns_name endswith .local",
          str(sip.get("mdns_name", "")).endswith(".local"),
          repr(sip.get("mdns_name")))
    check("share_ip.urls carries lan + ipp",
          str((sip.get("urls") or {}).get("lan", "")).startswith("http://")
          and str((sip.get("urls") or {}).get("ipp", "")).startswith("ipp://"))

    # ---- the boot diagnosis on the live object ----
    advprint.share_ip_boot_check()
    h2 = json.loads(get(base, "/health")[2].decode())
    sip2 = h2["share_ip"]
    check("boot check persists last_ip",
          sip2["last_ip"] == sip2["current"], repr(sip2["last_ip"]))
    check("boot check verdict readable",
          "first run" in sip2["verdict"] or "IP unchanged" in sip2["verdict"],
          repr(sip2["verdict"][:80]))
    cfg_disk = json.load(io.open(
        os.path.join(data_dir, "config.json"), encoding="utf-8"))
    check("config.json on disk carries share_last_ip",
          cfg_disk.get("share_last_ip") == sip2["current"],
          repr(cfg_disk.get("share_last_ip")))
    check("config.json on disk carries the history ring",
          isinstance(cfg_disk.get("share_ip_history"), list) and
          sip2["current"] in cfg_disk["share_ip_history"],
          repr(cfg_disk.get("share_ip_history")))

    # ---- POST /share/ip/retry (token-gated) ----
    st, b = post_json(base, "/share/ip/retry", {}, tok=tok)
    r = json.loads(b.decode())
    check("retry answers ok with a fresh state",
          st == 200 and r.get("ok") and
          (r.get("share_ip") or {}).get("current") == sip2["current"],
          "status=%s %s" % (st, b[:120]))
    st, b = post_json(base, "/share/ip/retry", {})
    check("retry without token stays 401",
          st == 401, "status=%s body=%s" % (st, b[:120]))

    # ---- POST /config share_ip_lock round-trip ----
    cur = sip2["current"]
    st, b = post_json(base, "/config", {"share_ip_lock": cur}, tok=tok)
    check("lock set to the current IP answers ok",
          st == 200, "status=%s body=%s" % (st, b[:160]))
    h3 = json.loads(get(base, "/health")[2].decode())
    sip3 = h3["share_ip"]
    check("lock is active on the current IP",
          sip3["lock"] == cur and sip3["lock_active"] is True,
          repr(sip3))
    st, b = post_json(base, "/config", {"share_ip_lock": "203.0.113.99"},
                      tok=tok)
    check("absent-IP lock accepted (fallback mode)",
          st == 200, "status=%s" % st)
    sip4 = json.loads(get(base, "/health")[2].decode())["share_ip"]
    check("absent lock falls back to the auto IP",
          sip4["lock"] == "203.0.113.99" and
          sip4["lock_active"] is False and
          sip4["current"] == cur, repr(sip4["lock_note"]))
    check("fallback lock_note is readable",
          "NOT on any adapter" in sip4["lock_note"], repr(sip4["lock_note"]))
    st, b = post_json(base, "/config", {"share_ip_lock": "not-an-ip"},
                      tok=tok)
    check("garbage lock rejected 400", st == 400,
          "status=%s body=%s" % (st, b[:120]))
    st, b = post_json(base, "/config", {"share_ip_lock": ""}, tok=tok)
    check("empty lock clears", st == 200, "status=%s" % st)
    sip5 = json.loads(get(base, "/health")[2].decode())["share_ip"]
    check("lock cleared back to AUTO",
          sip5["lock"] == "" and sip5["lock_active"] is False, repr(sip5))
    cfg_disk2 = json.load(io.open(
        os.path.join(data_dir, "config.json"), encoding="utf-8"))
    check("cleared lock persisted to disk",
          cfg_disk2.get("share_ip_lock") == "", repr(cfg_disk2.get(
              "share_ip_lock")))
    check("config.json still 0600 (v3.5.11 S4 kept)",
          (os.stat(os.path.join(data_dir, "config.json")).st_mode
           & 0o777) == 0o600,
          oct(os.stat(os.path.join(data_dir, "config.json")).st_mode))

    # ---- the served /ui carries the LAN tab card ----
    code, hdr, ui = get(base, "/ui?token=" + tok)
    ui_s = ui.decode("utf-8", "replace")
    check("/ui answers", code == 200)
    for probe in ('id="shareIpCard"', 'id="sipMode"', 'id="sipLockInput"',
                  'id="sipLockSave"', 'id="sipLockClear"', 'id="sipRetry"',
                  'id="sipVerdict"', "function renderShareIp(){",
                  "Share IP lock &#8212; survive IP changes",
                  ">Try last IP</button>", 'api("/share/ip/retry"',
                  'v3.5.14'):
        check("/ui carries %s" % probe, probe in ui_s)

    # ---- 421 foreign Host now carries the v3.5.14 hint ----
    c = http.client.HTTPConnection(base.split("//")[1], timeout=10)
    c.putrequest("GET", "/health", skip_host=True)
    c.putheader("Host", "evil.example.com")
    c.endheaders()
    r = c.getresponse()
    b1 = r.read()
    c.close()
    check("foreign Host -> 421 (v2.9.1 kept)", r.status == 421,
          "status=%s" % r.status)
    h421 = json.loads(b1.decode())
    check("421 hint names the mDNS name + the re-copy path",
          ".local" in str(h421.get("hint", "")) and
          "re-copy" in str(h421.get("hint", "")),
          repr(h421.get("hint", ""))[:140])

    # ---- carried v3.5.13: the history view lock ----
    job_id, _dup = advprint.enqueue_print(
        "pdf", "smoke-shareip-3514.pdf", MIN_PDF, dedupe=False,
        origin_ip="127.0.0.1", site="local")
    code, hdr, page = get(base, "/jobs/%d/file?view=1&token=%s"
                          % (job_id, tok))
    html = page.decode("utf-8", "replace")
    check("view=1 stays the LOCKED HTML page (v3.5.13 kept)",
          code == 200 and hdr.get("Content-Type", "").startswith("text/html")
          and "VIEW LOCKED" in html,
          repr(hdr.get("Content-Type")))
    check("view page still overrides window.print (v3.5.13 kept)",
          "window.print=function(){say();}" in html)
    code, hdr, raw = get(base, "/jobs/%d/file?raw=1&token=%s"
                         % (job_id, tok))
    check("raw=1 still serves the PDF inline (v3.5.13 kept)",
          code == 200 and hdr.get("Content-Type", "").startswith("application/pdf"),
          repr(hdr.get("Content-Type")))
    check("/ui keeps the History Refresh button (v3.5.13 kept)",
          'id="histRefresh"' in ui_s)

    # ---- carried v3.5.12: the updater + rate limit ----
    code, hdr, body = get(base, "/extension/info")
    info = json.loads(body.decode())
    check("/extension/info hub_version 3.5.14",
          info.get("hub_version") == V, repr(info.get("hub_version")))
    code, hdr, body = get(base, "/extension/updates.xml")
    check("updates.xml served (v3.5.12 kept)",
          code == 200 and b"3.5.14" in body, "status=%s" % code)
    check("/ui keeps the rate-limit controls (v3.5.12 kept)",
          "hookRateMax" in ui_s and "autoUpdate" in ui_s)

    # ---- carried v3.5.11: chunked pre-auth gate ----
    c = http.client.HTTPConnection(base.split("//")[1], timeout=10)
    c.putrequest("POST", "/print", skip_host=True)
    c.putheader("Host", base.split("//")[1])
    c.putheader("Transfer-Encoding", "chunked")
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
