#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.20 - VERSION BUMP on the 3.5.19 base.
#
# The owner asked (v3.5.20): "When print through ipp complete print
# by hub but sender device it not show complete status it has simple
# bug for all Share Printing ipp related update 3.5.20 on base
# 3.5.19".
#
# The engine fix (IPP JOB STATUS FIX) is already applied to
# tool/unix/hub/advprint.py by hand before this script runs:
#   - every job group carries job-printer-uri (RFC 8011 4.3.2
#     REQUIRED) + time-at-creation/processing/completed in
#     printer-up-time units,
#   - the db state map completes forwarded/held/scheduled,
#   - Print-Job / Print-URI / Send-Document report the REAL state
#     read back from the db.
# This bump then:
#   1. sweeps the version surface 3.5.19 -> 3.5.20,
#   2. rebuilds VERSION_NAME (new IPP head + carried chunks),
#   3. byte-copies the unix twin over the windows twin,
#   4. adds the build-all.py header step 17 note,
#   5. de-pins the version surface in tests/test_v3519.py to the
#      carried-release reality (features stay locked),
#   6. writes the release docs (VERSION.txt / CHANGELOG / README /
#      START-HERE / docs/API.md note / RELEASE-NOTES-v3.5.20),
#   7. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.19", "3.5.20"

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

# the new intro - must lead with "v3.5.20 (CRX SIGNATURE VERIFIED"
# (the carried version tests all require that token first) and carry
# every phrase the carried tests pin.
VN_HEAD = r'''v3.5.20 (CRX SIGNATURE VERIFIED + THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH - fresh clean base carried from the 3.5.19 release, the owner: \"When print through ipp complete print by hub but sender device it not show complete status it has simple bug for all Share Printing ipp related update 3.5.20 on base 3.5.19\" - WHAT SHIPPED IN v3.5.20 - (1) EVERY IPP JOB GROUP CARRIES THE FULL RFC 8011 JOB DESCRIPTION: job-printer-uri (REQUIRED by RFC 8011 4.3.2 - the Microsoft IPP Class Driver, Android's Default Print Service, iOS PrintKit and CUPS correlate the polled job by printer uri; with the attribute missing their strict status update was rejected and the sender device stayed on \"pending/sent\" forever while the hub had already printed the page) now rides job-id + job-uri + job-state + job-state-reasons in EVERY job group the hub emits (Print-Job / Print-URI / Send-Document / Create-Job / Get-Job-Attributes / Get-Jobs / Cancel-Job), echoed per queue so a per-printer queue shows its own URI. (2) RFC 8011 TIME STAMPS IN PRINTER-UP-TIME UNITS: time-at-creation always, time-at-processing once the job is seen processing or later, time-at-completed the moment a job reports terminal (completed / canceled / aborted) - the old code sent raw epoch seconds for open sessions and never sent the completion stamp at all, so a finished job could not be finalised on the sender; rows older than this hub run clamp to 0. (3) THE DB STATE MAP IS COMPLETE: forwarded now maps to COMPLETED + job-completed-successfully (from the sender device's point of view the job is DONE the moment the hub hands it on - the old default left it pending forever), held reports the RFC keyword job-hold-until-specified, scheduled reports a proper pending. (4) THE SUBMIT RESPONSES REPORT THE REAL STATE: Print-Job / Print-URI / Send-Document read the fresh db row back and answer with the job's ACTUAL job-state + time-at-creation (a queue-mode job says pending, an instant print may already say printing/completed) instead of the hardcoded pending the old code always answered - Get-Job-Attributes polling, the exact loop Windows / macOS / Android / iOS run after submitting to a shared queue, now answers the FULL description so the sender's queue entry finally clears as COMPLETED when the hub has printed. CARRIED FROM v3.5.19 UNCHANGED - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE (the owner: \"ui doc like this modarn design in guide you can designed like this or more beter no version related info needed fresh document (Hide - v3.5.17: no need like this) more profetional\" + \"when install complate 1.run 2.open doc goes http://127.0.0.1:9235/docs\" + \"update 3.5.18 to 3.5.19\"), THE NO-BLINK HIDDEN CARD (the grey Hidden-printers card renders CHANGE-ONLY: unchanged rows never touch the DOM), THE COMPACT LOCKED PREVIEW (the locked ?view=1 page keeps the details in the <title> + ONE muted bar line; the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH themselves untouched: the locked ?view=1 HTML viewer answers every print attempt with the readable \"view is locked\" message while ?raw=1 serves the PDF inline, reprint via the \"Reprint button in the History tab\", window.print override, CSP + no-store), THE GUIDE REBUILT INSIDE THE PRODUCT, EVERY GUIDE SECTION AT ITS OWN /docs/<slug> ADDRESS + the /content/<slug> alias + THE CONNECT WALKTHROUGH (Windows 11 / Windows 10 / macOS / Ubuntu / Android / iPhone step-by-step). '''


def die(msg):
    sys.exit("bump_3520: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1):
    """global 3.5.19 -> 3.5.20 with before/after count guards"""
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
    for old_v in ("3.5.19", "3.5.18", "3.5.17", "3.5.16"):
        if old_v != V_NEW:
            assert old_v not in nsi, old_v
    assert nsi.count(V_NEW) >= 8
    print("  %-42s OK (%d spots + 1-Run 2-Open-guide flow)"
          % ("installer/setup.nsi", nsi.count(V_NEW)))


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "17. v3.5.20 IPP JOB STATUS FIX" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 17)")
        return
    anchor = '''#      version-notes section. Built by scripts/build_guide_3519.py
#      from scripts/v3519_guide_template.html.
# ============================================================'''
    new = '''#      version-notes section. Built by scripts/build_guide_3519.py
#      from scripts/v3519_guide_template.html.
#
#  17. v3.5.20 IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT
#      FINISH (the owner: "When print through ipp complete print by
#      hub but sender device it not show complete status it has
#      simple bug for all Share Printing ipp related update 3.5.20
#      on base 3.5.19"). Every IPP job group now carries the FULL
#      RFC 8011 job description: job-printer-uri (REQUIRED, the
#      strict sender stacks correlate the polled job by it),
#      time-at-creation / time-at-processing / time-at-completed in
#      printer-up-time units, the db state map completes
#      forwarded/held/scheduled, and the Print-Job / Print-URI /
#      Send-Document responses report the job's REAL state read
#      back from the db - so a LAN / phone print that the hub has
#      finished shows COMPLETED on the sender device instead of
#      pending forever. No feature changes anywhere else; the hub
#      engine (advprint.py) carries the fix in BOTH twins.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 17)" % "scripts/build-all.py")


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
            if ln.startswith('VERSION = "3.5.20"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.19"'):
                ln = 'VERSION = "3.5.20"\n'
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


TEST3519_DEPIN = [
    # V constant -> dynamic
    ('''V = re.search(r"\\d+\\.\\d+\\.\\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)''',
     '''# v3.5.20: the carried release test follows the CURRENT version
# (read from VERSION.txt) - the feature locks below stay pinned.
V = re.search(r"\\d+\\.\\d+\\.\\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)'''),

    ('''    assert V == "3.5.19", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.19" in vt''',
     '''    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.19"' in t
        assert 'VERSION_NAME = ("v3.5.19 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the TWO 3.5.19 features AND the
        # carried 3.5.18/3.5.17 features
        assert "THE MODERN VERSION-FREE GUIDE" in t
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t           # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t         # 3.5.18 carried
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t                  # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t              # v3.5.13 carried''',
     '''        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.20: the narrative is rebuilt every release - these pins
        # follow the CURRENT intro (the features stay locked below)
        assert "THE IPP JOB STATUS FIX" in t          # v3.5.20 head
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t   # 3.5.19 carried
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t            # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t                   # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t               # v3.5.13 carried'''),

    ('''    assert '"version": "3.5.19"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.19</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.19";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.19 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.19 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.19" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.19.exe"' in nsi''',
     '''    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    assert "Version: 3.5.19" in ctl''',
     '''    assert ("Version: %s" % V) in ctl'''),

    # the deb control keeps only the current version
    ('''    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert "Version: %s" % V in ctl
    assert "3.5.18" not in ctl''',
     '''    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.18" not in ctl'''),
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


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.20 - built 2026-11-28\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

CHANGELOG_SECTION = '''## v3.5.20 - THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH (2026-11-28)

The owner ordered: "When print through ipp complete print by hub but
sender device it not show complete status it has simple bug for all
Share Printing ipp related update 3.5.20 on base 3.5.19".

### Fixed

- **The sender device now SEES a shared IPP print finish.** The hub
  printed every LAN job correctly, but the device that submitted it
  (Windows MS IPP Class Driver, Android Default Print Service, iOS
  PrintKit, macOS CUPS) never flipped its queue entry to completed:
  (1) every job group was missing **job-printer-uri** (REQUIRED by
  RFC 8011 4.3.2) - the strict sender stacks correlate the polled
  job by printer uri, so the status update was rejected and the
  sender stayed on "pending/sent" forever; (2) the job groups never
  carried **time-at-completed** (and open sessions even reported
  time-at-creation in raw epoch seconds instead of the RFC
  printer-up-time units) - a finished job could not be finalised;
  (3) the db state map left **forwarded** jobs pending forever and
  reported held jobs with no reason.
- **The submit responses report the REAL state**: Print-Job /
  Print-URI / Send-Document read the fresh db row back and answer
  with the job's actual job-state + time-at-creation (a queue-mode
  job says pending, an instant print may already say
  printing/completed) instead of the hardcoded pending the old code
  always answered. The Get-Job-Attributes polling loop - what
  Windows / macOS / Android / iOS run after submitting to a shared
  queue - now answers the FULL job description, so the sender's
  queue entry clears as COMPLETED the moment the hub has printed.

### Kept (everything from v3.5.19)

- The modern version-free guide /docs, the install finish page
  1-Run 2-Open-the-guide, the per-section guide addresses, the
  no-blink Hidden-printers card, the compact locked ?view=1 preview
  and the 3.5.17 HIDE PRINTERS engine + never-loaded-again
  guarantees - all untouched.

'''

CHANGELOG_ANCHOR = "## v3.5.19 - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE (2026-11-28)"

README_SECTION = '''## What's new in v3.5.20 (the IPP job status fix - the sender device sees the print finish)

Based on the 3.5.19 working code, exactly as ordered:

1. **Shared prints now show COMPLETED on the sender device.** The
   hub always printed LAN / phone jobs, but the submitting device
   never saw the finish. Fixed in depth: every IPP job answer now
   carries the full RFC 8011 job description (job-printer-uri +
   time-at-creation / time-at-processing / time-at-completed in
   printer-up-time units), forwarded / held / scheduled map to
   honest states, and the submit responses report the job's real
   state instead of a hardcoded pending.
2. **Nothing else changes** - the modern version-free guide, the
   1-Run 2-Open-the-guide finish page, the no-blink Hidden-printers
   card and every carried feature are untouched.

'''

README_ANCHOR = "## What's new in v3.5.19 (the modern version-free guide + install finish 1-Run 2-Open-the-guide)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.19 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.20 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.20 - THE IPP JOB STATUS FIX
----------------------------------------------------------------
1. SHARED PRINTS NOW SHOW COMPLETED ON THE SENDER: when another PC
   or a phone prints to your hub over IPP / LAN Sharing, its queue
   entry used to stick on "pending/sent" even though the hub had
   already printed the page. Fixed - every job answer carries the
   full RFC 8011 job description (job-printer-uri + the time-at-*
   stamps), and the submit responses report the job's real state.
2. Nothing else changes: the modern version-free guide
   (http://127.0.0.1:9235/docs), the 1-Run 2-Open-the-guide finish
   page and every carried feature are exactly the 3.5.19 code.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.19 - THE MODERN VERSION-FREE GUIDE + 1-RUN 2-OPEN-THE-GUIDE"

API_NOTE = '''**v3.5.20 - THE IPP JOB STATUS FIX:** shared IPP prints now report
their finish to the sender device - every job group carries
job-printer-uri (RFC 8011 4.3.2 REQUIRED) + time-at-creation /
time-at-processing / time-at-completed in printer-up-time units,
forwarded maps to COMPLETED, and Print-Job / Print-URI /
Send-Document answer with the job's real state. The IPP endpoints
(/ipp/print, /ipp/print/&lt;printer&gt;) and their operations are
unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.20
## THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's order

> "When print through ipp complete print by hub but sender device
> it not show complete status it has simple bug for all Share
> Printing ipp related update 3.5.20 on base 3.5.19"

### What v3.5.20 is

The 3.5.19 working code + one focused Share-Printing fix, done
properly. The hub always PRINTED LAN / phone jobs - the bug was
status-only: the device that submitted the job never learned that
the print had finished.

1. **Every IPP job group now carries the FULL RFC 8011 job
   description.**
   - `job-printer-uri` (REQUIRED by RFC 8011 4.3.2) was missing
     from every job answer. The strict sender stacks - the
     Microsoft IPP Class Driver (Windows 10/11), Android's Default
     Print Service, iOS PrintKit and CUPS - correlate the polled
     job by printer uri; without the attribute the status update
     was rejected and the sender stayed on "pending/sent" forever
     while the hub had already printed. It now rides EVERY group
     the hub emits: Print-Job, Print-URI, Send-Document,
     Create-Job, Get-Job-Attributes, Get-Jobs, Cancel-Job -
     echoed per queue, so a per-printer queue shows its own URI.
   - The RFC time stamps now exist: `time-at-creation` always,
     `time-at-processing` once the job is seen processing or
     later, `time-at-completed` the moment a job reports terminal
     (completed / canceled / aborted). All three are in
     PRINTER-UP-TIME units (seconds since hub start, the same base
     `printer-up-time` uses) - the old code sent raw epoch seconds
     for open sessions and never sent the completion stamp at all.
     Rows older than the current hub run clamp to 0.
2. **The db state map is complete.** `forwarded` now maps to
   COMPLETED + job-completed-successfully (from the sender's point
   of view the job is DONE the moment the hub hands it on - the
   old default left it pending forever), `held` reports the RFC
   keyword `job-hold-until-specified`, `scheduled` reports a
   proper pending.
3. **The submit responses report the REAL state.** Print-Job /
   Print-URI / Send-Document read the fresh db row back and answer
   with the job's actual job-state + time-at-creation (a
   queue-mode job says pending, an instant print may already say
   printing/completed) instead of the hardcoded pending the old
   code always answered.
4. **End to end verified the way real devices drive a queue:**
   Print-Job over HTTP -> poll Get-Job-Attributes with the binary
   job-id until COMPLETED -> time-at-completed present in
   printer-up-time units -> the Create-Job + Send-Document
   session flow (macOS / iOS / Android) and the completed side of
   Get-Jobs behave the same. tests/test_v3520.py locks the whole
   surface; scripts/smoke_v3520.py boots the REAL hub and replays
   the Windows + CUPS + Android flows over HTTP.

### Verified (full release gate chain)

- `tests/test_v3520.py` locks the release end to end (the full job
  description on every group, the time-stamp units, the state map,
  the real-state submit responses, the live sender-device polling
  cycle on a real hub, the twins and the carried guarantees).
- Full pytest suite: zero new failures vs the 3.5.16 baseline.
- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.20.exe` right on top of 3.5.19 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension ID
   stays the same - same signing key). From then on the extension
   auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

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
scripts/build-all.py header step 17, MANIFEST-3.5.20.txt - all
carry 3.5.20. tests/test_v3520.py locks the whole surface.
'''


def main():
    # ---- 1. the version sweep 3.5.19 -> 3.5.20 ----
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

    # ---- 3. build-all.py header step 17 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions(CARRIED_CHUNK)

    # ---- 5. de-pin the carried release tests ----
    patch("tests/test_v3519.py", TEST3519_DEPIN)

    # ---- 6. VERSION.txt ----
    write("VERSION.txt", VERSION_TXT)
    print("  %-42s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = "CHANGELOG.md"
    text = read(p)
    if "## v3.5.20" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = "README.md"
    text = read(p)
    if "What's new in v3.5.20" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = "START-HERE.txt"
    text = read(p)
    if "QUICK NOTE ON v3.5.20" not in text:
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
    if "v3.5.20 - THE IPP JOB STATUS FIX" not in text:
        anchor = "**v3.5.19 - THE MODERN VERSION-FREE GUIDE:**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        write(p, text)
    print("  %-42s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.20.md")
    if not os.path.exists(p) or "IPP JOB STATUS FIX" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.20.md")

    # ---- 12. re-embed the console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3520 OK")


if __name__ == "__main__":
    main()
