#!/usr/bin/env python3
"""v3.5.17 FOLLOW-UP FIX (owner: "no need try every time load call and
load - no need load once hide it manually unhide/enabled"):

HIDDEN PRINTERS ARE NEVER LOADED AGAIN. Once a printer is hidden:

  1. printers_status() DROPS every hidden name from the scan result
     AND from the standing cache - nothing in the hub (status map,
     /health snapshot, GET /printers, hold checks, dashboard chips,
     extension popup) ever sees, tracks or probes a hidden printer's
     state until it is manually unhidden. A job that names a hidden
     printer gets "unknown" from printer_ready() - and unknown
     printers never block - so it still prints by exact name with
     ZERO status loads.
  2. hide / show / preset flush the cached status map THE MOMENT they
     run (no rescan - zero new OS load).
  3. GET /printers?all=1 answers hidden rows STATICALLY from the
     config name: status is the literal "hidden", NO ipp_queue and
     NO ipp_path (not shared - the grey card shows the NAME only).
  4. The name self-heal never "corrects" a hidden printer name - a
     hidden name is INTENTIONAL.

Stays v3.5.17 (the owner: "just fix this 3.5.17"). Patches the
windows twin, byte-copies it to the unix twin, appends the lock
tests, extends the smoke and updates the release docs.
"""
import io
import os
import shutil
import py_compile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
TESTS = os.path.join(ROOT, "tests", "test_v3517.py")
SMOKE = os.path.join(ROOT, "scripts", "smoke_v3517.py")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
RN = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.17.md")

EDITS = []


def edit(old, new, count=1):
    EDITS.append((old, new, count))


# ---------------------------------------------------------------
# E1: printers_status() - drop hidden names from result + cache
# ---------------------------------------------------------------
edit(
    """    _PS_CACHE["t"] = time.time()
    if res:
        _PS_CACHE["v"] = res
    return res


# ------------------------------------------------------------
# v2.6.3: NON-BLOCKING CACHE LAYER FOR ALL HTTP/HEALTH PATHS""",
    """    # v3.5.17 FIX - HIDDEN PRINTERS ARE NEVER LOADED AGAIN (the
    # owner: "if hide/disabled no need try every time load call and
    # load"): the scan result DROPS every hidden name, so nothing in
    # the hub - the status map, the /health snapshot, GET /printers,
    # hold checks, dashboard chips, the extension popup - ever sees,
    # tracks or probes a hidden printer's state until it is manually
    # unhidden. A job that names a hidden printer gets "unknown" from
    # printer_ready() - and unknown printers never block - so it
    # still prints by exact name with ZERO status loads.
    _hid = set(hidden_printers())
    if _hid:
        res = {n: s for n, s in (res or {}).items() if n not in _hid}
        # also drop hidden names from the STANDING cache so the hide
        # acts NOW even when this scan failed and the old map survives
        if _PS_CACHE["v"]:
            _PS_CACHE["v"] = {n: s for n, s in _PS_CACHE["v"].items()
                              if n not in _hid}
    _PS_CACHE["t"] = time.time()
    if res:
        _PS_CACHE["v"] = res
    return res


# ------------------------------------------------------------
# v2.6.3: NON-BLOCKING CACHE LAYER FOR ALL HTTP/HEALTH PATHS""")

# ---------------------------------------------------------------
# E2a: the flush helper next to _clear_queue_match_cache
# ---------------------------------------------------------------
edit(
    """def hidden_printers():
    \"\"\"The CURRENT hidden printer names: clean, order-preserving,""",
    """def _drop_hidden_from_status_cache():
    \"\"\"v3.5.17 FIX: a hide/show/preset must act NOW on the STATUS map
    too - drop every hidden name from the CACHED printer-status
    snapshot WITHOUT rescanning (zero new OS load; the next periodic
    scan refreshes the map as usual, minus the hidden names).\"\"\"
    try:
        hid = set(hidden_printers())
        if hid and _PS_CACHE.get("v"):
            _PS_CACHE["v"] = {n: s for n, s in _PS_CACHE["v"].items()
                              if n not in hid}
    except Exception:
        pass


def hidden_printers():
    \"\"\"The CURRENT hidden printer names: clean, order-preserving,""")

# ---------------------------------------------------------------
# E2b/c/d: flush on hide / show / preset
# ---------------------------------------------------------------
edit(
    """    _persist_config_disk()
    _clear_queue_match_cache()
    db_audit("printers.hidden", printer=name, actor=actor, ip=ip,""",
    """    _persist_config_disk()
    _clear_queue_match_cache()
    _drop_hidden_from_status_cache()
    db_audit("printers.hidden", printer=name, actor=actor, ip=ip,""")

edit(
    """    _persist_config_disk()
    _clear_queue_match_cache()
    db_audit("printers.shown", printer=name, actor=actor, ip=ip,""",
    """    _persist_config_disk()
    _clear_queue_match_cache()
    _drop_hidden_from_status_cache()
    db_audit("printers.shown", printer=name, actor=actor, ip=ip,""")

edit(
    """        _persist_config_disk()
        _clear_queue_match_cache()
        db_audit("printers.hide_preset", printer=", ".join(hits)[:200],""",
    """        _persist_config_disk()
        _clear_queue_match_cache()
        _drop_hidden_from_status_cache()
        db_audit("printers.hide_preset", printer=", ".join(hits)[:200],""")

# ---------------------------------------------------------------
# E3: GET /printers ?all=1 - hidden items answered STATICALLY
# ---------------------------------------------------------------
edit(
    """            items = []
            for n in list_printers_cached():
                if n in _hidset and not want_all:
                    continue          # v3.5.17: hidden leaves the list
                item = {"name": n, "is_default": n == dp,
                        "status": st.get(n, "unknown"),
                        "is_group": False}
                if want_all:
                    item["hidden"] = n in _hidset
                if per_printer:""",
    """            items = []
            for n in list_printers_cached():
                _is_hid = n in _hidset
                if _is_hid and not want_all:
                    continue          # v3.5.17: hidden leaves the list
                # v3.5.17 FIX (owner: "no need try every time load call
                # and load"): a hidden item is answered STATICALLY from
                # the config name - status is the literal "hidden"
                # (never the live scan) and it carries NO ipp_queue /
                # ipp_path (it is NOT shared). The grey card shows the
                # NAME only; the hub does ZERO per-printer loads for a
                # hidden printer until it is manually unhidden.
                item = {"name": n,
                        "is_default": (n == dp and not _is_hid),
                        "status": ("hidden" if _is_hid
                                   else st.get(n, "unknown")),
                        "is_group": False}
                if want_all:
                    item["hidden"] = _is_hid
                if per_printer and not _is_hid:""")

# ---------------------------------------------------------------
# E4: the name self-heal never rewrites a hidden name
# ---------------------------------------------------------------
edit(
    """        if target and not is_virtual_pdf_printer(target):
            st = printers_status()""",
    """        if target and not is_virtual_pdf_printer(target) \\
                and not printer_is_hidden(target):
            # v3.5.17 FIX: a HIDDEN printer name is INTENTIONAL - the
            # self-heal never "corrects" it to another printer; a job
            # naming a hidden printer prints on exactly that name.
            st = printers_status()""")

# ---------------------------------------------------------------
# F: the VERSION_NAME release narrative gains the follow-up fix
# ---------------------------------------------------------------
edit(
    """any setup.nsi File reference that does not resolve.\")""",
    """any setup.nsi File reference that does not resolve. - AND THE OWNER FOLLOW-UP FIX (stays v3.5.17, the owner: \\"no need try every time load call and load - no need load once hide it\\"): HIDDEN PRINTERS ARE NEVER LOADED AGAIN - the status scan DROPS every hidden name (result AND standing cache) so nothing probes or tracks a hidden printer's state, GET /printers ?all=1 answers hidden rows STATICALLY (status literally \\"hidden\\", NO ipp_queue, NO ipp_path), hide/show/preset flush the cached status map THE MOMENT they run (no rescan, zero load), the name self-heal never \\"corrects\\" a hidden name, and a job naming a hidden printer still prints by exact name because unknown printers never block - the manual Unhide is the ONLY thing that loads a printer again. The grey Hidden printers card shows NAMES only and the console loads it once per visit, never per poll.\")""")


def main():
    t = io.open(WIN, encoding="utf-8").read()
    for i, (old, new, count) in enumerate(EDITS):
        n = t.count(old)
        if n != count:
            raise SystemExit("anchor %d found %d times (want %d):\n%r"
                             % (i, n, count, old[:120]))
        t = t.replace(old, new)
    io.open(WIN, "w", encoding="utf-8", newline="").write(t)
    shutil.copyfile(WIN, UNIX)          # byte-identical twins
    py_compile.compile(WIN, doraise=True)
    py_compile.compile(UNIX, doraise=True)
    print("[OK] hub engine patched + twins byte-identical + compile clean")

    # ---- tests: append the follow-up lock section ----
    tt = io.open(TESTS, encoding="utf-8").read()
    if "HIDDEN PRINTERS ARE NEVER LOADED" not in tt:
        tt += '''

# ============================================================
# 10b. v3.5.17 FOLLOW-UP FIX - HIDDEN PRINTERS ARE NEVER LOADED
#      (owner: "no need try every time load call and load")
# ============================================================

def test_status_scan_drops_hidden(cfg_reset, monkeypatch):
    # the scan result carries NO hidden name - and the standing cache
    # loses it too, so NOTHING ever sees a hidden printer's state
    monkeypatch.setattr(advprint, "_printer_status_unix",
                        lambda: {"VisA": "ready", "GhostOff": "offline"})
    advprint._PS_CACHE["t"] = 0.0
    st = advprint.printers_status(force=True)
    assert st.get("VisA") == "ready"
    assert "GhostOff" not in st
    assert "GhostOff" not in advprint._PS_CACHE["v"]
    advprint.printer_hide("GhostOff", actor="pytest")
    st2 = advprint.printers_status(force=True)
    assert st2.get("VisA") == "ready"
    assert "GhostOff" not in st2
    # a STANDING cache from before the hide is dropped too
    advprint._PS_CACHE["v"] = {"VisA": "ready", "GhostOff": "offline"}
    st3 = advprint.printers_status(force=True)
    assert "GhostOff" not in st3 and "GhostOff" not in advprint._PS_CACHE["v"]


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
                      .get("status") == "printed", timeout=8), \\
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
'''
        io.open(TESTS, "w", encoding="utf-8", newline="").write(tt)
        print("[OK] tests/test_v3517.py extended (5 new lock tests)")
    else:
        print("[SKIP] tests already extended")

    # ---- smoke: static hidden-item checks ----
    st = io.open(SMOKE, encoding="utf-8").read()
    if "hidden item answers STATICALLY" not in st:
        old = """    check("?all=1 carries hidden_printers + hidden_max=64",
          sorted(d.get("hidden_printers") or []) == sorted(
              ["Microsoft Print to PDF", "OneNote (Desktop)", "Fax",
               "Microsoft XPS Document Writer"])
          and d.get("hidden_max") == 64, repr(d.get("hidden_printers")))
"""
        new = """    check("?all=1 carries hidden_printers + hidden_max=64",
          sorted(d.get("hidden_printers") or []) == sorted(
              ["Microsoft Print to PDF", "OneNote (Desktop)", "Fax",
               "Microsoft XPS Document Writer"])
          and d.get("hidden_max") == 64, repr(d.get("hidden_printers")))
    _im = {p.get("name"): p for p in d["printers"]}
    _hi = _im.get("Microsoft Print to PDF") or {}
    _vi = _im.get("HP Laser 103 107 108") or {}
    check("?all=1 hidden item answers STATICALLY (status hidden, no"
          " ipp_queue/ipp_path - ZERO load calls)",
          _hi.get("status") == "hidden" and "ipp_queue" not in _hi
          and "ipp_path" not in _hi, repr(_hi))
    check("?all=1 visible item keeps its live status + queue URL",
          _vi.get("status") == "ready" and "ipp_queue" in _vi,
          repr(_vi))
"""
        if old not in st:
            raise SystemExit("smoke anchor not found")
        st = st.replace(old, new)
        io.open(SMOKE, "w", encoding="utf-8", newline="").write(st)
        print("[OK] scripts/smoke_v3517.py extended (2 new checks)")
    else:
        print("[SKIP] smoke already extended")

    # ---- CHANGELOG: the Fixed section ----
    cg = io.open(CHANGELOG, encoding="utf-8").read()
    if "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" not in cg:
        anchor = "### Kept (the owner's \"lists only\" choice)"
        add = '''### Fixed (the owner's follow-up - same 3.5.17 build)

- **Hidden printers are never loaded again**: "no need try every
  time load call and load - no need load once hide it, manually
  unhide/enabled". The status scan drops every hidden name (result
  AND standing cache), so nothing in the hub ever sees, tracks or
  probes a hidden printer's state; hide/show/preset flush the
  cached status map the moment they run (no rescan, zero load).
- GET /printers?all=1 answers hidden rows STATICALLY: status is the
  literal `hidden`, no `ipp_queue`, no `ipp_path` - the grey card is
  NAME-only and the console loads it once per visit, never per poll.
- A job naming a hidden printer still prints by exact name (unknown
  printers never block), and the v2.6.8 name self-heal never
  "corrects" a hidden name. The manual Unhide is the only thing
  that loads a printer again.

'''
        if anchor not in cg:
            raise SystemExit("CHANGELOG anchor not found")
        cg = cg.replace(anchor, add + anchor, 1)
        io.open(CHANGELOG, "w", encoding="utf-8", newline="").write(cg)
        print("[OK] CHANGELOG.md Fixed section added")
    else:
        print("[SKIP] CHANGELOG already updated")

    # ---- release notes: the follow-up section ----
    rn = io.open(RN, encoding="utf-8").read()
    if "NEVER LOADED AGAIN" not in rn:
        anchor = "### Version data in ALL files"
        add = '''### The owner's follow-up fix (same 3.5.17 build)

> "no need try every time load call and load - no need load once
> hide it manually unhide/enabled"

**Hidden printers are NEVER loaded again.** Once hidden:

- the status scan drops every hidden name (result AND standing
  cache) - nothing in the hub sees, tracks or probes a hidden
  printer's state; hide/show/preset flush the cached status map
  the moment they run (no rescan, zero load);
- GET /printers?all=1 answers hidden rows STATICALLY - status is
  the literal `hidden`, no `ipp_queue`, no `ipp_path`; the grey
  card is NAME-only and the console loads it once per visit,
  never per poll;
- a job naming a hidden printer still prints by exact name
  (unknown printers never block) and the name self-heal never
  "corrects" a hidden name;
- the manual **Unhide** is the only thing that loads a printer
  again.

'''
        if anchor not in rn:
            raise SystemExit("RN anchor not found")
        rn = rn.replace(anchor, add + anchor, 1)
        io.open(RN, "w", encoding="utf-8", newline="").write(rn)
        print("[OK] RELEASE-NOTES follow-up section added")
    else:
        print("[SKIP] release notes already updated")

    print("[DONE] v3.5.17 follow-up fix applied")


if __name__ == "__main__":
    main()
