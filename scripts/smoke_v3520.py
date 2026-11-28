#!/usr/bin/env python3
"""v3.5.20 release smoke - boots the REAL hub and probes the release.

v3.5.20 = the 3.5.19 code + THE IPP JOB STATUS FIX, exactly as the
owner ordered: "When print through ipp complete print by hub but
sender device it not show complete status it has simple bug for all
Share Printing ipp related update 3.5.20 on base 3.5.19".

The hub always PRINTED LAN jobs - the bug was status-only: the
sender device never learned the print had finished. This smoke
replays the exact flows real devices drive against the live HTTP
server (no printer, no browser needed):
  (1) WINDOWS-STYLE: Print-Job -> poll Get-Job-Attributes with the
      binary job-id until COMPLETED; every answer carries the
      REQUIRED job-printer-uri and the finish carries
      time-at-completed in PRINTER-UP-TIME units (never epoch).
  (2) CUPS-STYLE: Create-Job + Send-Document (last-document) - the
      final answer carries the full job description and the db job
      polls to COMPLETED.
  (3) GET-JOBS completed side lists the finished job with its
      description.
  (4) PER-PRINTER QUEUE: a job submitted to /ipp/print/<printer>
      keeps ITS queue URI on every answer.
  (5) FORWARDED job answers COMPLETED (never a pending forever).
  (6) The carried v3.5.19/3.5.18/3.5.17 surfaces are untouched:
      the fresh version-free guide, the no-blink hidden card, the
      hide engine.

Run:  python3 scripts/smoke_v3520.py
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

V = "3.5.20"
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


def _poll_until(base, port, jid, want, timeout=10):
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


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-smoke-3520-")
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
    check("health version 3.5.20",
          code == 200 and str(h.get("version", "")) == V,
          repr(h.get("version")))

    # ---- (1) THE WINDOWS-STYLE SENDER-DEVICE CYCLE ----
    print("-- the IPP job status fix (Windows-style cycle)")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke win")]))
    st, groups = _parse(raw)
    check("Print-Job answers successful-ok", st == 0)
    g = _job_group(groups)
    jid = int.from_bytes(g["job-id"][1], "big", signed=True)
    check("Print-Job response carries the REQUIRED job-printer-uri",
          g.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port),
          repr(g.get("job-printer-uri")))
    check("Print-Job response carries typed time-at-creation (up-time)",
          "time-at-creation" in g and
          _upunits(g, "time-at-creation") >= 0)
    check("queue-mode job answers PENDING first",
          _state(g) == IPP_JOB_PENDING)
    g2 = _poll_until(base, port, jid, IPP_JOB_COMPLETED)
    check("the sender SEES the job reach COMPLETED by polling",
          _state(g2) == IPP_JOB_COMPLETED)
    check("the poll answer ALWAYS carries job-printer-uri",
          g2.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port))
    check("COMPLETED carries job-completed-successfully",
          g2["job-state-reasons"][1] == b"job-completed-successfully")
    check("COMPLETED carries time-at-completed in PRINTER-UP-TIME units",
          "time-at-completed" in g2 and _upunits(g2, "time-at-completed") >= 0)
    tcre = _upunits(g2, "time-at-creation")
    tcom = _upunits(g2, "time-at-completed")
    check("time stamps order honestly (creation <= completed)",
          tcom >= tcre, "%d > %d" % (tcre, tcom))

    # ---- (2) THE CUPS-STYLE SESSION ----
    print("-- the IPP job status fix (CUPS-style session)")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_CREATE_JOB, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke cups")]))
    st, groups = _parse(raw)
    sid = int.from_bytes(_job_group(groups)["job-id"][1], "big", signed=True)
    check("Create-Job answers with job-printer-uri",
          _job_group(groups).get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port))
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_SEND_DOCUMENT, MIN_PDF, port=port,
                        extra=[_int("job-id", sid),
                               _attr(V_BOOL, "last-document",
                                     struct.pack(">b", 1))]))
    st, groups = _parse(raw)
    check("Send-Document answers successful-ok", st == 0)
    g = _job_group(groups)
    dbid = int.from_bytes(g["job-id"][1], "big", signed=True)
    check("Send-Document final answer carries job-printer-uri",
          g.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port),
          repr(g.get("job-printer-uri")))
    g2 = _poll_until(base, port, dbid, IPP_JOB_COMPLETED)
    check("the session's db job polls to COMPLETED",
          _state(g2) == IPP_JOB_COMPLETED)

    # ---- (3) GET-JOBS completed side ----
    print("-- the completed side of Get-Jobs")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_GET_JOBS, port=port,
                        extra=[_attr(V_KEYWORD, "which-jobs", "completed")]))
    st, groups = _parse(raw)
    ours = [g for g in groups
            if "job-id" in g and
            int.from_bytes(g["job-id"][1], "big", signed=True) == jid]
    check("which-jobs=completed lists the finished job",
          bool(ours))
    if ours:
        check("the completed listing carries job-printer-uri + state 8",
              ours[0].get("job-printer-uri") ==
              (V_URI, b"ipp://127.0.0.1:%d/ipp/print" % port) and
              _state(ours[0]) == IPP_JOB_COMPLETED)

    # ---- (4) PER-PRINTER QUEUE KEEPS ITS URI ----
    print("-- the per-printer queue echo")
    raw = ipp_post(base, "/ipp/print/hp-laser-103-107-108",
                   _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                        extra=[_attr(V_NAME, "job-name", "smoke queue")]))
    st, groups = _parse(raw)
    g = _job_group(groups)
    qjid = int.from_bytes(g["job-id"][1], "big", signed=True)
    check("queue-submitted job answers ITS queue URI",
          g.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print/hp-laser-103-107-108"
           % port), repr(g.get("job-printer-uri")))
    g2 = _poll_until(base, port, qjid, IPP_JOB_COMPLETED)
    check("the finished queue job KEEPS its queue URI",
          g2.get("job-printer-uri") ==
          (V_URI, b"ipp://127.0.0.1:%d/ipp/print/hp-laser-103-107-108"
           % port), repr(g2.get("job-printer-uri")))

    # ---- (5) FORWARDED job is DONE for the sender ----
    print("-- forwarded jobs read COMPLETED")
    code, body = post(base, "/print", {
        "title": "smoke fwd", "queue": False,
        "pdf_base64": __import__("base64").b64encode(MIN_PDF).decode()},
        tok=tok)
    fid = int(json.loads(body.decode()).get("job_id", 0))
    advprint.db_update(fid, status="forwarded", peer="peer-hub")
    raw = ipp_post(base, "/ipp/print",
                   _req(IPP_GET_JOB_ATTR, port=port,
                        extra=[_int("job-id", fid)]))
    st, groups = _parse(raw)
    g = _job_group(groups)
    check("a forwarded job answers COMPLETED + success reasons",
          _state(g) == IPP_JOB_COMPLETED and
          g["job-state-reasons"][1] == b"job-completed-successfully")
    check("the forwarded answer carries time-at-completed",
          "time-at-completed" in g and _upunits(g, "time-at-completed") >= 0)

    # ---- (6) the carried surfaces (nothing regressed) ----
    print("-- carried surfaces")
    code, _h, ui = get(base, "/ui", tok=tok)
    ui = ui.decode("utf-8", "replace")
    check("/ui stat card is v3.5.20",
          '<div class="v">v3.5.20</div>' in ui)
    check("/ui keeps the change-only hidden card (no blink)",
          "var _lastHiddenKey = null;" in ui and
          'if (key === _lastHiddenKey && '
          'box.style.display !== "none") return;' in ui)
    check("/ui About panel has NO stale Release notes button",
          'Release notes</button>' not in ui and
          'openDocs("d-notes")' not in ui)
    code, _h, body = get(base, "/docs?token=" + tok)
    body = body.decode("utf-8", "replace")
    check("/docs is still the fresh VERSION-FREE guide",
          code == 200 and "<title>AdvPrint Pro - Full Guide</title>"
          in body and "3.5." not in body and
          body.count("data:image/jpeg;base64,") == 18)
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
