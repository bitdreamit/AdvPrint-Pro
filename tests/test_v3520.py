r"""v3.5.20 - THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE
PRINT FINISH.

The owner asked (3.5.20):
  "When print through ipp complete print by hub but sender device it
   not show complete status it has simple bug for all Share Printing
   ipp related update 3.5.20 on base 3.5.19"

Root causes fixed in 3.5.20 (the hub always PRINTED the job - the
bug was status-only: the submitting device never learned the print
had finished):
  1. every IPP job group was missing job-printer-uri (REQUIRED by
     RFC 8011 4.3.2) - the strict sender stacks (Windows MS IPP
     Class Driver, Android Default Print Service, iOS PrintKit,
     CUPS) correlate the polled job by printer uri, so the status
     update was rejected and the sender stayed "pending/sent"
     forever while the hub had already printed;
  2. the job groups never carried time-at-completed (and open
     sessions reported time-at-creation in raw epoch seconds
     instead of the RFC printer-up-time units) - a finished job
     could not be finalised;
  3. the db state map left forwarded jobs pending forever and
     reported held jobs with no reason;
  4. Print-Job / Print-URI / Send-Document always answered a
     hardcoded pending instead of the job's real state.

This file locks the v3.5.20 release:
  1. the version bump surface carries 3.5.20,
  2. the IPP job-status fix (wire level + unit level + the LIVE
     sender-device cycle on a real hub: Windows-style Print-Job +
     Get-Job-Attributes polling until COMPLETED, the CUPS-style
     Create-Job + Send-Document session, the completed side of
     Get-Jobs, the per-printer queue echo),
  3. every carried guarantee (the fresh guide, the finish page,
     the no-blink card, the compact locked preview, the hide
     engine) is untouched.
"""
import io
import os
import re
import struct
import urllib.request

import pytest

from conftest import ROOT, wait_until

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
sys_path_added = False
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)

CONSOLE_PATHS = [os.path.join(HUB_DIR, "console.html"),
                 os.path.join(UNIX_HUB, "console.html")]
ADV_PATHS = [os.path.join(HUB_DIR, "advprint.py"),
             os.path.join(UNIX_HUB, "advprint.py")]


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.20)
# ============================================================

def test_v3520_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\d+\.\d+\.\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3520_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.21: the narrative is rebuilt every release - these pins
        # follow the CURRENT intro (the features stay locked below)
        assert "FAST PRINT" in t                      # v3.5.21 head
        assert "WARN-AND-GO" in t
        assert "hold_grace_seconds" in t
        assert "THE IPP JOB STATUS FIX" in t          # v3.5.20 carried
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "printer-up-time" in t
        assert "THE SENDER DEVICE SEES THE PRINT FINISH" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t   # 3.5.19 carried
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t            # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t
        assert "HIDE PRINTERS" in t                   # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t               # v3.5.13 carried


def test_v3520_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "%s"' % V in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "%s";' % V in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert ("· v%s" % V) in opts


def test_v3520_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3520_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.19", "3.5.18", "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    # the 1-Run 2-Open-the-guide finish page stays
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.19" not in ctl


def test_v3520_build_all_header_step17():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "18. v3.5.21 FAST PRINT" in ba
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba  # older kept
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. the IPP job-status fix - unit + wire level
# ============================================================

def test_v3520_state_map_is_complete():
    # every db status maps to an honest IPP state
    f = advprint._ipp_job_state_from_db
    assert f("queued") == (3, "none")
    assert f("scheduled") == (3, "none")
    assert f("held") == (3, "job-hold-until-specified")
    assert f("printing") == (4, "job-printing")
    assert f("printed") == (8, "job-completed-successfully")
    assert f("saved") == (8, "job-completed-successfully")
    # v3.5.20: forwarded is DONE from the sender's point of view
    assert f("forwarded") == (8, "job-completed-successfully")
    assert f("failed") == (7, "job-aborted-by-system")
    assert f("dead") == (7, "job-aborted-by-system")
    assert f("canceled") == (6, "job-canceled-by-user")


def test_v3520_up_time_units():
    # time-at-* values ride the printer-up-time clock (seconds since
    # START_TS), NEVER raw epoch
    up = advprint._ipp_up_units()
    assert 0 <= up < 10 * 365 * 24 * 3600        # sane uptime, no epoch
    assert advprint._ipp_up_units(advprint.START_TS + 125) == 125
    assert advprint._ipp_up_units(advprint.START_TS - 9999) == 0
    assert advprint._ipp_up_units(None) == up
    # db created_at (ISO text) -> epoch
    ep = advprint._ipp_row_epoch({"created_at": "2026-01-01T00:00:00"})
    assert ep is not None and ep > 1_700_000_000
    assert advprint._ipp_row_epoch({"created_at": "not-a-date"}) is None
    assert advprint._ipp_row_epoch({"created_at": None}) is None


def test_v3520_job_group_wire_shape():
    """Every job group the hub emits carries the FULL RFC 8011 job
    description - job-printer-uri (REQUIRED 4.3.2) + typed time-at-*
    stamps."""
    import time as _time
    ip_, port_ = advprint._ipp_uri_base()
    # a real-shaped terminal job: created moments ago, already done
    now_epoch = _time.time()
    g = advprint._ipp_job_group(168, 8, "job-completed-successfully",
                                name="My Doc", user="tester",
                                created=now_epoch,
                                size_kb=42, queue_slug="hp-laser")
    # walk the wire: name -> (tag, value)
    attrs = {}
    i = 1                                   # skip the group tag byte
    while i < len(g) - 1:
        tag = g[i]
        nl = int.from_bytes(g[i + 1:i + 3], "big")
        i += 3
        name = g[i:i + nl].decode()
        i += nl
        vl = int.from_bytes(g[i:i + 2], "big")
        val = g[i + 2:i + 2 + vl]
        i += 2 + vl
        if nl:
            attrs[name] = (tag, val)
    # the REQUIRED description is there, correctly typed
    assert attrs["job-id"] == (0x21, struct.pack(">i", 168))
    assert attrs["job-uri"][0] == 0x45
    assert b"/ipp/print/hp-laser/job/168" in attrs["job-uri"][1]
    # THE FIX: job-printer-uri echoes the per-printer queue URI
    assert attrs["job-printer-uri"][0] == 0x45
    assert attrs["job-printer-uri"][1] == \
        ("ipp://%s:%d/ipp/print/hp-laser" % (ip_, port_)).encode()
    assert attrs["job-state"] == (0x23, struct.pack(">i", 8))
    assert attrs["job-state-reasons"][1] == b"job-completed-successfully"
    # the time stamps are integers in PRINTER-UP-TIME units
    tcre = int.from_bytes(attrs["time-at-creation"][1], "big", signed=True)
    tproc = int.from_bytes(attrs["time-at-processing"][1], "big", signed=True)
    tcom = int.from_bytes(attrs["time-at-completed"][1], "big", signed=True)
    for tag, v in (attrs["time-at-creation"], attrs["time-at-processing"],
                   attrs["time-at-completed"]):
        assert tag == 0x21
        assert 0 <= int.from_bytes(v, "big", signed=True) < 10 ** 8, \
            "time-at-* must be printer-up-time units, not epoch"
    # the honest ordering: creation <= processing <= completed
    assert tproc >= tcre                    # seen terminal -> "now"
    assert tcom >= tproc
    # a creation BEFORE this hub run clamps to 0 (never epoch)
    g0 = advprint._ipp_job_group(169, 8, "job-completed-successfully",
                                 created=advprint.START_TS - 500)
    attrs0 = {}
    i = 1
    while i < len(g0) - 1:
        tag = g0[i]
        nl = int.from_bytes(g0[i + 1:i + 3], "big")
        i += 3
        name = g0[i:i + nl].decode()
        i += nl
        vl = int.from_bytes(g0[i:i + 2], "big")
        val = g0[i + 2:i + 2 + vl]
        i += 2 + vl
        if nl:
            attrs0[name] = (tag, val)
    assert int.from_bytes(attrs0["time-at-creation"][1], "big",
                          signed=True) == 0
    # a generic (no queue) group answers the generic URI
    g2 = advprint._ipp_job_group(1, 3, "none")
    attrs2 = {}
    i = 1
    while i < len(g2) - 1:
        tag = g2[i]
        nl = int.from_bytes(g2[i + 1:i + 3], "big")
        i += 3
        name = g2[i:i + nl].decode()
        i += nl
        vl = int.from_bytes(g2[i:i + 2], "big")
        val = g2[i + 2:i + 2 + vl]
        i += 2 + vl
        if nl:
            attrs2[name] = (tag, val)
    assert attrs2["job-printer-uri"][1] == \
        ("ipp://%s:%d/ipp/print" % (ip_, port_)).encode()


# ============================================================
# 3. the LIVE sender-device cycle on a real hub
# ============================================================

T_OP, T_JOB, T_END = 0x01, 0x02, 0x03
V_INT, V_BOOL, V_ENUM = 0x21, 0x22, 0x23
V_NAME, V_KEYWORD, V_URI, V_CHARSET, V_LANG = 0x42, 0x44, 0x45, 0x47, 0x48

MIN_PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
           b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
           b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 100]>>endobj\n"
           b"trailer<</Root 1 0 R>>\n%%EOF\n")


def _attr(tag, name, value):
    nb = name.encode()
    if isinstance(value, str):
        value = value.encode()
    return bytes([tag]) + len(nb).to_bytes(2, "big") + nb + \
        len(value).to_bytes(2, "big") + value


def _req(op, doc=b"", ver=(1, 1), rid=20, extra=None, uri_path="/ipp/print",
         port=None):
    """An IPP request like Windows/CUPS builds it."""
    out = bytearray()
    out += bytes(ver) + op.to_bytes(2, "big") + rid.to_bytes(4, "big")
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


def _int(name, n):
    return _attr(V_INT, name, struct.pack(">i", n))


def _ipp_post(hub, body):
    r = urllib.request.Request(hub.base + "/ipp/print", data=body,
                               headers={"Content-Type": "application/ipp"},
                               method="POST")
    with urllib.request.urlopen(r, timeout=10) as resp:
        assert resp.headers["Content-Type"] == "application/ipp"
        return resp.read()


def _parse(raw):
    """Walk an IPP response into [{name: (tag, value)}]."""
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


def _gval(groups, name, gidx=None):
    """Find an attribute in the first job group (or the given one)."""
    for gi, g in enumerate(groups):
        if gidx is not None and gi != gidx:
            continue
        if name in g:
            return g[name]
    raise AssertionError("attribute %r missing from response" % name)


IPP_PRINT_JOB = 0x0002
IPP_CREATE_JOB = 0x0005
IPP_SEND_DOCUMENT = 0x0006
IPP_GET_JOB_ATTR = 0x0009
IPP_GET_JOBS = 0x000A

IPP_JOB_PENDING, IPP_JOB_COMPLETED = 3, 8


@pytest.fixture()
def ipp_base(hub):
    """Pin the IPP URI base to THIS hub: other release-test modules in
    the full suite boot their own servers and rewrite CFG["port"] /
    CFG["share_lan"] while they run - _ipp_uri_base() must answer the
    base of the hub the sender device is actually talking to."""
    saved = {k: advprint.CFG.get(k) for k in ("port", "share_lan", "host")}
    advprint.CFG["port"] = int(hub.base.rsplit(":", 1)[1])
    advprint.CFG["share_lan"] = False
    yield ("127.0.0.1", advprint.CFG["port"])
    for k, v in saved.items():
        if v is not None:
            advprint.CFG[k] = v


def _jb(base, slug=""):
    """ipp://<ip>:<port>/ipp/print[/<slug>] bytes."""
    ip_, port_ = base
    return ("ipp://%s:%d/ipp/print%s"
            % (ip_, port_, ("/" + slug) if slug else "")).encode()


def test_v3520_windows_style_print_and_poll_to_completed(hub, clean_queue,
                                                         ipp_base):
    """THE EXACT SENDER-DEVICE CYCLE: Windows submits Print-Job to the
    shared queue, then POLLS Get-Job-Attributes until the job reaches
    a terminal state. Every poll must carry job-printer-uri, and the
    final state must be COMPLETED with a time-at-completed stamp in
    printer-up-time units."""
    port = int(hub.base.rsplit(":", 1)[1])
    advprint.RESUME_EVENT.clear()          # freeze: the job starts queued
    try:
        # ---- submit like Windows ----
        resp = _ipp_post(hub, _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                                   extra=[_attr(V_NAME, "job-name",
                                                "sender status test")]))
        status, groups = _parse(resp)
        assert status == 0
        jg = [g for g in groups if "job-id" in g][0]
        jid = int.from_bytes(jg["job-id"][1], "big", signed=True)
        # THE FIX, part 1: the FIRST response already carries the
        # REQUIRED job-printer-uri + the honest state
        assert jg["job-printer-uri"] == (V_URI, _jb(ipp_base))
        st = int.from_bytes(jg["job-state"][1], "big", signed=True)
        assert st == IPP_JOB_PENDING       # queue-mode: not yet printed
        assert b"time-at-creation" in resp
        # no epoch units anywhere in the stamps
        tcre = int.from_bytes(jg["time-at-creation"][1], "big", signed=True)
        assert 0 <= tcre < 10 ** 8

        # ---- poll like Windows ----
        def pending_seen():
            raw = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                                      extra=[_int("job-id", jid)]))
            stt, grps = _parse(raw)
            g = [g for g in grps if "job-id" in g][0]
            s = int.from_bytes(g["job-state"][1], "big", signed=True)
            return s == IPP_JOB_PENDING and \
                g["job-printer-uri"][1] == _jb(ipp_base)
        assert wait_until(pending_seen, timeout=5), \
            "the pending poll must answer pending + job-printer-uri"

        # ---- thaw: the hub prints, the sender must SEE it finish ----
        advprint.RESUME_EVENT.set()
        assert wait_until(lambda: hub.printed, timeout=10), \
            "the worker never printed the IPP job"

        def completed_seen():
            raw = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                                      extra=[_int("job-id", jid)]))
            stt, grps = _parse(raw)
            g = [g for g in grps if "job-id" in g][0]
            s = int.from_bytes(g["job-state"][1], "big", signed=True)
            return s == IPP_JOB_COMPLETED
        assert wait_until(completed_seen, timeout=10), \
            "the sender device never saw the COMPLETED state"
        raw = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                                  extra=[_int("job-id", jid)]))
        stt, grps = _parse(raw)
        g = [g for g in grps if "job-id" in g][0]
        assert g["job-printer-uri"][1] == _jb(ipp_base)
        assert g["job-state-reasons"][1] == b"job-completed-successfully"
        tcom = int.from_bytes(g["time-at-completed"][1], "big", signed=True)
        assert 0 <= tcom < 10 ** 8, \
            "time-at-completed must be printer-up-time units, not epoch"
    finally:
        advprint.RESUME_EVENT.set()


def test_v3520_cups_style_session_reports_completion(hub, clean_queue,
                                                     ipp_base):
    """macOS CUPS / iOS / Android submit Create-Job + Send-Document;
    the final Send-Document answer must carry the full description and
    the db job must poll to COMPLETED."""
    port = int(hub.base.rsplit(":", 1)[1])
    advprint.RESUME_EVENT.clear()
    try:
        raw = _ipp_post(hub, _req(IPP_CREATE_JOB, port=port,
                                  extra=[_attr(V_NAME, "job-name",
                                               "cups session")]))
        st, groups = _parse(raw)
        assert st == 0
        jg = [g for g in groups if "job-id" in g][0]
        sid = int.from_bytes(jg["job-id"][1], "big", signed=True)
        assert jg["job-printer-uri"] == (V_URI, _jb(ipp_base))

        raw = _ipp_post(hub, _req(
            IPP_SEND_DOCUMENT, MIN_PDF, port=port,
            extra=[_int("job-id", sid),
                   _attr(V_BOOL, "last-document",
                         struct.pack(">b", 1))]))
        st, groups = _parse(raw)
        assert st == 0
        jg = [g for g in groups if "job-id" in g][0]
        dbid = int.from_bytes(jg["job-id"][1], "big", signed=True)
        assert dbid != sid                      # the real db job id
        assert jg["job-printer-uri"] == (V_URI, _jb(ipp_base))

        advprint.RESUME_EVENT.set()
        assert wait_until(lambda: hub.printed, timeout=10)

        def done():
            r2 = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                                     extra=[_int("job-id", dbid)]))
            s2, g2 = _parse(r2)
            gg = [g for g in g2 if "job-id" in g][0]
            return int.from_bytes(gg["job-state"][1], "big",
                                  signed=True) == IPP_JOB_COMPLETED
        assert wait_until(done, timeout=10)
    finally:
        advprint.RESUME_EVENT.set()


def test_v3520_get_jobs_completed_side(hub, clean_queue, ipp_base):
    """which-jobs=completed lists the finished job WITH the full
    description (job-printer-uri + typed state)."""
    port = int(hub.base.rsplit(":", 1)[1])
    raw = _ipp_post(hub, _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                              extra=[_attr(V_NAME, "job-name", "done side")]))
    st, groups = _parse(raw)
    assert st == 0
    jid = int.from_bytes(
        [g for g in groups if "job-id" in g][0]["job-id"][1],
        "big", signed=True)
    assert wait_until(lambda: hub.printed, timeout=10)

    r2 = _ipp_post(hub, _req(IPP_GET_JOBS, port=port,
                             extra=[_attr(V_KEYWORD, "which-jobs",
                                          "completed")]))
    s2, g2 = _parse(r2)
    assert s2 == 0
    ours = [g for g in g2
            if "job-id" in g and
            int.from_bytes(g["job-id"][1], "big", signed=True) == jid]
    assert ours, "the finished job is missing from which-jobs=completed"
    g = ours[0]
    assert g["job-printer-uri"] == (V_URI, _jb(ipp_base))
    assert int.from_bytes(g["job-state"][1], "big",
                          signed=True) == IPP_JOB_COMPLETED


def test_v3520_per_printer_queue_echoes_its_own_uri(hub, clean_queue,
                                                    monkeypatch, ipp_base):
    """A per-printer queue's job answers with ITS queue URI - the
    sender added the printer as ipp://.../ipp/print/<printer> and
    correlates the job against THAT uri."""
    monkeypatch.setattr(advprint, "list_printers_cached",
                        lambda max_age=60.0: ["StubPrinter"])
    port = int(hub.base.rsplit(":", 1)[1])
    r = urllib.request.Request(
        hub.base + "/ipp/print/stubprinter",
        data=_req(IPP_PRINT_JOB, MIN_PDF, port=port,
                  extra=[_attr(V_NAME, "job-name", "queue echo")]),
        headers={"Content-Type": "application/ipp"}, method="POST")
    with urllib.request.urlopen(r, timeout=10) as resp:
        raw = resp.read()
    st, groups = _parse(raw)
    assert st == 0
    jg = [g for g in groups if "job-id" in g][0]
    assert jg["job-printer-uri"] == (V_URI, _jb(ipp_base, "stubprinter"))
    assert b"/ipp/print/stubprinter/job/" in jg["job-uri"][1]
    jid = int.from_bytes(jg["job-id"][1], "big", signed=True)
    assert wait_until(lambda: hub.printed, timeout=10)
    # the polled job on the queue keeps the queue URI
    r2 = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                             extra=[_int("job-id", jid)]))
    s2, g2 = _parse(r2)
    g = [g for g in g2 if "job-id" in g][0]
    assert g["job-printer-uri"] == (V_URI, _jb(ipp_base, "stubprinter"))


def test_v3520_forwarded_job_reads_completed(hub, clean_queue, ipp_base):
    """A job the hub FORWARDED to a peer is DONE for the sender - the
    poll must answer COMPLETED, never a pending forever."""
    port = int(hub.base.rsplit(":", 1)[1])
    advprint.RESUME_EVENT.clear()          # freeze: keep the race out
    try:
        raw = _ipp_post(hub, _req(IPP_PRINT_JOB, MIN_PDF, port=port,
                                  extra=[_attr(V_NAME, "job-name", "fwd")]))
        st, groups = _parse(raw)
        jid = int.from_bytes(
            [g for g in groups if "job-id" in g][0]["job-id"][1],
            "big", signed=True)
        advprint.db_update(jid, status="forwarded", peer="peer-hub")
        r2 = _ipp_post(hub, _req(IPP_GET_JOB_ATTR, port=port,
                                 extra=[_int("job-id", jid)]))
        s2, g2 = _parse(r2)
        g = [g for g in g2 if "job-id" in g][0]
        assert int.from_bytes(g["job-state"][1], "big",
                              signed=True) == IPP_JOB_COMPLETED
        assert g["job-state-reasons"][1] == b"job-completed-successfully"
        assert b"time-at-completed" in r2
    finally:
        advprint.RESUME_EVENT.set()


# ============================================================
# 4. the carried guarantees (nothing regressed)
# ============================================================

def test_v3520_carried_guide_and_finish_page():
    # /docs is STILL the fresh, version-free modern guide
    docs = advprint.DOCS_HTML
    assert "<title>AdvPrint Pro - Full Guide</title>" in docs
    assert not re.search(r"3\.5\.\d", docs)
    assert docs.count("data:image/jpeg;base64,") == 18
    # the finish page flow stays 1-Run 2-Open-the-guide
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'ExecShell "open" "http://127.0.0.1:9235/docs"' in nsi


def test_v3520_carried_no_blink_card_and_locked_preview():
    c = io.open(os.path.join(HUB_DIR, "console.html"),
                encoding="utf-8").read()
    assert "hiddenPrintersBox" in c
    t = adv()
    assert "IPP JOB STATUS FIX" in t
    # the compact locked preview stays: details ride the <title> and
    # the lock bar (one muted line), the old meta strip is gone
    i = t.find("_VIEW_LOCK_HTML")
    assert i > 0
    seg = t[i:i + 12000]
    assert "<title>" in seg and "VIEW LOCKED" in seg
    assert '<div class="meta">' not in seg          # old strip stays gone


def test_v3520_carried_hide_engine_untouched():
    t = adv()
    assert '"/printers/hide"' in t
    assert '"/printers/show"' in t
    assert "printers.hidden" in t
    assert "printers.hide_preset" in t


def test_v3520_twins_identical():
    for name in ("advprint.py", "console.html"):
        a = open(os.path.join(UNIX_HUB, name), "rb").read()
        b = open(os.path.join(HUB_DIR, name), "rb").read()
        assert a == b, "%s copies drifted" % name


# ============================================================
# 5. the release docs
# ============================================================

def test_v3520_release_docs_updated():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.20 - THE IPP JOB STATUS FIX" in ch
    assert "## v3.5.19 - THE MODERN VERSION-FREE GUIDE" in ch  # kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.20" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.20" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.20 - THE IPP JOB STATUS FIX" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.20.md"),
                 encoding="utf-8").read()
    assert "IPP JOB STATUS FIX" in rn
    assert "job-printer-uri" in rn
    assert "update 3.5.20 on base 3.5.19" in rn
