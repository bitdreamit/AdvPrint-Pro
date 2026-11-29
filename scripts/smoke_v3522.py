#!/usr/bin/env python3
"""v3.5.22 release smoke - boots the REAL hub and probes the release.

v3.5.22 = the 3.5.21 code + the ONE-UI CONSOLE FIXES, exactly as the
owner ordered: "fix Hub offline - retrying every 3 s ... when history
filter any status then All status select it not show any more without
relaod fullpage i think fileter has problem/bug. ... most importernt
linkup docs ouwn section in all tab right div button of doc modal and
modal bellow full guidepage. quick start guide modal alter some time it
show old guide it also fixed needed. now 3.5.21 as base then update
3.5.22 give."

The hub always PRINTED the page - the minutes were lost between
acceptance and the backend. This smoke replays the real sender-device
flows against the live HTTP server (no printer, no browser needed) and
locks the fast path end to end:
  (1) WARN-AND-GO: a printer whose status map says READY prints
      immediately - acceptance -> backend is measured (seconds).
  (2) THE STALE-CACHE RESCUE: the cached map says OFFLINE (up to 20 s
      stale) but the FRESH re-check says ready -> the job prints, no
      hold (the old code held it for minutes).
  (3) THE HOLD GRACE: printer REALLY still offline + hold_grace_seconds
      set to 1 -> the held job prints through anyway (audit + COMPLETED
      on the sender side), bounded - never minutes.
  (4) THE CARRIED v3.5.20 SURFACES are untouched: the Windows-style
      Print-Job + Get-Job-Attributes polling cycle, the CUPS-style
      Create-Job + Send-Document session, the completed side of
      Get-Jobs, the per-printer queue echo, forwarded = COMPLETED,
      the fresh version-free guide, the no-blink hidden card, the
      hide engine.

Run:  python3 scripts/smoke_v3521.py
"""
import http.client
import json
import os
import socket
import struct
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.22"
OK, FAIL = [], []

STUB = ["HP Laser 103 107 108", "Microsoft Print to PDF",
        "OneNote (Desktop)", "Fax"]

MIN_PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
           b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
           b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 100]>>endobj\n"
           b"trailer<</Root 1 0 R>>\n%%EOF\n")

# ---- IPP wire (RFC 8010) ----
T_OP, T_JOB, T_END = 0x01, 0x02, 0x03
V_INT, V_BOOL, V_ENUM = 0x21, 0x22, 0x23
V_NAME, V_KEYWORD, V_URI, V_CHARSET, V_LANG = 0x42, 0x44, 0x45, 0x47, 0x48
IPP_PRINT_JOB, IPP_CREATE_JOB, IPP_SEND_DOCUMENT = 0x0002, 0x0005, 0x0006
IPP_GET_JOB_ATTR, IPP_GET_JOBS = 0x0009, 0x000A
IPP_JOB_PENDING, IPP_JOB_COMPLETED = 3, 8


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


def _attr(tag, name, value):
    nb = name.encode()
    if isinstance(value, str):
        value = value.encode()
    return bytes([tag]) + len(nb).to_bytes(2, "big") + nb + \
        len(value).to_bytes(2, "big") + value


def _int(name, n):
    return _attr(V_INT, name, struct.pack(">i", n))


def _req(op, doc=b"", rid=42, extra=None, port=None, uri_path="/ipp/print"):
    out = bytearray()
    out += bytes((1, 1)) + op.to_bytes(2, "big") + rid.to_bytes(4, "big")
    out += bytes([T_OP])
    out += _attr(V_CHARSET, "attributes-charset", "utf-8")
    out += _attr(V_LANG, "attributes-natural-language", "en")
    if port is not None:
        out += _attr(V_URI, "printer-uri",
                     "http://127.0.0.1:%d%s" % (port, uri_path))
        out += _attr(V_NAME, "requesting-user-name", "sender-device")
    for a in (extra or []):
        out += a
    out += bytes([T_END])
    return bytes(out) + doc


def ipp_post(base, path, body):
    """POST a raw IPP request, return the raw IPP response bytes."""
    r = urllib.request.Request(base + path, data=body,
                               headers={"Content-Type": "application/ipp"},
                               method="POST")
    with urllib.request.urlopen(r, timeout=10) as resp:
        assert resp.headers["Content-Type"] == "application/ipp"
        return resp.read()


def _parse(raw):
    status = int.from_bytes(raw[2:4], "big")
    i = 8
    groups = []
    cur = None
    while i < len(raw):
        b = raw[i]
        if b == T_END:
            break
        if b in (T_OP, T_JOB):
            cur = {}
            groups.append(cur)
            i += 1
            continue
        tag = b
        nl = int.from_bytes(raw[i + 1:i + 3], "big")
        i += 3
        name = raw[i:i + nl].decode("utf-8", "replace")
        i += nl
        vl = int.from_bytes(raw[i:i + 2], "big")
        val = raw[i + 2:i + 2 + vl]
        i += 2 + vl
        if nl and cur is not None and name not in cur:
            cur[name] = (tag, val)
    return status, groups


def _job_group(groups):
    for g in groups:
        if "job-id" in g:
            return g
    raise AssertionError("no job group in IPP response")


def _state(g):
    return int.from_bytes(g["job-state"][1], "big", signed=True)


def _upunits(g, name):
    tag, val = g[name]
    assert tag == V_INT, "%s must be an integer, got tag 0x%02x" % (name, tag)
    n = int.from_bytes(val, "big", signed=True)
    assert 0 <= n < 10 ** 8, \
        "%s must be printer-up-time units, got epoch-ish %d" % (name, n)
    return n


def _poll_until(base, port, jid, want, timeout=20):
    end = time.time() + timeout
    last = None
    while time.time() < end:
        raw = ipp_post(base, "/ipp/print",
                       _req(IPP_GET_JOB_ATTR, port=port,
                            extra=[_int("job-id", jid)]))
        st, groups = _parse(raw)
        g = _job_group(groups)
        last = _state(g)
        if last == want:
            return g
        time.sleep(0.1)
    raise AssertionError("job #%d never reached state %d (last %s)"
                         % (jid, want, last))


def _submit_and_complete(base, port, title):
    """One sender-device Print-Job -> poll COMPLETED. Returns seconds
    from acceptance to the db row leaving 'queued' (the print starting)."""
    t0 = time.time()
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", title)]))
    st, groups = _parse(raw)
    assert st == 0, "Print-Job rejected: %d" % st
    g = _job_group(groups)
    jid = int.from_bytes(g["job-id"][1], "big", signed=True)
    end = time.time() + 10
    tprint = None
    while time.time() < end:
        row = advprint.db_get(jid) or {}
        if row.get("status") in ("printing", "printed"):
            tprint = time.time()
            break
        time.sleep(0.02)
    assert tprint, "job #%d never started printing" % jid
    _poll_until(base, port, jid, IPP_JOB_COMPLETED)
    return jid, (tprint - t0)


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3522-")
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
    check("health version 3.5.22",
          code == 200 and str(h.get("version", "")) == V,
          repr(h.get("version")))
    check("health carries hold_grace_seconds (default 45)",
          h.get("hold_grace_seconds") == 45,
          repr(h.get("hold_grace_seconds")))
    check("the retry default is the fast 10 s",
          advprint.CFG.get("retry_base_seconds") == 10,
          repr(advprint.CFG.get("retry_base_seconds")))

    # ---- (1) FAST PRINT: warn-and-go, instant backend hand-off ----
    print("-- FAST PRINT: the healthy path is instant")
    jid, dt = _submit_and_complete(base, port, "smoke fast")
    check("READY printer: acceptance -> backend in < 3 s (%.2f s)"
          % dt, dt < 3.0, "%.2f s" % dt)

    # ---- (2) FAST PRINT: the stale-cache rescue ----
    print("-- FAST PRINT: a stale 'offline' no longer holds a live printer")
    advprint.printers_status_cached = lambda: {
        n: "offline" for n in STUB}            # the standing cache lies
    advprint.printers_status = lambda force=False: {
        n: "ready" for n in STUB}              # the FRESH scan tells truth
    jid2, dt2 = _submit_and_complete(base, port, "smoke stale")
    check("stale-offline cache + fresh ready: job still printed "
          "(< 5 s, %.2f s)" % dt2, dt2 < 5.0, "%.2f s" % dt2)
    held_audits = [a for a in advprint.audit_list(200, "print.held")
                   if a.get("job_id") == jid2]
    check("no hold was written for the rescued job", not held_audits,
          json.dumps(held_audits[:1]))
    advprint.printers_status_cached = lambda: {n: "ready" for n in STUB}
    advprint.printers_status = lambda force=False: {n: "ready" for n in STUB}

    # ---- (3) FAST PRINT: the hold grace prints through ----
    print("-- FAST PRINT: the hold grace bounds a real offline hold")
    advprint.printers_status_cached = lambda: {
        n: "offline" for n in STUB}            # cache says offline
    advprint.printers_status = lambda force=False: {
        n: "offline" for n in STUB}            # fresh scan agrees - REAL
    advprint.CFG["hold_grace_seconds"] = 1     # a 1 s grace for the smoke
    t0 = time.time()
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke grace")]))
    st, groups = _parse(raw)
    g = _job_group(groups)
    gjid = int.from_bytes(g["job-id"][1], "big", signed=True)
    g2 = _poll_until(base, port, gjid, IPP_JOB_COMPLETED, timeout=40)
    dt3 = time.time() - t0
    check("a REALLY offline printer: the job STILL completes via the "
          "grace (%.1f s, bounded)" % dt3,
          _state(g2) == IPP_JOB_COMPLETED and dt3 < 30, "%.1f s" % dt3)
    audits = [a for a in advprint.audit_list(200, "print.grace")
              if a.get("job_id") == gjid] + \
             [a for a in advprint.audit_list(200, "print.requeued")
              if a.get("job_id") == gjid and
              "hold grace" in str(a.get("details") or "")]
    check("the grace path is audited", bool(audits))
    advprint.CFG["hold_grace_seconds"] = 45
    advprint.printers_status_cached = lambda: {n: "ready" for n in STUB}
    advprint.printers_status = lambda force=False: {n: "ready" for n in STUB}

    # ---- (4) the carried v3.5.20 sender-device cycle ----
    print("-- carried: the Windows-style cycle still sees the finish")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke win")]))
    st, groups = _parse(raw)
    check("Print-Job answers successful-ok", st == 0)
    g = _job_group(groups)
    wjid = int.from_bytes(g["job-id"][1], "big", signed=True)
    check("Print-Job response carries the REQUIRED job-printer-uri",
          g.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port),
          repr(g.get("job-printer-uri")))
    g2 = _poll_until(base, port, wjid, IPP_JOB_COMPLETED)
    check("the sender SEES the job reach COMPLETED by polling",
          _state(g2) == IPP_JOB_COMPLETED)
    check("COMPLETED carries time-at-completed in PRINTER-UP-TIME units",
          "time-at-completed" in g2 and _upunits(g2, "time-at-completed") >= 0)

    # ---- (5) CUPS-style session ----
    print("-- carried: the CUPS-style session")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_CREATE_JOB, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke cups")]))
    st, groups = _parse(raw)
    sid = int.from_bytes(_job_group(groups)["job-id"][1], "big", signed=True)
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_SEND_DOCUMENT, MIN_PDF, port=port,
                        extra=[_int("job-id", sid),
                               _attr(V_BOOL, "last-document",
                                     struct.pack(">b", 1))]))
    st, groups = _parse(raw)
    check("Send-Document answers successful-ok", st == 0)
    dbid = int.from_bytes(_job_group(groups)["job-id"][1], "big",
                          signed=True)
    _poll_until(base, port, dbid, IPP_JOB_COMPLETED)
    check("the session's db job polls to COMPLETED", True)

    # ---- (6) per-printer queue echo ----
    print("-- carried: the per-printer queue echo")
    raw = ipp_post(base, "/ipp/print/hp-laser-103-107-108",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke queue")]))
    st, groups = _parse(raw)
    qjid = int.from_bytes(_job_group(groups)["job-id"][1], "big",
                          signed=True)
    g2 = _poll_until(base, port, qjid, IPP_JOB_COMPLETED)
    check("the finished queue job KEEPS its queue URI",
          g2.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print/hp-laser-103-107-108"
           % port), repr(g2.get("job-printer-uri")))

    # ---- (7) the carried surfaces (nothing regressed) ----
    print("-- carried surfaces")
    code, _h, ui = get(base, "/ui", tok=tok)
    ui = ui.decode("utf-8", "replace")
    check("/ui stat card is v3.5.22",
          '<div class="v">v3.5.22</div>' in ui)
    check("/ui keeps the change-only hidden card (no blink)",
          "var _lastHiddenKey = null;" in ui and
          'if (key === _lastHiddenKey && '
          'box.style.display !== "none") return;' in ui)
    # ---- v3.5.22 ONE-UI CONSOLE FIXES (wire level) ----
    print("-- ONE-UI CONSOLE FIXES (v3.5.22)")
    check("all 17 tab headers carry a Docs button",
          ui.count('data-docs="') == 17, str(ui.count('data-docs="')))
    check("the History status + limit selects carry IDs",
          'id="histStatus"' in ui and 'id="histLimit"' in ui)
    check("the History filter binder is wired at boot",
          "function bindHistoryFilters()" in ui and
          "bindHistoryFilters();" in ui)
    check("the poll carries the last-known mirrors",
          "var _lastStats = null, _lastQueue = null, "
          "_lastPrinters = null, _lastCfg = null;" in ui)
    check("the secondary endpoints soft-fail (only /health + /jobs hard)",
          'await api("/stats").catch' in ui and
          'await api("/config").catch' in ui and
          'var h = await api("/health");' in ui)
    check("the subtitle renders UNDER the title (every tab)",
          ".p-head .sub{font-size:12px;color:var(--muted);"
          "order:3;flex-basis:100%}" in ui)
    check("the docs modal is generation-guarded",
          "var _docsGen = 0;" in ui and "var gen = ++_docsGen;" in ui)
    check("the guide iframe URL carries the cache-buster",
          '"&_=" + Date.now()' in ui and
          '"&v=" + encodeURIComponent(BOOT.version || "")' in ui)
    check("the built-in fallback is clearly labelled",
          "built-in quick start" in ui)
    code, _h, body = get(base, "/docs?token=" + tok)
    body = body.decode("utf-8", "replace")
    check("/docs is still the fresh VERSION-FREE guide",
          code == 200 and "<title>AdvPrint Pro - Full Guide</title>"
          in body and "3.5." not in body and
          body.count("data:image/jpeg;base64,") == 18)
    check("/docs carries the fast-printing wording",
          "Fast printing built in" in body and
          "hold_grace_seconds" in body)
    check("/docs deep address answers (lan-sharing)",
          b"LAN Sharing" in get(base, "/docs/lan-sharing?token=" + tok)[2])
    code, body = post(base, "/printers/hide", {"name": "Fax"}, tok=tok)
    check("the hide engine still hides",
          code == 200, body[:120])
    code, _h, body = get(base, "/printers?all=1", tok=tok)
    pl = json.loads(body.decode())
    fax = [p for p in pl.get("printers", pl if isinstance(pl, list) else [])
           if isinstance(p, dict) and p.get("name") == "Fax"]
    check("the hidden printer answers STATICALLY on ?all=1",
          bool(fax) and fax[0].get("status") == "hidden" and
          "ipp_queue" not in fax[0])
    advprint.CFG["printers_hidden"] = []
    advprint.write_config_file(advprint.CFG)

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
