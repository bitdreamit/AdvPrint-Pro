r"""v3.5.17 - HIDE PRINTERS (the printer-section disable option)

The owner ordered:

  "update 3.5.16 to 3.5.17 continue update base on 3.5.16
   printer section disable option AdvPrint Pro - HIDE PRINTERS"

with the confirmed choices: lists only - card + hidden row -
one-click preset - full release.

This file locks the v3.5.17 release:

  1. The full version bump surface carries 3.5.17.
  2. THE HIDE ENGINE: config.json "printers_hidden"
     (deduped, capped at 64), printer_hide / printer_show /
     printer_hide_preset + hidden_printers /
     printer_is_hidden, audited as printers.hidden /
     printers.hide_preset / printers.shown.
  3. LISTS ONLY: hidden printers leave GET /printers (the ONE
     endpoint feeding the console destination picker, the
     extension popup and the child-PC picker); ?all=1 returns
     everything with hidden:true/false + hidden_printers +
     hidden_max for the Printers tab's grey card, and an old
     client can ignore the query parameter safely.
  4. NO LONGER SHARED: no IPP queue URL, no mDNS/Bonjour
     announce, the queue name stops resolving (and the
     queue-resolve memo is cleared on hide/show).
  5. STILL PRINTABLE BY NAME: enqueue_print / POST /print /
     rules / peer forwards are untouched; the peer probe asks
     ?all=1 so old-version peers fall back gracefully.
  6. CLI: printer-hide / printer-show NAME; printers marks
     hidden ones with [hidden]; help documents both.
  7. THE CONSOLE: Hide button on every printer card, the grey
     "Hidden printers" card with Unhide buttons and the
     one-click "Hide common virtuals (PDF / XPS / OneNote /
     Fax)" preset.
  8. Every v3.5.16 guarantee is carried (never-touches, the
     IP-feature removals, the twins + embedded console).
"""
import filecmp
import io
import json
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "VERSION.txt"),
                                     encoding="utf-8").read()).group(0)
EXT = os.path.join(ROOT, "extension")

ADV_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]
CONSOLE_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html"),
]

sys_path = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import advprint  # noqa: E402

STUB_PRINTERS = ["Microsoft Print to PDF", "HP Laser 103 107 108",
                 "OneNote (Desktop)", "Fax", "Microsoft XPS Document Writer"]

PRESET_VIRTUALS = ["Fax", "Microsoft Print to PDF",
                   "Microsoft XPS Document Writer", "OneNote (Desktop)"]


def adv():
    return io.open(ADV_PATHS[0], encoding="utf-8").read()


def con():
    return io.open(CONSOLE_PATHS[0], encoding="utf-8").read()


def _stub_printers(monkeypatch):
    monkeypatch.setattr(advprint, "list_printers", lambda: STUB_PRINTERS)
    monkeypatch.setattr(advprint, "list_printers_cached",
                        lambda max_age=0.0: list(STUB_PRINTERS))
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda: {n: "ready" for n in STUB_PRINTERS})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "HP Laser 103 107 108")


# ============================================================
# 1. the version bump surface (3.5.17)
# ============================================================

def test_v3517_version_txt():
    # v3.5.18: dynamic version (reads VERSION.txt) - the feature
    # guarantees stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as the de-pinned test_v3513).
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\d+\.\d+\.\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3517_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.18: the narrative is rebuilt every release - these
        # pins follow the CURRENT intro (the features themselves stay
        # locked below and by test_v3518.py)
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t          # v3.5.17 carried feature
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried


def test_v3517_extension_surface():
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


def test_v3517_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3517_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 7
    for old_v in ("3.5.16", "3.5.13"):
        if V != old_v:
            assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.16" not in ctl


def test_v3517_build_all_header_step14():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba   # older kept
    assert "12. v3.5.13 HISTORY VIEW LOCK" in ba


# ============================================================
# 2. the hide engine (core + config)
# ============================================================

def test_hide_config_key_registered():
    assert "printers_hidden" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES.get("printers_hidden") is list
    assert advprint.CFG.get("printers_hidden") == []
    assert advprint.PRINTERS_HIDDEN_MAX == 64


def test_hide_show_roundtrip_and_audit(cfg_reset):
    ok, msg = advprint.printer_hide("HP Laser 103 107 108",
                                    actor="pytest")
    assert ok and "hidden" in msg and "still printable" in msg
    assert advprint.printer_is_hidden("HP Laser 103 107 108")
    assert advprint.hidden_printers() == ["HP Laser 103 107 108"]
    ok2, msg2 = advprint.printer_hide("HP Laser 103 107 108",
                                      actor="pytest")
    assert ok2 and "already hidden" in msg2            # hide idempotent
    ok3, msg3 = advprint.printer_show("HP Laser 103 107 108",
                                      actor="pytest")
    assert ok3 and "unhidden" in msg3
    assert advprint.hidden_printers() == []
    ok4, msg4 = advprint.printer_show("HP Laser 103 107 108",
                                      actor="pytest")
    assert ok4 and "was not hidden" in msg4            # show idempotent
    events = [r["event"] for r in advprint.audit_list(limit=20)]
    assert "printers.hidden" in events
    assert "printers.shown" in events


def test_hide_rejects_empty_name():
    ok, msg = advprint.printer_hide("   ", actor="pytest")
    assert not ok and "empty" in msg
    ok2, msg2 = advprint.printer_show("", actor="pytest")
    assert not ok2 and "empty" in msg2


def test_hide_cap_64(cfg_reset, monkeypatch):
    for i in range(64):
        ok, _ = advprint.printer_hide("Printer %02d" % i, actor="pytest")
        assert ok
    assert len(advprint.hidden_printers()) == 64
    ok, msg = advprint.printer_hide("The 65th", actor="pytest")
    assert not ok and "full (64" in msg and "printer-show" in msg
    # the preset respects the same cap
    monkeypatch.setattr(advprint, "list_printers",
                        lambda: ["PDF virtual", "XPS virtual"])
    hits, _skipped = advprint.printer_hide_preset(actor="pytest")
    assert hits == []                                  # list is full
    # freeing one name lets exactly one more in
    advprint.printer_show("Printer 00", actor="pytest")
    hits2, _s2 = advprint.printer_hide_preset(actor="pytest")
    assert len(hits2) == 1                             # capped at 64 again


def test_hide_preset(cfg_reset, monkeypatch):
    monkeypatch.setattr(advprint, "list_printers", lambda: STUB_PRINTERS)
    hits, skipped = advprint.printer_hide_preset(actor="pytest")
    assert sorted(hits) == sorted(PRESET_VIRTUALS)
    assert skipped == []
    assert sorted(advprint.hidden_printers()) == sorted(hits)
    # a second press reports them as already hidden
    hits2, skipped2 = advprint.printer_hide_preset(actor="pytest")
    assert hits2 == [] and sorted(skipped2) == sorted(hits)
    events = [r["event"] for r in advprint.audit_list(limit=20)]
    assert "printers.hide_preset" in events
    # a NON-virtual printer is never touched by the preset
    assert not advprint.printer_is_hidden("HP Laser 103 107 108")


def test_post_config_printers_hidden_hygiene(hub, cfg_reset):
    code, d = hub.post("/config", body={
        "printers_hidden": ["  Alpha  ", "Alpha", "", "Beta",
                            "x" * 200]})
    assert code == 200 and d["ok"], d
    assert advprint.CFG["printers_hidden"] == ["Alpha", "Beta",
                                               "x" * 120]
    # a bulk import is truncated to the same HARD cap of 64
    big = ["P%03d" % i for i in range(80)]
    code2, d2 = hub.post("/config", body={"printers_hidden": big})
    assert code2 == 200 and d2["ok"], d2
    assert len(advprint.CFG["printers_hidden"]) == 64
    code3, d3 = hub.post("/config", body={"printers_hidden": []})
    assert code3 == 200 and advprint.CFG["printers_hidden"] == []


def test_persisted_config_carries_printers_hidden(monkeypatch, tmp_path):
    # the hide MUST land in config.json inside the data dir, 0600 -
    # exactly the POST /config write path (write_config_file)
    monkeypatch.setitem(advprint.CFG, "data_dir", str(tmp_path))
    ok, _ = advprint.printer_hide("Persisted Printer", actor="pytest")
    assert ok
    disk = json.load(io.open(os.path.join(str(tmp_path), "config.json"),
                             encoding="utf-8"))
    assert disk.get("printers_hidden") == ["Persisted Printer"]
    import stat
    mode = stat.S_IMODE(os.stat(os.path.join(str(tmp_path),
                                             "config.json")).st_mode)
    assert mode == 0o600
    ok2, _ = advprint.printer_show("Persisted Printer", actor="pytest")
    assert ok2
    disk2 = json.load(io.open(os.path.join(str(tmp_path), "config.json"),
                              encoding="utf-8"))
    assert disk2.get("printers_hidden") == []


# ============================================================
# 3. the HTTP surface (lists only + still printable by name)
# ============================================================

def test_get_printers_filters_hidden(hub, cfg_reset, monkeypatch):
    _stub_printers(monkeypatch)
    advprint.printer_hide("Microsoft Print to PDF", actor="pytest")
    advprint.printer_hide("OneNote (Desktop)", actor="pytest")
    code, d = hub.get("/printers")
    assert code == 200 and d["ok"]
    names = [p["name"] for p in d["printers"]]
    assert "Microsoft Print to PDF" not in names
    assert "OneNote (Desktop)" not in names
    assert "HP Laser 103 107 108" in names
    assert d.get("hidden_printers") == []          # plain view: empty
    # ?all=1 - the Printers tab view
    code2, d2 = hub.get("/printers?all=1")
    assert code2 == 200 and d2["ok"]
    hid = {p["name"]: p.get("hidden") for p in d2["printers"]}
    assert hid["Microsoft Print to PDF"] is True
    assert hid["OneNote (Desktop)"] is True
    assert hid["HP Laser 103 107 108"] is False
    assert sorted(d2["hidden_printers"]) == \
        ["Microsoft Print to PDF", "OneNote (Desktop)"]
    assert d2["hidden_max"] == 64


def test_all1_on_plain_printers_is_backward_safe(hub, cfg_reset,
                                                 monkeypatch):
    # an old console / old-version hub ignores unknown query params:
    # the route still answers 200 with the SAME shape (plus the two
    # new fields) so mixed fleets never break.
    _stub_printers(monkeypatch)
    code, d = hub.get("/printers?all=1")
    assert code == 200 and d["ok"] and "printers" in d
    assert d["hidden_printers"] == []


def test_hide_show_endpoints(hub, cfg_reset, monkeypatch):
    _stub_printers(monkeypatch)
    code, d = hub.post("/printers/hide", body={"name": "Fax"})
    assert code == 200 and d["ok"] and d["hidden_max"] == 64
    assert "Fax" in d["hidden_printers"]
    # idempotent
    code2, d2 = hub.post("/printers/hide", body={"name": "Fax"})
    assert code2 == 200 and d2["ok"] and "already hidden" in d2["message"]
    # empty name -> readable 400
    code3, d3 = hub.post("/printers/hide", body={"name": "   "})
    assert code3 == 400 and not d3["ok"]
    # show brings it back everywhere
    code4, d4 = hub.post("/printers/show", body={"name": "Fax"})
    assert code4 == 200 and d4["ok"] and "Fax" not in d4["hidden_printers"]
    # unknown name show is fine (idempotent)
    code5, d5 = hub.post("/printers/show", body={"name": "No Such Thing"})
    assert code5 == 200 and d5["ok"]
    events = [r["event"] for r in advprint.audit_list(limit=20)]
    assert "printers.hidden" in events and "printers.shown" in events


def test_hide_preset_endpoint(hub, cfg_reset, monkeypatch):
    _stub_printers(monkeypatch)
    code, d = hub.post("/printers/hide-preset", body={})
    assert code == 200 and d["ok"]
    assert sorted(d["hidden_now"]) == sorted(PRESET_VIRTUALS)
    assert "hid 4 virtual printer" in d["message"]
    code2, d2 = hub.get("/printers")
    names = [p["name"] for p in d2["printers"]]
    assert "Microsoft Print to PDF" not in names and "Fax" not in names
    events = [r["event"] for r in advprint.audit_list(limit=20)]
    assert "printers.hide_preset" in events


def test_hidden_printer_still_prints_by_name(hub, clean_queue,
                                             monkeypatch):
    _stub_printers(monkeypatch)
    advprint.printer_hide("HP Laser 103 107 108", actor="pytest")
    # the direct engine path accepts a hidden printer untouched
    jid, _dup = advprint.enqueue_print(
        "pdf", "hidden-by-name.pdf", b"%PDF-x",
        printer="HP Laser 103 107 108",
        dedupe=False, origin_ip="127.0.0.1", site="local")
    j = advprint.db_get(int(jid))
    assert j and j["printer"] == "HP Laser 103 107 108"
    # and the HTTP /print path too (rules / API jobs / peers ride it)
    code, d = hub.post("/print", body={
        "title": "hidden-by-name-http", "pdf_base64": "JVBERi0xLjQK",
        "printer": "HP Laser 103 107 108"})
    assert code == 200 and d.get("ok"), d
    advprint.printer_show("HP Laser 103 107 108", actor="pytest")


def test_ipp_queue_stops_resolving(hub, cfg_reset, monkeypatch):
    _stub_printers(monkeypatch)
    advprint.printer_hide("OneNote (Desktop)", actor="pytest")
    advprint._clear_queue_match_cache()
    # the queue name stops resolving (raw, slug and padded forms)
    assert advprint._ipp_queue_match("OneNote%20%28Desktop%29") == ""
    assert advprint._ipp_queue_match("onenote-desktop") == ""
    assert advprint._ipp_queue_match("OneNote (Desktop)") == ""
    # the visible one still resolves
    assert advprint._ipp_queue_match("HP%20Laser%20103%20107%20108") == \
        "HP Laser 103 107 108"
    # the HTTP landing page answers the GENERIC page for the hidden
    # queue (exactly like an unknown queue - no per-queue title)
    code, body = hub.get("/ipp/print/OneNote%20%28Desktop%29",
                         token=None)
    page = body.decode("utf-8", "replace") if isinstance(body, bytes) \
        else str(body)
    assert code == 200 and "IPP queue &ldquo;" not in page
    advprint.printer_show("OneNote (Desktop)", actor="pytest")
    advprint._clear_queue_match_cache()


def test_mdns_announce_excludes_hidden(cfg_reset, monkeypatch):
    _stub_printers(monkeypatch)
    advprint.printer_hide("Fax", actor="pytest")
    services = advprint._mdns_services()
    assert services[0][1] == "ipp/print"           # central queue stays
    assert any("OneNote" in (s[0] or "") for s in services)
    slugs = [s[4].lower() for s in services if s[4]]
    assert "fax" not in slugs                      # hidden: NOT announced
    advprint.printer_show("Fax", actor="pytest")
    services2 = advprint._mdns_services()
    slugs2 = [s[4].lower() for s in services2 if s[4]]
    assert "fax" in slugs2                         # unhidden: announced


def test_peer_forward_probes_all():
    # source-level lock: the peer probe asks ?all=1 so a forward naming
    # a printer the PEER hides still goes through, while old-version
    # peers ignore the unknown query parameter (graceful fallback).
    t = adv()
    assert 'url + "/printers?all=1"' in t
    # v3.5.18: the narrative is rebuilt every release - pin the
    # CURRENT carried wording (the ?all=1 code lock stays above)
    assert "still printable by exact name" in t


# ============================================================
# 4. the CLI
# ============================================================

def test_cli_printer_hide_and_show(tmp_path):
    import subprocess
    import sys
    hub_py = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
    env = dict(os.environ)
    env["ADVPRINT_DATA"] = str(tmp_path)

    def run(*a):
        return subprocess.run([sys.executable, hub_py] + list(a),
                              capture_output=True, text=True, env=env,
                              timeout=60)
    r1 = run("printer-hide", "CLI Hide Printer")
    assert r1.returncode == 0 and "[OK]" in r1.stdout, \
        r1.stdout + r1.stderr
    disk = json.load(io.open(os.path.join(str(tmp_path), "config.json"),
                             encoding="utf-8"))
    assert disk.get("printers_hidden") == ["CLI Hide Printer"]
    r2 = run("printer-hide", "CLI Hide Printer")
    assert r2.returncode == 0 and "already hidden" in r2.stdout
    r3 = run("printer-show", "CLI Hide Printer")
    assert r3.returncode == 0 and "[OK]" in r3.stdout
    disk2 = json.load(io.open(os.path.join(str(tmp_path), "config.json"),
                              encoding="utf-8"))
    assert disk2.get("printers_hidden") == []
    # usage errors exit 1 with a readable usage line
    r4 = run("printer-hide")
    assert r4.returncode == 1 and "usage:" in r4.stdout
    r5 = run("printer-show")
    assert r5.returncode == 1 and "usage:" in r5.stdout


def test_cli_printers_marks_hidden():
    t = adv()
    assert '"  [hidden]" if printer_is_hidden(p)' in t
    assert 'elif cmd == "printer-hide":' in t
    assert 'elif cmd == "printer-show":' in t
    assert 'printer_hide(args[1], actor="cli")' in t
    assert 'printer_show(args[1], actor="cli")' in t


def test_help_documents_the_commands():
    t = adv()
    assert "printer-hide NAME" in t
    assert "printer-show NAME" in t
    assert ("[hidden] marks hidden ones - v%s" % V) in t


# ============================================================
# 5. the console (ONE UI)
# ============================================================

def test_console_hide_button_on_every_card():
    c = con()
    assert ">Hide</button>" in c
    assert 'data-hide="' in c
    assert "Hide from every picker, IPP queue and Bonjour" in c


def test_console_hidden_card():
    c = con()
    assert 'id="hidePrintersCard"' in c
    assert "Hidden printers" in c
    assert "still printable by exact name" in c
    assert 'id="hiddenPrintersBox"' in c
    assert 'data-unhide="' in c
    assert ">Unhide</button>" in c
    assert "hrow" in c and "apslidein" in c       # the slide-in row


def test_console_preset_button():
    c = con()
    assert 'data-hpreset="1"' in c
    assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in c


def test_console_js_wiring():
    c = con()
    assert "var hiddenPrintersCache = [];" in c
    assert "async function loadPrintersAll(){" in c
    assert 'api("/printers?all=1")' in c
    assert "function renderHiddenBox(){" in c
    assert "function renderHiddenPrinters(list){" in c
    assert "/printers/hide" in c and "/printers/show" in c \
        and "/printers/hide-preset" in c
    # showTab hook + boot hook
    assert 'if (name === "printers") loadPrintersAll();' in c
    assert "loadPrintersAll();   /* v3.5.17 HIDE PRINTERS" in c


# ============================================================
# 6. delivery consistency + carried guarantees
# ============================================================

def test_twins_and_embedded_console():
    assert filecmp.cmp(ADV_PATHS[0], ADV_PATHS[1], shallow=False)
    assert filecmp.cmp(CONSOLE_PATHS[0], CONSOLE_PATHS[1], shallow=False)
    assert advprint.CONSOLE_HTML.strip() == con().strip()


def test_no_version_leftovers_on_bump_surfaces():
    surfaces = [
        (os.path.join(EXT, "manifest.json"), '"version": "3.5.16"'),
        (os.path.join(ROOT, "VERSION.txt"), "3.5.16 - built"),
        (os.path.join(ROOT, "installer", "setup.nsi"), "3.5.16"),
        (os.path.join(ROOT, "installer", "deb", "DEBIAN", "control"),
         "3.5.16"),
        (os.path.join(EXT, "popup.html"), 'id="ver">v3.5.16<'),
        (os.path.join(EXT, "content", "api.js"),
         '_apVerFallback = "3.5.16"'),
        (os.path.join(EXT, "options.html"), "· v3.5.16"),
    ]
    for p, forbidden in surfaces:
        t = io.open(p, encoding="utf-8").read()
        assert forbidden not in t, "%s still carries %r" % (p, forbidden)


def test_never_touches_ip_settings_carried():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        for m in ("netsh interface", "interface ip set", "set dnsservers",
                  "Set-DnsClient", "EnableStatic", "New-NetIPAddress",
                  "Tcpip\\Parameters"):
            assert m not in t, "%s carries %r" % (p, m)
        assert "netsh advfirewall" in t


def test_v3516_removals_still_absent():
    t = "\n".join(l for l in adv().splitlines()
                  if not l.startswith("VERSION_NAME = ("))
    for m in ("share_ip_lock", "share_last_ip", "share_ip_history",
              "share_use_mdns", "/share/ip/retry"):
        assert m not in t, m
    c = con()
    for m in ("Share IP lock", "shareIpCard", "share_use_mdns"):
        assert m not in c, m


def test_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.17 - HIDE PRINTERS" in ch
    assert "## v3.5.16 - FRESH 3.5.13 BASE" in ch          # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.17 (HIDE PRINTERS" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.17" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.17 - HIDE PRINTERS" in ap
    assert "/printers/hide-preset" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.17.md"),
                 encoding="utf-8").read()
    assert "HIDE PRINTERS" in rn
    assert "printers_hidden" in rn
    assert "SILENT WINDOWS" in rn          # carried-guarantee tokens
    assert "UNBREAKABLE DEB BUILD" in rn
    assert "SCANNER-PROOF" in rn
    assert "ONE POWER SWITCH" in rn
    assert "held_reason" in rn
    assert "REAL WINDOW BUTTONS" in rn


# ============================================================
# 10b. v3.5.17 FOLLOW-UP FIX - HIDDEN PRINTERS ARE NEVER LOADED
#      (owner: "no need try every time load call and load")
# ============================================================

def test_status_scan_drops_hidden(cfg_reset, monkeypatch):
    # the scan result carries NO hidden name - and the standing cache
    # loses it too, so NOTHING ever sees a hidden printer's state
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"VisA": "ready", "GhostOff": "offline"})
    advprint.printer_hide("GhostOff", actor="pytest")
    advprint._PS_CACHE["t"] = 0.0
    st = advprint.printers_status(force=True)
    assert st.get("VisA") == "ready"
    assert "GhostOff" not in st
    assert "GhostOff" not in advprint._PS_CACHE["v"]
    # a STANDING cache from before the hide is dropped too
    advprint._PS_CACHE["v"] = {"VisA": "ready", "GhostOff": "offline"}
    st3 = advprint.printers_status(force=True)
    assert "GhostOff" not in st3 and "GhostOff" not in advprint._PS_CACHE["v"]
    # the UNHIDE brings it back on the next scan (manual = loads again)
    advprint.printer_show("GhostOff", actor="pytest")
    st4 = advprint.printers_status(force=True)
    assert st4.get("GhostOff") == "offline"


def test_hide_flushes_status_cache_without_rescan(cfg_reset, monkeypatch):
    # the hide itself drops the name from the standing cache - with
    # ZERO new load (the scanner must NOT run again)
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"VisA": "ready", "GhostOff": "offline"})
    advprint._PS_CACHE["t"] = 0.0
    advprint.printers_status(force=True)
    assert "GhostOff" in advprint._PS_CACHE["v"]

    def _no_scan():
        raise AssertionError("hide triggered a NEW status load")
    monkeypatch.setattr(advprint, "_printer_status_unix", _no_scan)
    ok, _msg = advprint.printer_hide("GhostOff", actor="pytest")
    assert ok
    assert "GhostOff" not in advprint._PS_CACHE["v"]
    assert advprint._PS_CACHE["v"].get("VisA") == "ready"
    # the unhide restores nothing by itself - the next scan does
    ok2, _m2 = advprint.printer_show("GhostOff", actor="pytest")
    assert ok2


def test_all1_hidden_item_is_static(hub, cfg_reset, monkeypatch):
    # ?all=1: the hidden row answers from the config NAME - status is
    # the literal "hidden" (never the live scan) and it carries NO
    # ipp_queue / ipp_path (not shared). The visible row is untouched.
    monkeypatch.setattr(advprint, "list_printers", lambda: STUB_PRINTERS)
    monkeypatch.setattr(advprint, "list_printers_cached",
                        lambda max_age=0.0: list(STUB_PRINTERS))
    monkeypatch.setattr(advprint, "printers_status_cached",
                        lambda: {"Microsoft Print to PDF": "offline",
                                 "HP Laser 103 107 108": "ready"})
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "HP Laser 103 107 108")
    advprint.printer_hide("Microsoft Print to PDF", actor="pytest")
    code, d = hub.get("/printers?all=1")
    assert code == 200 and d["ok"]
    items = {p["name"]: p for p in d["printers"]}
    h = items["Microsoft Print to PDF"]
    assert h["hidden"] is True
    assert h["status"] == "hidden"          # static - never the scan
    assert "ipp_queue" not in h and "ipp_path" not in h
    assert h["is_default"] is False
    v = items["HP Laser 103 107 108"]
    assert v["hidden"] is False and v["status"] == "ready"
    assert "ipp_queue" in v                  # visible keeps its queue
    # the plain list (every picker) still filters the hidden one
    code2, d2 = hub.get("/printers")
    names2 = [p["name"] for p in d2["printers"]]
    assert "Microsoft Print to PDF" not in names2


def test_hidden_never_holds_and_prints_offline(hub, clean_queue,
                                               cfg_reset, monkeypatch):
    # the OS reports the printer OFFLINE - but it is HIDDEN: no hold
    # check, no status load, the instant job still prints by name
    # ("unknown printers never block")
    from conftest import wait_until
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"GhostOff": "offline"})
    monkeypatch.setattr(advprint, "list_printers", lambda: ["GhostOff"])
    monkeypatch.setattr(advprint, "list_printers_cached",
                        lambda max_age=0.0: ["GhostOff"])
    monkeypatch.setattr(advprint, "default_printer_cached",
                        lambda: "GhostOff")
    advprint.CFG["hold_offline"] = True
    advprint.printer_hide("GhostOff", actor="pytest")
    code, d = hub.post("/print", body={
        "title": "hidden-offline-prints", "pdf_base64": "JVBERi0xLjQK",
        "printer": "GhostOff", "queue": False})
    assert code == 200 and d.get("ok"), d
    assert d.get("auto_queued") is False       # NEVER held for hidden
    assert not d.get("held_reason")
    assert wait_until(lambda: (advprint.db_get(d["job_id"]) or {})
                      .get("status") == "printed", timeout=8), \
        advprint.db_get(d["job_id"])


def test_selfheal_never_rewrites_hidden_name(cfg_reset, monkeypatch):
    # a hidden name is INTENTIONAL - the v2.6.8 self-heal must not
    # "correct" it to another printer even when it looks doubled
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"HP Laser 103 107 108": "ready"})
    advprint._PS_CACHE["t"] = 0.0
    advprint.printer_hide("HP LaserHP Laser 103 107 108", actor="pytest")
    st = advprint.printers_status(force=True)
    fixed, _note = advprint.fix_printer_name(
        "HP LaserHP Laser 103 107 108", st)
    assert fixed is None, fixed
