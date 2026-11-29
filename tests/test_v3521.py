r"""v3.5.21 - FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT.

The owner asked (3.5.21):
  "Printing Time Faster needed when from other phpne pc ipp it take
   many time more then 1mim some time 5min but needed instant faster
   this process some timereceipt two pc in one itserve needed faster
   but this process very bad . how profetionaly it faster printing
   hub update 3.5.21 fastest improvement profetionaly and standard
   processing better improvment this speed.thanks"

Root causes fixed in 3.5.21 (the hub always PRINTED the job - the
minutes were lost between acceptance and the backend):
  1. Windows' DetectedErrorState 3 (Low Paper) and 5 (Low Toner) are
     LEVEL WARNINGS, but the old status map answered "paper-out" /
     "error" - with Printer status hold on, EVERY LAN / phone job
     sat HELD for minutes while Windows kept reporting the warning;
  2. a held job waited for the printer status to recover with NO
     bound - now the HOLD GRACE (hold_grace_seconds, default 45)
     prints a local (spooler-backed) job anyway; the OS spooler
     buffers the page and delivers it when the device answers;
  3. the worker's hold check ran the UNCACHED status scan inline
     (up to 8 s of PowerShell per job) - now it reads the
     never-blocking cached map (printer_ready_fast) and re-checks
     ONCE with a fresh scan before an actual hold;
  4. retry_base_seconds defaulted to 30 s - one transient failure
     cost a full minute; now 10 s, with a one-time marker-gated
     migration for existing configs;
  5. the held-release pass ran every 15 s - now every 8 s, on the
     cached map, applying the same grace.

This file locks the v3.5.21 release:
  1. the version bump surface carries 3.5.21,
  2. the FAST PRINT engine (warn-and-go map wire level, the grace
     in the worker AND in the release pass, the never-blocking
     reads, the fresh re-check, the migration, the 8 s throttle),
  3. every carried guarantee (the IPP job status fix, the fresh
     guide, the finish page, the no-blink card, the compact locked
     preview, the hide engine) is untouched.
"""
import io
import os
import re
import subprocess
import time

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
# 1. the version bump surface (3.5.21)
# ============================================================

def test_v3521_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\d+\.\d+\.\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3521_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # the release narrative names the FAST PRINT fixes AND the
        # carried 3.5.20/3.5.19/3.5.18/3.5.17 features
        assert "FAST PRINT" in t
        assert "SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT" in t
        assert "WARN-AND-GO STATUS MAP" in t
        assert "DetectedErrorState" in t
        assert "hold_grace_seconds" in t
        assert "printer_ready_fast" in t
        assert "retry_base_seconds" in t
        assert ".fastprint-migrated-3521" in t
        assert "THE IPP JOB STATUS FIX" in t           # 3.5.20 carried
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE SENDER DEVICE SEES THE PRINT FINISH" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t    # 3.5.19 carried
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t             # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t
        assert "HIDE PRINTERS" in t                    # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried


def test_v3521_extension_surface():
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


def test_v3521_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3521_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.20", "3.5.19", "3.5.18", "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    # the 1-Run 2-Open-the-guide finish page stays
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.20" not in ctl


def test_v3521_build_all_header_step18():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "18. v3.5.21 FAST PRINT" in ba
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba    # older kept
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


def test_v3521_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.21 - FAST PRINT - SHARED IPP PRINTING" in ch
    assert "## v3.5.20 - THE IPP JOB STATUS FIX" in ch      # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.21 (fast print" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.21 - FAST PRINT" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.21 - FAST PRINT" in ap
    assert "hold_grace_seconds" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.21.md"),
                 encoding="utf-8").read()
    assert "FAST PRINT" in rn
    assert "HOLD GRACE" in rn
    assert "printer_ready_fast" in rn
    assert "the sender device" in rn                        # carried
    assert "job-printer-uri" in rn                          # carried
    assert "SCANNER-PROOF" in rn                            # carried tokens
    assert "ONE POWER SWITCH" in rn


def test_v3521_guide_carries_fast_print_and_stays_version_free():
    docs = advprint.DOCS_HTML
    # the fast-path wording is in the guide
    assert "Fast printing built in" in docs
    assert "hold_grace_seconds" in docs
    assert "after the hold grace the job prints anyway" in docs
    assert "the same 45 s hold grace applies" in docs
    # the guide stays VERSION-FREE (the owner's standing order)
    assert not re.findall(r"3\.5\.\d", docs)
    assert not re.findall(r"[Vv]ersion 3\.", docs)


# ============================================================
# 2. THE WARN-AND-GO STATUS MAP (the Windows DetectedErrorState fix)
# ============================================================

def _win_status(monkeypatch, rows):
    """Run _printer_status_windows against crafted PowerShell output.
    rows: list of 'name|pstat|derr|workoffline' strings."""
    class R:
        def __init__(self, out):
            self.stdout = out
            self.stderr = ""
            self.returncode = 0

    monkeypatch.setattr(advprint.subprocess, "run",
                        lambda *a, **k: R("\n".join(rows) + "\n"))
    return advprint._printer_status_windows()


def test_v3521_low_paper_and_low_toner_never_block(monkeypatch):
    st = _win_status(monkeypatch, [
        "LaserLow|3|3|0",     # PrinterStatus Idle, DetectedErrorState 3
        "InkLow|3|5|0",       # Low Toner warning
        "NoErr|3|2|0",        # No Error
        "Unknown|2|0|0",      # Unknown states - still printable
    ])
    assert st["LaserLow"] == "ready"          # was "paper-out" - HELD
    assert st["InkLow"] == "ready"            # was "error" - HELD
    assert st["NoErr"] == "ready"
    assert st["Unknown"] == "ready"


def test_v3521_real_blockers_stay_blocking(monkeypatch):
    st = _win_status(monkeypatch, [
        "NoPaper|3|4|0",      # Out of Paper
        "NoToner|3|6|0",      # No Toner
        "DoorOpen|3|7|0",     # Door Open
        "Jam|3|8|0",          # Jammed
        "NetDown|3|9|0",      # Offline
        "Service|3|10|0",     # Service Requested
        "WorkOff|3|2|1",      # WorkOffline = TRUE
        "PStat7|7|2|0",       # PrinterStatus 7 = Offline
        "PStat6|6|2|0",       # PrinterStatus 6 = Stopped Printing
    ])
    assert st["NoPaper"] == "paper-out"
    assert st["NoToner"] == "error"
    assert st["DoorOpen"] == "error"
    assert st["Jam"] == "offline"
    assert st["NetDown"] == "error"      # derr 9 keeps its historical label
    assert st["Service"] == "error"
    assert st["WorkOff"] == "offline"
    assert st["PStat7"] == "offline"
    assert st["PStat6"] == "error"


# ============================================================
# 3. THE PRINT PATH NEVER STOPS TO SCAN (printer_ready_fast)
# ============================================================

def test_v3521_fast_read_never_spawns_a_scan(monkeypatch):
    def _no_scan(*a, **k):
        raise AssertionError("the print path spawned a status scan")
    monkeypatch.setattr(advprint, "_printer_status_windows", _no_scan)
    monkeypatch.setattr(advprint, "_printer_status_unix", _no_scan)
    monkeypatch.setattr(advprint, "printers_status", _no_scan)
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "CachedLaser")
    advprint._PS_CACHE["t"] = time.time()
    advprint._PS_CACHE["v"] = {"CachedLaser": "ready", "Other": "offline"}
    assert advprint.printer_ready_fast("CachedLaser") == "ready"
    assert advprint.printer_ready_fast("") == "ready"      # default cached
    assert advprint.printer_ready_fast("Missing") == "unknown"
    assert advprint.printer_ready_fast() == "ready"
    # empty standing cache -> unknown (never blocks, never scans)
    advprint._PS_CACHE["v"] = {}
    assert advprint.printer_ready_fast("CachedLaser") == "unknown"


def test_v3521_warning_printer_prints_without_hold(hub, clean_queue,
                                                   monkeypatch):
    # a printer whose ONLY condition is a low-paper / low-toner style
    # warning answers READY from the map - the job goes straight to the
    # backend, no hold, no audit
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda max_age=20.0: {"WarnLaser": "ready"})
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"WarnLaser": "ready"})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "WarnLaser")
    code, d = hub.post("/print", {"text": "warn-and-go", "title": "wag",
                                  "printer": "WarnLaser"})
    assert code == 200 and d.get("ok"), d
    assert d.get("auto_queued") is False
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "printed", timeout=8), \
        advprint.db_get(d["job_id"])
    assert not [a for a in advprint.audit_list(50, "print.held")
                if a.get("job_id") == d["job_id"]]


def test_v3521_fresh_recheck_before_hold(hub, clean_queue, monkeypatch):
    # the CACHED layer says offline (stale by up to 20 s) - before the
    # hub actually holds a local job it re-checks ONCE with a FRESH
    # scan; the printer is answering now -> the job prints, no hold
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")       # stale cache lies
    seen = []

    def fake_ps(force=False):
        seen.append(force)
        return {"StalePrinter": "ready"}                 # fresh scan truth

    monkeypatch.setattr(advprint, "printers_status", fake_ps)
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "StalePrinter")
    code, d = hub.post("/print", {"text": "stale cache", "title": "frc",
                                  "printer": "StalePrinter"})
    assert code == 200 and d.get("ok"), d
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "printed", timeout=8), \
        advprint.db_get(d["job_id"])
    assert True in seen, "the fresh re-check never ran"
    assert not [a for a in advprint.audit_list(50, "print.held")
                if a.get("job_id") == d["job_id"]]


# ============================================================
# 4. THE HOLD GRACE (hold_grace_seconds, default 45)
# ============================================================

def test_v3521_hold_grace_prints_through(hub, clean_queue, monkeypatch):
    # printer REALLY still offline after a fresh re-check, and the job
    # has waited past the grace -> it prints ANYWAY; the OS spooler
    # buffers the page and delivers when the device answers
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")
    monkeypatch.setattr(advprint, "printers_status",
                        lambda force=False: {"GhostOff": "offline"})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "GhostOff")
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    code, d = hub.post("/print", {"text": "grace prints", "title": "gr1",
                                  "printer": "GhostOff"})
    assert code == 200 and d.get("ok"), d
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "printed", timeout=8), \
        advprint.db_get(d["job_id"])
    audits = advprint.audit_list(50, "print.grace")
    assert any(a.get("job_id") == d["job_id"] for a in audits)


def test_v3521_hold_grace_zero_is_strict(hub, clean_queue, cfg_reset,
                                         monkeypatch):
    # hold_grace_seconds: 0 -> the old strict wait-forever behavior
    monkeypatch.setitem(advprint.CFG, "hold_grace_seconds", 0)
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")
    monkeypatch.setattr(advprint, "printers_status",
                        lambda force=False: {"GhostOff": "offline"})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "GhostOff")
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    code, d = hub.post("/print", {"text": "strict hold", "title": "gr0",
                                  "printer": "GhostOff"})
    assert code == 200 and d.get("ok"), d
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "held", timeout=8), \
        advprint.db_get(d["job_id"])
    assert not [a for a in advprint.audit_list(50, "print.grace")
                if a.get("job_id") == d["job_id"]]


def test_v3521_hold_grace_young_job_still_holds(hub, clean_queue,
                                                monkeypatch):
    # inside the grace window the job is HELD exactly like before
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")
    monkeypatch.setattr(advprint, "printers_status",
                        lambda force=False: {"GhostOff": "offline"})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "GhostOff")
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 5.0)
    code, d = hub.post("/print", {"text": "young job", "title": "gry",
                                  "printer": "GhostOff"})
    assert code == 200 and d.get("ok"), d
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "held", timeout=8), \
        advprint.db_get(d["job_id"])


@pytest.fixture()
def dest_reset(hub):
    """Snapshot every destination config key; restore afterwards
    (same contract as test_dest.py's fixture)."""
    snap = {k: advprint.CFG.get(k) for k in
            ("dest_mode", "printer", "ip_printer_host",
             "ip_printer_port", "ip_printer_proto", "hold_offline",
             "instant_auto_queue", "share_lan", "ipp_printer",
             "raw_printer_port")}
    yield hub
    advprint.CFG.update({k: v for k, v in snap.items()})
    advprint.build_health_snapshot()


def test_v3521_ip_dest_never_grace_prints(hub, dest_reset, clean_queue,
                                          monkeypatch):
    # direct IP destinations have NO spooler buffer - they keep the
    # strict wait even far past the grace
    monkeypatch.setitem(advprint.CFG, "dest_mode", "ip")
    monkeypatch.setitem(advprint.CFG, "ip_printer_host", "127.0.0.1")
    monkeypatch.setitem(advprint.CFG, "ip_printer_port", 1)
    monkeypatch.setitem(advprint.CFG, "ip_printer_proto", "raw")
    monkeypatch.setattr(advprint, "ip_printer_probe", lambda d, t=3.0:
                        "offline")
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    code, d = hub.post("/print", {"text": "ip strict", "title": "ipg"})
    assert code == 200 and d.get("ok"), d
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "held", timeout=8), \
        advprint.db_get(d["job_id"])
    assert not [a for a in advprint.audit_list(50, "print.grace")
                if a.get("job_id") == d["job_id"]]


def _seed_held(printer="HoldLaser", title="held-seed"):
    fid = advprint.db_add("a4", title, printer, 1, "/tmp/hold-seed.pdf",
                          "pytest", "-", status="held",
                          held_reason="seed")
    return fid


def test_v3521_release_pass_grace_requeues(hub, clean_queue, monkeypatch):
    jid = _seed_held()
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda max_age=20.0: {"HoldLaser": "offline"})
    monkeypatch.setattr(advprint, "_dest_is_spooler_backed",
                        lambda p: True)
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    advprint._UNHOLD_TS[0] = 0.0
    advprint._release_held_jobs()
    row = advprint.db_get(jid)
    assert row["status"] == "queued", row
    audits = advprint.audit_list(50, "print.requeued")
    assert any("hold grace" in str(a.get("details") or "")
               for a in audits if a.get("job_id") == jid)


def test_v3521_release_pass_strict_when_no_grace(hub, clean_queue,
                                                 monkeypatch):
    monkeypatch.setitem(advprint.CFG, "hold_grace_seconds", 0)
    jid = _seed_held(title="held-strict")
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda max_age=20.0: {"HoldLaser": "offline"})
    monkeypatch.setattr(advprint, "_dest_is_spooler_backed",
                        lambda p: True)
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    advprint._UNHOLD_TS[0] = 0.0
    advprint._release_held_jobs()
    assert advprint.db_get(jid)["status"] == "held"


def test_v3521_release_pass_throttled_to_8s(hub, clean_queue,
                                            monkeypatch):
    jid = _seed_held(title="held-throttle")
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda max_age=20.0: {"HoldLaser": "offline"})
    monkeypatch.setattr(advprint, "_dest_is_spooler_backed",
                        lambda p: True)
    monkeypatch.setattr(advprint, "_job_age_seconds", lambda job: 1000.0)
    advprint._UNHOLD_TS[0] = time.time() - 7.0      # inside the window
    advprint._release_held_jobs()
    assert advprint.db_get(jid)["status"] == "held"
    advprint._UNHOLD_TS[0] = time.time() - 9.0      # past the 8 s gate
    advprint._release_held_jobs()
    assert advprint.db_get(jid)["status"] == "queued"


# ============================================================
# 5. FASTER RETRIES + THE ONE-TIME MIGRATION
# ============================================================

def test_v3521_retry_default_is_10():
    # the DEFAULTS live in the source CFG literal - other tests may
    # legitimately mutate the running CFG (a retry-off test sets 0), so
    # the release default is pinned at the source
    src = adv()
    assert '"retry_base_seconds": 10,' in src
    assert '"hold_grace_seconds": 45,' in src
    assert "hold_grace_seconds" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES.get("hold_grace_seconds") is int


def test_v3521_fastprint_migration(tmp_path, monkeypatch):
    import json
    monkeypatch.setitem(advprint.CFG, "data_dir", str(tmp_path))
    # 1. an old config carries the old default 30 -> upgraded ONCE
    advprint.CFG["retry_base_seconds"] = 30
    advprint.fastprint_migrate()
    assert advprint.CFG["retry_base_seconds"] == 10
    marker = tmp_path / ".fastprint-migrated-3521"
    assert marker.is_file()
    disk = json.loads((tmp_path / "config.json").read_text(
        encoding="utf-8"))
    assert disk["retry_base_seconds"] == 10
    # 2. a deliberate value (45) is NEVER touched
    marker.unlink()
    advprint.CFG["retry_base_seconds"] = 45
    advprint.fastprint_migrate()
    assert advprint.CFG["retry_base_seconds"] == 45
    # 3. the marker gates it: setting 30 back by hand keeps it
    advprint.CFG["retry_base_seconds"] = 30
    advprint.fastprint_migrate()
    assert advprint.CFG["retry_base_seconds"] == 30


def test_v3521_health_snapshot_carries_grace(hub):
    snap = advprint.build_health_snapshot()
    assert snap["hold_grace_seconds"] == 45
    assert "hold_offline" in snap


# ============================================================
# 6. the twins + the carried guarantees
# ============================================================

def test_v3521_twins_byte_identical():
    a = io.open(os.path.join(UNIX_HUB, "advprint.py"), "rb").read()
    b = io.open(os.path.join(HUB_DIR, "advprint.py"), "rb").read()
    assert a == b
    ca = io.open(os.path.join(UNIX_HUB, "console.html"), "rb").read()
    cb = io.open(os.path.join(HUB_DIR, "console.html"), "rb").read()
    assert ca == cb


def test_v3521_engine_helpers_exist():
    # the lock surface: the fast reader, the age helper, the
    # spooler-backed check and the migration are REAL module members
    assert callable(advprint.printer_ready_fast)
    assert callable(advprint._job_age_seconds)
    assert callable(advprint._dest_is_spooler_backed)
    assert callable(advprint.fastprint_migrate)
    # the worker really calls the fast reader (source pin)
    src = adv()
    assert "pstat = printer_ready_fast(_hold_tgt)" in src
    assert "printers_status(force=True)" in src          # fresh re-check
    assert 'CFG.get("hold_grace_seconds", 45)' in src
    assert "print.grace" in src                          # the audit event
    # the release pass reads the cached map + the 8 s throttle
    assert "st = printers_status_cached()" in src
    assert 'time.time() - _UNHOLD_TS[0] < 8' in src
