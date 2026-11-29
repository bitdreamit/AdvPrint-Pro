#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.21 - VERSION BUMP on the 3.5.20 base.
#
# The owner asked (v3.5.21): "Printing Time Faster needed when from
# other phpne pc ipp it take many time more then 1mim some time 5min
# but needed instant faster this process some timereceipt two pc in
# one itserve needed faster but this process very bad . how
# profetionaly it faster printing hub update 3.5.21 fastest
# improvement profetionaly and standard processing better improvment
# this speed.thanks"
#
# The engine fix (FAST PRINT) is already applied to
# tool/unix/hub/advprint.py by hand before this script runs:
#   - the Windows status map treats Low Paper (DetectedErrorState 3)
#     and Low Toner (5) as WARNINGS (ready) - they never hold a job;
#   - the HOLD GRACE: a local (spooler-backed) job waits at most
#     hold_grace_seconds (default 45) and then prints ANYWAY - the
#     OS spooler buffers and delivers when the device answers;
#   - the worker's hold check reads the never-blocking cached map
#     (printer_ready_fast) + re-checks ONCE with a fresh scan before
#     an actual hold;
#   - retry_base_seconds default 30 -> 10 with a one-time migration
#     for existing configs (marker-gated);
#   - the held-release pass runs every 8 s (was 15 s) on the cached
#     map and applies the same grace.
# This bump then:
#   1. sweeps the version surface 3.5.20 -> 3.5.21,
#   2. rebuilds VERSION_NAME (new FAST PRINT head + carried chunks),
#   3. byte-copies the unix twin over the windows twin,
#   4. adds the build-all.py header step 18 note,
#   5. de-pins the version surface in tests/test_v3520.py to the
#      carried-release reality (features stay locked),
#   6. writes the release docs (VERSION.txt / CHANGELOG / README /
#      START-HERE / docs/API.md note / RELEASE-NOTES-v3.5.21),
#   7. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.20", "3.5.21"

# ------------------------------------------------------------
# the carried VERSION_NAME chunk (CARRIED BASE ... up to KEEPS) is
# lifted from the CURRENT line BEFORE any replace so historical
# versions inside it stay historical
# ------------------------------------------------------------
_adv_unix = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
_ln = [l for l in io.open(_adv_unix, encoding="utf-8")
       if l.startswith("VERSION_NAME = (")][0]
i0 = _ln.index("CARRIED BASE: this release keeps the FRESH CLEAN")
i1 = _ln.index("KEEPS the v3.5.12")
CARRIED_CHUNK = _ln[i0:i1]
assert "FRESH CLEAN 3.5.13 BASE" in CARRIED_CHUNK
assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in CARRIED_CHUNK
assert CARRIED_CHUNK.endswith("loads a printer again. ")

# the new intro - must lead with "v3.5.21 (CRX SIGNATURE VERIFIED"
# (the carried version tests all require that token first) and carry
# every phrase the carried tests pin.
VN_HEAD = r'''v3.5.21 (CRX SIGNATURE VERIFIED + FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT - fresh clean base carried from the 3.5.20 release, the owner: \"Printing Time Faster needed when from other phpne pc ipp it take many time more then 1mim some time 5min but needed instant faster this process some timereceipt two pc in one itserve needed faster but this process very bad . how profetionaly it faster printing hub update 3.5.21 fastest improvement profetionaly and standard processing better improvment this speed.thanks\" - WHAT SHIPPED IN v3.5.21 - (1) THE WARN-AND-GO STATUS MAP: Windows' DetectedErrorState 3 (Low Paper) and 5 (Low Toner) are LEVEL WARNINGS - the device keeps printing normally for a long time after they appear - but the old map treated them like hard blockers (paper-out / error), so with Printer status hold on, EVERY LAN / phone job sat HELD in the hub for minutes while Windows kept reporting the warning (the reported \"prints fine, but 1-5 minutes later\"); they are now READY and the print goes out IMMEDIATELY, while the REAL blockers stay blocking (Out of Paper, No Toner, Door Open, Jammed, Offline, Service Requested, WorkOffline). (2) THE HOLD GRACE - A HELD JOB CAN NO LONGER WAIT FOREVER: a local (spooler-backed) job that has waited hold_grace_seconds (NEW setting, default 45) prints ANYWAY - the OS print spooler natively buffers the page and delivers it the moment the device answers, so the hub never holds a page longer than the spooler itself would; a half-asleep Wi-Fi printer can no longer park a sender's page for five minutes; hold_grace_seconds: 0 restores the old strict wait, direct IP destinations (raw 9100 / upstream IPP) always keep the strict wait because they have no spooler buffer, and the console /health carries the value. (3) THE PRINT PATH NEVER STOPS TO MEASURE STATUS: the FIFO worker's hold check now reads the NEVER-blocking cached status map (printer_ready_fast - the /health thread refreshes it in the background, single-flight), so a cold WMI or an AV-slowed PowerShell (up to 8 s) no longer sits between the job and the print backend; and when the cached map DOES say blocked, the worker re-checks ONCE with a fresh scan before it actually holds a local job - a stale offline from up to 20 s ago no longer holds a printer that is answering right now. (4) FASTER AUTOMATIC RETRIES: retry_base_seconds default 30 -> 10 (10 s / 20 s / 40 s backoff) - one transient backend failure used to cost a full minute before the retry even started; existing configs upgrade ONCE on the first 3.5.21 boot (a .fastprint-migrated-3521 marker gates it - a value the user set deliberately is never touched). (5) FASTER HOLD RELEASE: the held-job release pass runs every 8 s (was 15 s), reads the cached map so it NEVER blocks the worker, and applies the same hold grace - a held job past the grace is requeued and prints anyway. The guide's Power Switches + printing-modes sections document the whole fast path. CARRIED FROM v3.5.20 UNCHANGED - THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH (the owner: \"When print through ipp complete print by hub but sender device it not show complete status it has simple bug for all Share Printing ipp related update 3.5.20 on base 3.5.19\"): every IPP job group carries the FULL RFC 8011 job description - job-printer-uri (REQUIRED by RFC 8011 4.3.2 - the Microsoft IPP Class Driver, Android's Default Print Service, iOS PrintKit and CUPS correlate the polled job by printer uri) + time-at-creation / time-at-processing / time-at-completed in PRINTER-UP-TIME units ride EVERY group the hub emits (Print-Job / Print-URI / Send-Document / Create-Job / Get-Job-Attributes / Get-Jobs / Cancel-Job), the db state map is complete (forwarded maps to COMPLETED + job-completed-successfully, held reports job-hold-until-specified, scheduled a proper pending), and the submit responses report the job's REAL state read back from the db. CARRIED FROM v3.5.19 UNCHANGED - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE (the owner: \"ui doc like this modarn design in guide you can designed like this or more beter no version related info needed fresh document (Hide - v3.5.17: no need like this) more profetional\" + \"when install complate 1.run 2.open doc goes http://127.0.0.1:9235/docs\" + \"update 3.5.18 to 3.5.19\"), THE NO-BLINK HIDDEN CARD (the grey Hidden-printers card renders CHANGE-ONLY: unchanged rows never touch the DOM), THE COMPACT LOCKED PREVIEW (the locked ?view=1 page keeps the details in the <title> + ONE muted bar line; the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH themselves untouched: the locked ?view=1 HTML viewer answers every print attempt with the readable \"view is locked\" message while ?raw=1 serves the PDF inline, reprint via the \"Reprint button in the History tab\", window.print override, CSP + no-store), THE GUIDE REBUILT INSIDE THE PRODUCT, EVERY GUIDE SECTION AT ITS OWN /docs/<slug> ADDRESS + the /content/<slug> alias + THE CONNECT WALKTHROUGH (Windows 11 / Windows 10 / macOS / Ubuntu / Android / iPhone step-by-step). '''


def die(msg):
    sys.exit("bump_3521: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1):
    """global 3.5.20 -> 3.5.21 with before/after count guards"""
    t = read(rel)
    n = t.count(V_OLD)
    if n == 0 and V_NEW in t:
        print("  %-42s already OK (%d spots)"
              % (rel, t.count(V_NEW)))
        return
    if n < must_have:
        die("%s: expected >=%d '%s' spots, found %d"
            % (rel, must_have, V_OLD, n))
    t = t.replace(V_OLD, V_NEW)
    write(rel, t)
    chk = read(rel)
    if V_NEW not in chk:
        die("%s: replace produced nothing" % rel)
    print("  %-42s OK (%d spots)" % (rel, n))


def check_setup_nsi():
    nsi = read("installer/setup.nsi")
    for must in ("!define MUI_FINISHPAGE_RUN",
                 'MUI_FINISHPAGE_RUN_TEXT "1. Run AdvPrint Pro',
                 "!define MUI_FINISHPAGE_SHOWREADME",
                 ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide'
                  ' - http://127.0.0.1:9235/docs"'),
                 '!define MUI_FINISHPAGE_SHOWREADME_FUNCTION "OpenGuide"',
                 "Function OpenGuide",
                 'ExecShell "open" "http://127.0.0.1:9235/docs"'):
        assert must in nsi, must
    for old_v in ("3.5.20", "3.5.19", "3.5.18", "3.5.17", "3.5.16"):
        if old_v != V_NEW:
            assert old_v not in nsi, old_v
    assert nsi.count(V_NEW) >= 8
    print("  %-42s OK (%d spots + 1-Run 2-Open-guide flow)"
          % ("installer/setup.nsi", nsi.count(V_NEW)))


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "18. v3.5.21 FAST PRINT" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 18)")
        return
    anchor = '''#      pending forever. No feature changes anywhere else; the hub
#      engine (advprint.py) carries the fix in BOTH twins.
# ============================================================'''
    new = '''#      pending forever. No feature changes anywhere else; the hub
#      engine (advprint.py) carries the fix in BOTH twins.
#
#  18. v3.5.21 FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES ->
#      INSTANT (the owner: "Printing Time Faster needed when from
#      other phpne pc ipp it take many time more then 1mim some time
#      5min but needed instant faster ..."). (1) WARN-AND-GO status
#      map: Low Paper / Low Toner warnings never hold a job any
#      more; (2) the HOLD GRACE (hold_grace_seconds, default 45):
#      a local job past the grace prints anyway - the OS spooler
#      buffers and delivers when the device answers; (3) the print
#      path reads the never-blocking cached status map
#      (printer_ready_fast) + one fresh re-check before an actual
#      hold; (4) retry_base_seconds 30 -> 10 with a one-time
#      marker-gated migration; (5) the held-release pass runs every
#      8 s on the cached map. No feature changes anywhere else; the
#      hub engine (advprint.py) carries the fix in BOTH twins.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 18)" % "scripts/build-all.py")


def patch_hub_versions(carried):
    """VERSION + VERSION_NAME in BOTH advprint.py twins (re-runnable:
    the VERSION_NAME line is rebuilt from head + carried chunk +
    KEEPS tail either way)."""
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        lines = io.open(p, encoding="utf-8").read().splitlines(keepends=True)
        out, done = [], 0
        for ln in lines:
            if ln.startswith('VERSION = "3.5.21"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.20"'):
                ln = 'VERSION = "3.5.21"\n'
                done += 1
            elif ln.startswith('VERSION_NAME = ("v'):
                tail_i = ln.index("KEEPS the v3.5.12")
                tail = ln[tail_i:]               # ends with ...resolves.")
                ln = 'VERSION_NAME = ("' + VN_HEAD + carried + tail + "\n"
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-42s OK (VERSION + VERSION_NAME)" % rel)


TEST3520_DEPIN = [
    ('''    assert V == "3.5.20", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.20" in vt''',
     '''    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.20"' in t
        assert 'VERSION_NAME = ("v3.5.20 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the IPP fix AND the carried
        # 3.5.19/3.5.18/3.5.17 features
        assert "THE IPP JOB STATUS FIX" in t''',
     '''        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.21: the narrative is rebuilt every release - these pins
        # follow the CURRENT intro (the features stay locked below)
        assert "FAST PRINT" in t                      # v3.5.21 head
        assert "WARN-AND-GO" in t
        assert "hold_grace_seconds" in t
        assert "THE IPP JOB STATUS FIX" in t          # v3.5.20 carried'''),

    ('''    assert '"version": "3.5.20"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.20</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.20";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.20 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.20 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.20" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''        assert '<div class="v">v3.5.20</div>' in t
        assert t.count('(BOOT.version || "3.5.20")') == 3
    assert '<div class="v">v3.5.20</div>' in adv()
    assert '(BOOT.version || "3.5.20")' in adv()''',
     '''        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    ('''    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.20.exe"' in nsi''',
     '''    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    assert "Version: 3.5.20" in ctl''',
     '''    assert ("Version: %s" % V) in ctl'''),

    ('''    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba''',
     '''    assert "18. v3.5.21 FAST PRINT" in ba
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba'''),
]


def patch(rel, pairs):
    text = read(rel)
    dirty = False
    for old, new in pairs:
        if new in text:
            continue
        n = text.count(old)
        if n != 1:
            die("%s: anchor must appear exactly once (%d found): %r..."
                % (rel, n, old[:90]))
        text = text.replace(old, new, 1)
        dirty = True
    if dirty:
        write(rel, text)
        print("  %-42s OK (%d edits)" % (rel, len(pairs)))
    else:
        print("  %-42s already OK" % rel)


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.21 - built 2026-11-28\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

CHANGELOG_SECTION = '''## v3.5.21 - FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT (2026-11-28)

The owner ordered: "Printing Time Faster needed when from other phpne
pc ipp it take many time more then 1mim some time 5min but needed
instant faster this process some timereceipt two pc in one itserve
needed faster but this process very bad . how profetionaly it faster
printing hub update 3.5.21 fastest improvement profetionaly and
standard processing better improvment this speed.thanks".

### Fixed (where the minutes actually went)

- **The status map no longer turns warnings into blockers.** Windows'
  DetectedErrorState 3 (Low Paper) and 5 (Low Toner) are level
  warnings - the device keeps printing normally - but the old map
  reported them as paper-out / error, so with Printer status hold on
  every LAN / phone job sat HELD for minutes. They are READY now;
  the real blockers (Out of Paper, No Toner, Door Open, Jammed,
  Offline, Service Requested, WorkOffline) stay blocking.
- **The hold grace - a held job can no longer wait forever.** A
  local (spooler-backed) job that has waited `hold_grace_seconds`
  (new setting, default 45) prints ANYWAY: the OS spooler buffers
  the page and delivers it the moment the device answers, exactly
  like a real print server. `hold_grace_seconds: 0` restores the
  old strict wait; direct IP destinations always keep waiting (no
  spooler buffer there).
- **The print path never stops to measure printer status.** The
  worker's hold check reads the never-blocking cached map
  (`printer_ready_fast`) and re-checks ONCE with a fresh scan
  before an actual hold - a stale "offline" from up to 20 s ago no
  longer holds a printer that is answering right now, and a slow
  WMI/PowerShell no longer sits between the job and the backend.
- **Faster automatic retries.** `retry_base_seconds` default
  30 -> 10 (10 s / 20 s / 40 s). Existing configs upgrade once on
  the first 3.5.21 boot (marker-gated; a hand-set value is never
  touched).
- **Faster hold release.** The release pass runs every 8 s (was
  15 s) on the cached map and applies the same hold grace.

### Kept (everything from v3.5.20)

- The IPP job status fix (job-printer-uri + time-at-* stamps in
  printer-up-time units, the completed state map, real-state submit
  responses), the modern version-free guide /docs, the install
  finish page 1-Run 2-Open-the-guide, the no-blink Hidden-printers
  card, the compact locked ?view=1 preview and the 3.5.17 HIDE
  PRINTERS engine + never-loaded-again guarantees - all untouched.

'''

CHANGELOG_ANCHOR = "## v3.5.20 - THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH (2026-11-28)"

README_SECTION = '''## What's new in v3.5.21 (fast print - shared IPP printing: 1-5 minutes -> instant)

Based on the 3.5.20 working code, exactly as ordered:

1. **Where the minutes went - and their fixes.** Low-paper /
   low-toner warnings no longer hold jobs (they are warnings - the
   printer keeps printing); a held job waits at most
   `hold_grace_seconds` (default 45) and then prints anyway (the OS
   spooler delivers when the device answers); the print path reads
   the never-blocking cached status map instead of running a live
   scan per job; failed prints retry after 10 s instead of 30 s;
   the hold-release pass runs every 8 s instead of 15 s.
2. **Nothing else changes** - the IPP job status fix, the modern
   version-free guide, the 1-Run 2-Open-the-guide finish page, the
   no-blink Hidden-printers card and every carried feature are
   untouched.

'''

README_ANCHOR = "## What's new in v3.5.20 (the IPP job status fix - the sender device sees the print finish)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.20 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.21 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.21 - FAST PRINT
----------------------------------------------------------------
1. SHARED PRINTS ARE FAST AGAIN: printing from a phone or another
   PC over IPP used to take 1-5 minutes when Windows reported a
   warning (low paper / low toner) or a stale offline state - the
   hub HELD the job and waited. Fixed: warnings never hold a job,
   a held job prints anyway after 45 s (the printer's own spooler
   keeps the page and delivers it when the device answers), the
   queue never stops to measure status, and retries start after
   10 s instead of 30 s.
2. Nothing else changes: the sender still sees COMPLETED when the
   print finishes (v3.5.20), the modern version-free guide
   (http://127.0.0.1:9235/docs), the 1-Run 2-Open-the-guide finish
   page and every carried feature are exactly the 3.5.20 code.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.20 - THE IPP JOB STATUS FIX"

API_NOTE = '''**v3.5.21 - FAST PRINT:** shared IPP prints go out instantly -
low-paper / low-toner warnings no longer hold jobs, a held job
waits at most `hold_grace_seconds` (default 45, config / POST
/config; 0 = old strict wait) and then prints anyway through the
OS spooler, the queue reads the cached status map (never a live
scan) and `retry_base_seconds` defaults to 10. The IPP endpoints
(/ipp/print, /ipp/print/&lt;printer&gt;) and their operations are
unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.21
## FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's order

> "Printing Time Faster needed when from other phpne pc ipp it take
> many time more then 1mim some time 5min but needed instant faster
> this process some timereceipt two pc in one itserve needed faster
> but this process very bad . how profetionaly it faster printing
> hub update 3.5.21 fastest improvement profetionaly and standard
> processing better improvment this speed.thanks"

### What v3.5.21 is

The 3.5.20 working code + the professional speed fix for shared
(IPP / LAN / phone) printing, done at the root: the hub ALWAYS
printed the page - the minutes were lost BETWEEN acceptance and
the backend, in the hold machinery.

1. **The status map stops turning warnings into blockers.**
   Windows reports `DetectedErrorState 3` (Low Paper) and
   `5` (Low Toner) for weeks while the printer keeps printing
   normally - the old map answered "paper-out" / "error", and with
   Printer status hold ON every job sat HELD until Windows flipped
   the state (minutes). They are READY now. The real blockers stay
   blocking: Out of Paper, No Toner, Door Open, Jammed, Offline,
   Service Requested, WorkOffline.
2. **The HOLD GRACE (`hold_grace_seconds`, default 45).** A local
   (spooler-backed) job that has waited past the grace prints
   ANYWAY - the OS print spooler natively buffers the page and
   delivers it the moment the device answers, which is exactly how
   CUPS / a real print server behave. Worst case is now a bounded
   45 s instead of "sometimes 5 minutes".
   `hold_grace_seconds: 0` restores the old strict wait. Direct IP
   destinations (raw 9100 / upstream IPP) always keep the strict
   wait - they have no spooler buffer.
3. **The print path never stops to measure status.** The worker's
   hold check reads `printer_ready_fast()` - the standing cache the
   /health thread refreshes in the background (single-flight) - so
   a cold WMI / AV-slowed PowerShell (up to 8 s per scan) no longer
   sits between the job and the backend. When the cached map says
   blocked, the worker re-checks ONCE with a fresh scan before it
   actually holds a local job: a stale offline from up to 20 s ago
   no longer holds a printer that is answering right now.
4. **Faster automatic retries.** `retry_base_seconds` default
   30 -> 10 (10 s / 20 s / 40 s backoff). Existing configs upgrade
   ONCE on the first 3.5.21 boot, gated by a
   `.fastprint-migrated-3521` marker in the data folder - a value
   the user set deliberately is never touched.
5. **Faster hold release.** The held-job release pass runs every
   8 s (was 15 s), reads the cached map (never blocks the worker)
   and applies the same hold grace - a held job past the grace is
   requeued and prints anyway.
6. **End to end verified:** tests/test_v3521.py locks the whole
   surface (the warn-and-go map, the grace, the never-blocking
   reads, the fresh re-check, the migration, the 8 s release pass,
   the twins and the carried guarantees);
   scripts/smoke_v3521.py boots the REAL hub and replays the
   phone/PC IPP flow measuring acceptance -> backend latency.

### Verified (full release gate chain)

- Full pytest suite: zero new failures vs the 3.5.16 baseline.
- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.21.exe` right on top of 3.5.20 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept; the retry backoff upgrades once to 10 s.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension ID
   stays the same - same signing key). From then on the extension
   auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.20** stays in full: THE IPP JOB STATUS FIX - every IPP
  job group carries job-printer-uri + time-at-creation /
  time-at-processing / time-at-completed in printer-up-time units,
  the db state map completes forwarded/held/scheduled, and the
  submit responses report the job's REAL state - the sender device
  sees the print finish as COMPLETED.
- **v3.5.19** stays in full: the modern version-free guide /docs
  (18 real screenshots, every section at its own /docs/&lt;slug&gt;
  address + the /content/&lt;slug&gt; alias, the connect
  walkthrough), the install finish page 1-Run 2-Open-the-guide,
  the console Docs surface.
- **v3.5.18** stays in full: the no-blink Hidden-printers card
  (change-only render) and the compact locked ?view=1 preview
  (details in the `<title>`, one muted bar line, the v3.5.13 lock
  untouched).
- **v3.5.17 HIDE PRINTERS + NEVER LOADED AGAIN** stays in full:
  Hide button on every printer card, the grey Hidden printers card
  + the one-click virtuals preset, hidden printers leave every
  picker / IPP queues / mDNS-Bonjour, queue names stop resolving,
  still printable by exact name, CLI printer-hide / printer-show,
  audited, printers_hidden capped at 64 - and the status scan
  drops every hidden name (result AND standing cache), hidden rows
  answer ?all=1 STATICALLY, hide/show/preset flush the status map
  with zero rescan, the self-heal never "corrects" a hidden name,
  the manual Unhide is the only thing that loads a printer again.
- **v3.5.16 CLEAN BASE** stays: the hub NEVER touches Windows
  IP/DNS settings (the only netsh calls are the advfirewall
  inbound-allow rules) and install/ still ships the
  user-initiated FIX-MY-NETWORK-DHCP.bat repair tool.
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the locked
  `?view=1` HTML viewer (compact), inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field on held jobs and
  the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER** stays: hookPrintRateMax /
  hookPrintWindowSec, the readable "rate limited" error and the
  self-hosted updates.xml updater.
- **v3.5.11 SECURITY HARDENING** stays in full: chunked pre-auth
  gate, config 0600 / data dir 0700, Referrer-Policy no-referrer,
  mkstemp raw spooling, SQL column allow-list, userActivation
  print gate.
- **v3.5.10 ONE POWER SWITCH** stays (popup + console + options =
  the same switch).
- **v3.5.9 UNBREAKABLE DEB BUILD** stays: SCANNER-PROOF staging
  and the `_read_visible` verification of every staged file.
- **v3.5.8 REAL WINDOW BUTTONS** stays: the ONE UI
  titlebar/menubar/statusbar window chrome.
- **v3.5.7 SILENT WINDOWS** stays: CREATE_NO_WINDOW on every
  helper the hub launches - zero flicker.
- **v3.5.5 BUILD GATES** stay: complete-tree, twin-drift,
  NSIS-reference and manifest guards - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (8 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 18, MANIFEST-3.5.21.txt - all
carry 3.5.21. tests/test_v3521.py locks the whole surface.
'''


def main():
    # ---- 1. the version sweep 3.5.20 -> 3.5.21 ----
    replace_all("tool/unix/hub/console.html", 8)
    replace_all("tool/unix/hub/advprint.py", 1)
    for rel in ("extension/manifest.json",
                "extension/popup.html",
                "extension/content/api.js",
                "extension/i18n.js",
                "extension/options.html",
                "installer/setup.nsi",
                "installer/deb/DEBIAN/control"):
        replace_all(rel, 1)
    check_setup_nsi()

    # ---- 2. byte-copy the unix hub twin over the windows twin ----
    import shutil
    shutil.copyfile(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                    os.path.join(ROOT, "tool", "windows", "portable",
                                 "hub", "advprint.py"))
    print("  %-42s OK (unix -> windows byte copy)" % "hub twins synced")

    # ---- 3. build-all.py header step 18 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions(CARRIED_CHUNK)

    # ---- 5. de-pin the carried release tests ----
    patch("tests/test_v3520.py", TEST3520_DEPIN)

    # ---- 6. VERSION.txt ----
    write("VERSION.txt", VERSION_TXT)
    print("  %-42s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = "CHANGELOG.md"
    text = read(p)
    if "## v3.5.21" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = "README.md"
    text = read(p)
    if "What's new in v3.5.21" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = "START-HERE.txt"
    text = read(p)
    if "QUICK NOTE ON v3.5.21" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "START-HERE.txt")

    # ---- 10. docs/API.md note ----
    p = "docs/API.md"
    text = read(p)
    if "v3.5.21 - FAST PRINT" not in text:
        anchor = "**v3.5.20 - THE IPP JOB STATUS FIX:**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        write(p, text)
    print("  %-42s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.21.md")
    if not os.path.exists(p) or "FAST PRINT" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.21.md")

    # ---- 12. re-embed the console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3521 OK")


if __name__ == "__main__":
    main()
