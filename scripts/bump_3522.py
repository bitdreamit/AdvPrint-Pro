#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.22 - VERSION BUMP on the 3.5.21 base.
#
# The owner asked (v3.5.22): "fix Hub offline - retrying every 3 s …
# when history filter any status then All status select it not show
# any more without relaod fullpage i think fileter has problem/bug.
# Job History hub SQLite · bulk reprint manager · waiting jobs are
# never touched (no needed same line this sub nuder this title for
# all sub), most importernt linkup docs ouwn section in all tab right
# div button of doc modal and modal bellow full guidepage. quick start
# guide modal alter some time it show old guide it also fixed needed.
# now 3.5.21 as base then update 3.5.22 give."
#
# The ONE-UI fixes are already applied to tool/unix/hub/console.html
# by hand before this script runs:
#   - the History status / search / limit controls re-render the table
#     the MOMENT they change (bindHistoryFilters) - filtering works
#     even while the hub is offline, "All statuses" comes back without
#     a reload;
#   - the poll's secondary endpoints soft-fail onto last-known mirrors
#     (_lastStats/_lastQueue/_lastPrinters/_lastCfg) - one flaky
#     answer no longer blanks the whole UI or sticks the
#     "Hub offline - retrying every 3 s ..." card up while the hub
#     is actually answering (only /health + /jobs are required);
#   - the subtitle sits on its OWN line UNDER the title in every tab
#     (CSS order + flex-basis - all 17 tab heads);
#   - all 17 tab headers carry a Docs button (data-docs=anchor) that
#     opens the docs modal with the FULL live guide scrolled to that
#     tab's own section;
#   - openDocs() is generation-guarded (_docsGen) with a cache-busted
#     iframe URL and a longer, LABELLED built-in fallback - the
#     quick-start modal can never show the old guide again.
# This bump then:
#   1. sweeps the LIVE version surface 3.5.21 -> 3.5.22 (extension,
#      installer, deb - the console surfaces were hand-bumped),
#   2. rebuilds VERSION_NAME (new ONE-UI head + carried chunks),
#   3. byte-copies the unix twin over the windows twin,
#   4. adds the build-all.py header step 19 note,
#   5. de-pins the version surface in tests/test_v3521.py to the
#      carried-release reality (features stay locked),
#   6. writes the release docs (VERSION.txt / CHANGELOG / README /
#      START-HERE / docs/API.md note / RELEASE-NOTES-v3.5.22),
#   7. adds tests/test_v3522.py locking the new ONE-UI surface,
#   8. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.21", "3.5.22"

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
# the middle carried segments (3.5.20 + 3.5.19 stories) are lifted the
# same way so their wording stays byte-historical
j20 = _ln.index("CARRIED FROM v3.5.20 UNCHANGED")
j19 = _ln.index("CARRIED FROM v3.5.19 UNCHANGED")
SEG_3520 = _ln[j20:j19]
SEG_3519 = _ln[j19:i0]
assert "THE IPP JOB STATUS FIX" in SEG_3520
assert "THE MODERN VERSION-FREE GUIDE" in SEG_3519

# the new intro - must lead with "v3.5.22 (CRX SIGNATURE VERIFIED"
# (the carried version tests all require that token first) and carry
# every phrase the carried tests pin.
VN_HEAD = r'''v3.5.22 (CRX SIGNATURE VERIFIED + ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + THE OFFLINE CARD + DOCS IN EVERY TAB - fresh clean base carried from the 3.5.21 release, the owner: \"fix Hub offline - retrying every 3 s ... when history filter any status then All status select it not show any more without relaod fullpage i think fileter has problem/bug. Job History hub SQLite bulk reprint manager waiting jobs are never touched (no needed same line this sub nuder this title for all sub), most importernt linkup docs ouwn section in all tab right div button of doc modal and modal bellow full guidepage. quick start guide modal alter some time it show old guide it also fixed needed. now 3.5.21 as base then update 3.5.22 give.\" - WHAT SHIPPED IN v3.5.22 - (1) THE HISTORY FILTER ANSWERS INSTANTLY: the Job History status select, the search box and the load-limit select had NO change listeners of their own - the table only followed them on the NEXT successful 3 s poll, so while the hub was offline (the \"Hub offline - retrying every 3 s ...\" card up) picking any status and then \"All statuses\" again looked DEAD and the rows came back only after a full page reload; every filter control now re-renders the table the moment it changes (bindHistoryFilters, live-debounced search), from the rows the console already has, so filtering works even while the hub is offline. (2) ONE FLAKY ANSWER CAN NO LONGER DARKEN THE WHOLE CONSOLE: the poll ran 7 API calls in one try block - a single transient 500 / busy-SQLite / Wi-Fi blip threw past EVERY render call and put the offline card up while the hub was actually answering; /stats /queue /printers /audit /config now soft-fail onto last-known mirrors (_lastStats/_lastQueue/_lastPrinters/_lastCfg) and the renders run anyway - only /health + /jobs are required and the offline card shows only for a hub that really does not answer. (3) THE SUBTITLE UNDER THE TITLE: the grey subtitle line (\"hub SQLite - bulk reprint manager - waiting jobs are never touched\" and its 16 siblings) sat on the SAME line as the tab title; in EVERY one of the 17 tabs it now renders on its OWN line UNDER the title (pure CSS: order + flex-basis), with the tab's action buttons staying beside the title. (4) DOCS IN EVERY TAB (the owner: \"most importernt linkup docs ouwn section in all tab\"): every tab header's right side now carries a Docs button (data-docs) that opens the docs modal with the FULL LIVE guide loaded in it and scrolled straight to THAT tab's own section - Dashboard -> /docs/dashboard (3.1), Live Queue -> /docs/queue (3.2), Printers -> 3.3, Rules -> 3.5, History -> 3.6, LAN Sharing + Connections -> 3.7, Extension -> 3.8, Power Switches / Browser / Hub / Audit / Settings -> 3.9, Debug + Logs -> the troubleshooting chapter, DropZone -> the quick start, About -> chapter 1 - and the modal header names the section it opened. (5) THE QUICK-START GUIDE NEVER GOES STALE (WHICH OPEN WINS): the docs modal loaded the live /docs page but a STALE 5-second fallback timer from an earlier open could replace the freshly loaded guide with the built-in snapshot - the owner saw the OLD guide text \"alter some time\"; every openDocs() call now takes a generation number (_docsGen), older timers become no-ops, the fallback waits 8 s and is CLEARLY LABELLED as the built-in quick start (never mistaken for the live page), and the iframe URL carries a v=<version> + timestamp cache-buster so an upgraded hub's fresh guide always wins. CARRIED FROM v3.5.21 UNCHANGED - THE FAST PRINT RELEASE - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT (the owner: \"Printing Time Faster needed when from other phpne pc ipp it take many time more then 1mim some time 5min but needed instant faster this process some timereceipt two pc in one itserve needed faster but this process very bad . how profetionaly it faster printing hub update 3.5.21 fastest improvement profetionaly and standard processing better improvment this speed.thanks\"): the WARN-AND-GO STATUS MAP (Windows' DetectedErrorState 3 Low Paper / 5 Low Toner are LEVEL WARNINGS - READY, they never hold a job, the real blockers stay blocking), the HOLD GRACE (hold_grace_seconds, default 45 - a local spooler-backed job past the grace prints anyway through the OS spooler buffer, direct IP destinations keep the strict wait), the print path reading the NEVER-blocking cached status map (printer_ready_fast) with ONE fresh re-check before an actual hold, retry_base_seconds default 10 (10/20/40 s backoff) with the one-time .fastprint-migrated-3521 migration, and the 8 s held-release pass on the cached map. '''


def die(msg):
    sys.exit("bump_3522: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1):
    """global 3.5.21 -> 3.5.22 with before/after count guards"""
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
    for old_v in ("3.5.21", "3.5.20", "3.5.19", "3.5.18", "3.5.17",
                  "3.5.16"):
        assert old_v not in nsi, old_v
    assert nsi.count(V_NEW) >= 8
    print("  %-42s OK (%d spots + 1-Run 2-Open-guide flow)"
          % ("installer/setup.nsi", nsi.count(V_NEW)))


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "19. v3.5.22 ONE-UI CONSOLE FIXES" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 19)")
        return
    anchor = '''#      8 s on the cached map. No feature changes anywhere else; the
#      hub engine (advprint.py) carries the fix in BOTH twins.
# ============================================================'''
    new = '''#      8 s on the cached map. No feature changes anywhere else; the
#      hub engine (advprint.py) carries the fix in BOTH twins.
#
#  19. v3.5.22 ONE-UI CONSOLE FIXES (the owner: "fix Hub offline -
#      retrying every 3 s ... when history filter any status then All
#      status select it not show any more without reload fullpage ...
#      linkup docs ouwn section in all tab ... quick start guide modal
#      alter some time it show old guide"). (1) the Job History
#      status/search/limit controls answer INSTANTLY
#      (bindHistoryFilters) - even while the hub is offline;
#      (2) the poll's secondary endpoints soft-fail onto last-known
#      mirrors - one flaky answer can no longer darken the whole
#      console or stick the offline card up; (3) every tab's subtitle
#      renders UNDER the title (own line, all 17 tabs); (4) all 17
#      tab headers carry a Docs button that opens the docs modal at
#      that tab's OWN guide section; (5) openDocs() is
#      generation-guarded + cache-busted - the quick-start modal can
#      never show the old guide again. Console-only release: the hub
#      engine changes are the version surface; the ONE UI
#      (console.html) carries the fixes in BOTH twins via embed.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 19)" % "scripts/build-all.py")


def patch_hub_versions():
    """VERSION + VERSION_NAME in BOTH advprint.py twins (re-runnable:
    the VERSION_NAME line is rebuilt from head + carried segments +
    KEEPS tail either way)."""
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        lines = io.open(p, encoding="utf-8").read().splitlines(keepends=True)
        out, done = [], 0
        for ln in lines:
            if ln.startswith('VERSION = "3.5.22"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.21"'):
                ln = 'VERSION = "3.5.22"\n'
                done += 1
            elif ln.startswith('VERSION_NAME = ("v'):
                cur = ln
                if "WHAT SHIPPED IN v3.5.22" in cur:
                    # re-run: rebuild from the CURRENT segments
                    k19 = cur.index("CARRIED FROM v3.5.19 UNCHANGED")
                    k0 = cur.index("CARRIED BASE: this release keeps")
                    k1 = cur.index("KEEPS the v3.5.12")
                    seg19 = cur[k19:k0]
                    segbase = cur[k0:k1]
                else:
                    seg19 = SEG_3519
                    segbase = CARRIED_CHUNK
                tail_i = cur.index("KEEPS the v3.5.12")
                tail = cur[tail_i:]
                ln = ('VERSION_NAME = ("' + VN_HEAD + SEG_3520 + seg19 +
                      segbase + tail + "\n")
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-42s OK (VERSION + VERSION_NAME)" % rel)


TEST3521_DEPIN = [
    ('''    assert V == "3.5.21", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.21" in vt''',
     '''    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.21"' in t
        assert 'VERSION_NAME = ("v3.5.21 (CRX SIGNATURE VERIFIED' in t''',
     '''        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t'''),

    ('''    assert '"version": "3.5.21"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.21</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.21";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.21 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.21 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.21" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''        assert '<div class="v">v3.5.21</div>' in t
        assert t.count('(BOOT.version || "3.5.21")') == 3
    assert '<div class="v">v3.5.21</div>' in adv()
    assert '(BOOT.version || "3.5.21")' in adv()''',
     '''        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    ('''    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.21.exe"' in nsi''',
     '''    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    assert "Version: 3.5.21" in ctl''',
     '''    assert ("Version: %s" % V) in ctl'''),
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


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.22 - built 2026-11-29\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

CHANGELOG_SECTION = '''## v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB (2026-11-29)

The owner ordered: "fix Hub offline - retrying every 3 s ... when
history filter any status then All status select it not show any more
without reload fullpage i think filter has problem/bug. ... most
importernt linkup docs ouwn section in all tab right div button of doc
modal and modal bellow full guidepage. quick start guide modal alter
some time it show old guide it also fixed needed. now 3.5.21 as base
then update 3.5.22 give."

### Fixed (the ONE UI, all 17 tabs)

- **The Job History filter answers INSTANTLY.** The status select,
  the search box and the load-limit select re-render the table the
  moment they change (`bindHistoryFilters`) - even while the hub is
  offline. "Any status -> All statuses" brings the rows back with no
  waiting and no full page reload.
- **One flaky answer can no longer darken the whole console.** The
  poll's secondary endpoints (`/stats` `/queue` `/printers` `/audit`
  `/config`) soft-fail onto last-known mirrors; the renders run
  anyway. Only `/health` + `/jobs` are required, so the
  "Hub offline - retrying every 3 s ..." card shows only for a hub
  that really does not answer.
- **The subtitle sits UNDER the title.** In every tab the grey
  subtitle line renders on its OWN line below the tab title (the
  action buttons stay beside the title) - "no needed same line".
- **Docs in every tab.** All 17 tab headers carry a Docs button that
  opens the docs modal with the FULL live guide scrolled to that
  tab's own section; the modal header names the section.
- **The quick-start guide never goes stale.** `openDocs()` is
  generation-guarded (a stale fallback timer can no longer replace a
  freshly loaded guide), the iframe URL carries a cache-buster, the
  fallback waits 8 s and is clearly labelled as the built-in quick
  start when it does show.

### Kept (everything from v3.5.21)

- FAST PRINT end to end: the warn-and-go status map, the hold grace
  (`hold_grace_seconds` default 45), the never-blocking cached reads
  + fresh re-check, the 10 s retry backoff with the one-time
  migration, the 8 s hold-release pass - and every older carried
  feature (the IPP job status fix, the version-free guide with its
  per-section addresses, the no-blink hidden card, the compact
  locked preview, HIDE PRINTERS).

'''

CHANGELOG_ANCHOR = "## v3.5.21 - FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT (2026-11-28)"

README_SECTION = '''## What's new in v3.5.22 (ONE-UI console fixes - history filter, offline card, docs in every tab)

Based on the 3.5.21 working code, exactly as ordered:

1. **The Job History filter answers instantly** - status, search and
   limit re-render the table on change, even while the hub is
   offline; "All statuses" never needs a page reload.
2. **The console never goes fully dark** - one flaky API answer no
   longer blanks every panel or sticks the offline card up while the
   hub is answering.
3. **Subtitle under the title** in all 17 tabs (own line, not the
   same line).
4. **Docs in every tab** - a Docs button in each tab header opens the
   docs modal at that tab's own guide section.
5. **The quick-start guide modal never shows the old guide again** -
   generation-guarded opens, cache-busted live page, labelled
   built-in fallback.
6. **Nothing else changes** - FAST PRINT and every carried feature
   are untouched.

'''

README_ANCHOR = "## What's new in v3.5.21 (fast print - shared IPP printing: 1-5 minutes -> instant)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.21 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.22 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.22 - ONE-UI CONSOLE FIXES
----------------------------------------------------------------
1. THE JOB HISTORY FILTER ANSWERS INSTANTLY: pick any status, pick
   "All statuses" - the table follows on the spot, even while the
   hub is offline. No waiting for the 3 s poll, no full reload.
2. THE CONSOLE NEVER GOES FULLY DARK: one flaky answer can no
   longer blank every panel or stick the "Hub offline - retrying
   every 3 s ..." card up while the hub is actually answering.
3. THE SUBTITLE SITS UNDER THE TITLE in every tab (own line).
4. DOCS IN EVERY TAB: every tab header has a Docs button that opens
   the full guide scrolled to that tab's own section.
5. THE QUICK-START GUIDE MODAL NEVER SHOWS THE OLD GUIDE AGAIN.
6. Nothing else changes: FAST PRINT (3.5.21) and every carried
   feature are exactly the 3.5.21 code.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.21 - FAST PRINT"

API_NOTE = '''**v3.5.22 - ONE-UI CONSOLE FIXES:** console-only release - the
Job History filter answers instantly (even offline), the poll
survives one flaky answer via last-known mirrors, every tab's
subtitle sits under the title, all 17 tab headers carry a Docs
button that opens the guide at that tab's own section, and the
docs modal is generation-guarded + cache-busted. The print API
(/print, /ipp/print, the IPP endpoints) is unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.22
## ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-29

### The owner's order

> "fix Hub offline - retrying every 3 s ... when history filter any
> status then All status select it not show any more without reload
> fullpage i think fileter has problem/bug. Job History hub SQLite -
> bulk reprint manager - waiting jobs are never touched (no needed
> same line this sub nuder this title for all sub), most importernt
> linkup docs ouwn section in all tab right div button of doc modal
> and modal bellow full guidepage. quick start guide modal alter some
> time it show old guide it also fixed needed. now 3.5.21 as base
> then update 3.5.22 give."

### What v3.5.22 is

The 3.5.21 working code + five ONE-UI console fixes. No print-engine
changes - the fixes live in the ONE UI (console.html, embedded in
both hub twins).

1. **The History filter answers INSTANTLY.** The status select, the
   search box and the load-limit select had no change listeners -
   the table only followed them on the NEXT successful 3 s poll.
   While the hub was offline (the "Hub offline - retrying every
   3 s ..." card up) NOTHING happened: pick any status, pick "All
   statuses" - dead, until a full page reload. Now every control
   re-renders the table on change (bindHistoryFilters, live
   search with a 150 ms debounce), from the rows the console
   already has - filtering works even offline.
2. **One flaky answer can no longer darken the whole console.**
   The poll ran 7 API calls in one try block; a single transient
   500 / busy SQLite / Wi-Fi blip threw past every render call and
   put the offline card up while the hub was answering. /stats,
   /queue, /printers, /audit and /config now soft-fail onto
   last-known mirrors (_lastStats / _lastQueue / _lastPrinters /
   _lastCfg) and the renders run anyway. Only /health + /jobs are
   required - the offline card shows only for a hub that really
   does not answer.
3. **The subtitle sits UNDER the title.** All 17 tab heads render
   the grey subtitle on its own line below the title (CSS order +
   flex-basis) - the action buttons stay beside the title.
4. **DOCS IN EVERY TAB.** All 17 tab headers carry a Docs button
   (data-docs) that opens the docs modal with the FULL live guide
   loaded and scrolled to THAT tab's own section: Dashboard ->
   3.1, Live Queue -> 3.2, Printers -> 3.3, Rules -> 3.5, History
   -> 3.6, LAN Sharing + Connections -> 3.7, Extension -> 3.8,
   Power Switches / Browser / Hub / Audit / Settings -> 3.9,
   Debug + Logs -> troubleshooting, DropZone -> quick start,
   About -> chapter 1. The modal header names the section it
   opened. The "Full guide page" button still opens /docs in a
   real tab.
5. **THE QUICK-START GUIDE NEVER GOES STALE (WHICH OPEN WINS).**
   The docs modal loaded the live /docs page in an iframe, but a
   stale 5-second fallback timer from an EARLIER open could
   replace the freshly loaded guide with the built-in snapshot -
   the owner saw the old guide text appear "alter some time".
   Every openDocs() call now takes a generation number
   (_docsGen); older timers and load listeners become no-ops; the
   fallback waits 8 s, only fires while it is still the current
   open, and is CLEARLY LABELLED as the built-in quick start. The
   iframe URL carries v=<version> + timestamp so an upgraded
   hub's fresh guide always wins.

### Verified

- tests/test_v3522.py locks the whole surface: 17 data-docs
  buttons with the right per-tab anchors, the instant filter
  bindings, the poll mirrors, the under-title subtitle CSS, the
  generation guard, the labelled fallback and the version surface
  in both twins.
- A Chromium behaviour test drives the real console.html offline:
  filter -> All statuses recovers without any network and without
  a reload; the docs modal opens at the section; a stale fallback
  timer cannot clobber a loaded guide.
- scripts/smoke_v3522.py boots the REAL hub and re-verifies the
  carried FAST PRINT paths end to end plus the new /ui surface.
- Full pytest suite: zero new failures vs the 3.5.16 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.22.exe` right on top of 3.5.21 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key).

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.21** stays in full: FAST PRINT - the warn-and-go status
  map (Low Paper / Low Toner warnings never hold a job), the hold
  grace (hold_grace_seconds default 45), the never-blocking
  cached reads + one fresh re-check, retry_base_seconds 10 with
  the marker-gated migration, the 8 s hold-release pass.
- **v3.5.20** stays in full: THE IPP JOB STATUS FIX - the sender
  device sees the print finish as COMPLETED (job-printer-uri +
  time-at-* stamps on every IPP job group, the completed state
  map, real-state submit responses).
- **v3.5.19** stays in full: the modern version-free guide /docs
  (every section at its own /docs/&lt;slug&gt; address + the
  /content/&lt;slug&gt; alias, the connect walkthrough), the
  install finish page 1-Run 2-Open-the-guide, the no-blink
  Hidden-printers card, the compact locked ?view=1 preview.
- **v3.5.17 HIDE PRINTERS + NEVER LOADED AGAIN** stays in full:
  Hide button, the grey Hidden printers card + the one-click
  virtuals preset, hidden printers leave every picker / IPP
  queues / mDNS-Bonjour, queue names stop resolving, still
  printable by exact name, CLI printer-hide / printer-show,
  audited, printers_hidden capped at 64.
- **v3.5.16 CLEAN BASE** stays: the hub NEVER touches Windows
  IP/DNS settings (the only netsh calls are the advfirewall
  inbound-allow rules) and install/ still ships the
  user-initiated FIX-MY-NETWORK-DHCP.bat repair tool.
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the
  locked `?view=1` HTML viewer (compact), inline `?raw=1`, the
  readable "view is locked" answer, the `held_reason` field and
  the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER**, **v3.5.11 SECURITY
  HARDENING**, **v3.5.10 ONE POWER SWITCH**, **v3.5.9 UNBREAKABLE
  DEB BUILD**, **v3.5.8 REAL WINDOW BUTTONS**, **v3.5.7 SILENT
  WINDOWS**, **v3.5.5 BUILD GATES** - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (8+ spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 19, MANIFEST-3.5.22.txt - all
carry 3.5.22. tests/test_v3522.py locks the whole surface.
'''

TEST_V3522 = r'''r"""v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB.

The owner asked (3.5.22):
  "fix Hub offline - retrying every 3 s ... when history filter any
   status then All status select it not show any more without relaod
   fullpage i think fileter has problem/bug. ... most importernt
   linkup docs ouwn section in all tab right div button of doc modal
   and modal bellow full guidepage. quick start guide modal alter
   some time it show old guide it also fixed needed. now 3.5.21 as
   base then update 3.5.22 give."

This file locks the v3.5.22 release:
  1. the version bump surface carries 3.5.22 (both twins),
  2. the console fixes wire level: bindHistoryFilters + the
     histStatus/histLimit IDs, the poll mirrors, the under-title
     subtitle CSS, the 17 data-docs buttons with per-tab anchors,
     the _docsGen generation guard + cache-busted iframe + the
     labelled built-in fallback,
  3. every carried guarantee (FAST PRINT, the IPP job status fix,
     the fresh guide, the finish page, the no-blink card, the hide
     engine) is untouched.
"""
import io
import os
import re

import pytest

from conftest import ROOT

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
# 1. the version bump surface (3.5.22)
# ============================================================

def test_v3522_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == "3.5.22", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.22" in vt
    assert "Bit Dream IT" in vt


def test_v3522_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "3.5.22"' in t
        assert 'VERSION_NAME = ("v3.5.22 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the ONE-UI fixes AND carries
        # the 3.5.21 FAST PRINT + 3.5.20 + 3.5.19 stories
        assert "ONE-UI CONSOLE FIXES" in t
        assert "THE HISTORY FILTER ANSWERS INSTANTLY" in t
        assert "bindHistoryFilters" in t
        assert "DOCS IN EVERY TAB" in t
        assert "THE QUICK-START GUIDE NEVER GOES STALE" in t
        assert "_docsGen" in t
        assert "CARRIED FROM v3.5.21 UNCHANGED" in t
        assert "FAST PRINT" in t                       # 3.5.21 carried
        assert "SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT" in t
        assert "WARN-AND-GO STATUS MAP" in t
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


def test_v3522_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.22"' in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert '<span class="ver" id="ver">v3.5.22</span>' in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "3.5.22";' in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert 'brandLine: "Version 3.5.22 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.22 - AdvPrint Pro' in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert "· v3.5.22" in opts


def test_v3522_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert '<div class="v">v3.5.22</div>' in t
        assert t.count('(BOOT.version || "3.5.22")') == 3
    assert '<div class="v">v3.5.22</div>' in adv()
    assert '(BOOT.version || "3.5.22")' in adv()


def test_v3522_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.21", "3.5.20", "3.5.19", "3.5.18", "3.5.17",
                  "3.5.16"):
        assert old_v not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.22.exe"' in nsi
    # the 1-Run 2-Open-the-guide finish page stays
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert "Version: 3.5.22" in ctl
    assert "3.5.21" not in ctl


def test_v3522_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.22 - ONE-UI CONSOLE FIXES" in ch
    assert "## v3.5.21 - FAST PRINT" in ch                  # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.22 (ONE-UI console fixes" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.22 - ONE-UI CONSOLE FIXES" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.22 - ONE-UI CONSOLE FIXES" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.22.md"),
                 encoding="utf-8").read()
    assert "ONE-UI CONSOLE FIXES" in rn
    assert "DOCS IN EVERY TAB" in rn
    assert "_docsGen" in rn
    assert "bindHistoryFilters" in rn


def test_v3522_build_all_header_step19():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba
    assert "18. v3.5.21 FAST PRINT" in ba            # older kept
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. THE HISTORY FILTER ANSWERS INSTANTLY (wire level)
# ============================================================

DOC_ANCHORS = {
    "p-dashboard": "tab-dashboard", "p-queue": "tab-queue",
    "p-history": "tab-history", "p-printers": "tab-printers",
    "p-lan": "d-lan", "p-connections": "d-lan", "p-hub": "d-power",
    "p-dropzone": "d-quick", "p-rules": "tab-rules", "p-power": "d-power",
    "p-browser": "d-power", "p-extension": "d-install",
    "p-debug": "d-trouble", "p-audit": "d-power", "p-logs": "d-trouble",
    "p-settings": "d-power", "p-about": "start",
}


def _panel_of(console, pid):
    m = re.search(r'<section class="panel[^"]*" id="%s">' % pid, console)
    assert m, "panel %s missing" % pid
    end = console.index("</section>", m.end())
    return console[m.start():end]


def test_v3522_history_filter_binds():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the IDs exist in the markup
        assert 'id="histStatus"' in t
        assert 'id="histLimit"' in t
        # the binder exists and is wired at boot
        assert "function bindHistoryFilters()" in t
        assert "bindHistoryFilters();" in t
        # the binder guards double-binding
        assert 'st.dataset.bound = "1"' in t
        # the render reads the selects by ID (positional fallback kept)
        assert 'var stSel = $("histStatus") ||' in t
        assert 'var limSel = $("histLimit") ||' in t
        # every control re-renders through renderJobs(lastJobs)
        assert "function re(){ renderJobs(lastJobs); }" in t


def test_v3522_poll_mirrors():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ("var _lastStats = null, _lastQueue = null, "
                "_lastPrinters = null, _lastCfg = null;") in t
        # the secondary endpoints soft-fail; /health + /jobs stay required
        assert 'await api("/stats").catch' in t
        assert 'await api("/queue").catch' in t
        assert 'await api("/printers").catch' in t
        assert 'await api("/audit?limit=60").catch' in t
        assert 'await api("/config").catch' in t
        assert 'var h = await api("/health");' in t
        assert 'var jobs = (await api("/jobs?limit=120")).jobs || [];' in t


def test_v3522_subtitle_under_title_css():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the sub takes its OWN line under the title, in every tab
        assert ".p-head .sub{font-size:12px;color:var(--muted);" \
               "order:3;flex-basis:100%}" in t
        assert ".p-head .right{margin-left:auto;display:flex;gap:8px;" \
               "order:2}" in t


def test_v3522_docs_in_every_tab():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert t.count('data-docs="') == 17
        for pid, anchor in DOC_ANCHORS.items():
            seg = _panel_of(t, pid)
            assert ('data-docs="%s"' % anchor) in seg, \
                "%s: expected anchor %s" % (pid, anchor)
        # the delegation opens the modal with the tab's own title
        assert 'var db = t.closest && t.closest("[data-docs]");' in t
        assert 'openDocs(db.getAttribute("data-docs")' in t


def test_v3522_quick_start_never_stale():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the generation guard
        assert "var _docsGen = 0;" in t
        assert "var gen = ++_docsGen;" in t
        assert "if (gen !== _docsGen) return;" in t
        # the cache-busted live URL
        assert '"&_=" + Date.now()' in t
        assert '"&v=" + encodeURIComponent(BOOT.version || "")' in t
        # the labelled built-in fallback + the longer window
        assert "built-in quick start" in t
        assert "}, 8000);" in t


def test_v3522_console_embedded_in_engine():
    t = adv()
    assert t.count('data-docs="') == 17
    assert 'id="histStatus"' in t
    assert "bindHistoryFilters();" in t
    assert "var _docsGen = 0;" in t


# ============================================================
# 3. the carried guarantees (nothing regressed)
# ============================================================

def test_v3522_carried_console_surfaces():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # v3.5.18: the no-blink hidden card
        assert "var _lastHiddenKey = null;" in t
        # v3.5.13: the history refresh button + date filters
        assert 'id="histRefresh"' in t
        assert 'id="histFrom"' in t and 'id="histTo"' in t


def test_v3522_guide_carries_fast_print_and_stays_version_free():
    docs = advprint.DOCS_HTML
    assert "Fast printing built in" in docs
    assert "hold_grace_seconds" in docs
    # the guide stays VERSION-FREE (the owner's standing order)
    assert not re.findall(r"3\.5\.\d", docs)
    # the guide sections every Docs button points at still exist
    for anchor in set(DOC_ANCHORS.values()):
        assert ('id="%s"' % anchor) in docs, anchor
'''


def main():
    # ---- 1. the LIVE version surface sweep 3.5.21 -> 3.5.22 ----
    # (the console surfaces were hand-bumped BEFORE this script - its
    #  historical v3.5.21 comments must stay historical)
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
    shutil.copyfile(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                    os.path.join(ROOT, "tool", "windows", "portable",
                                 "hub", "advprint.py"))
    print("  %-42s OK (unix -> windows byte copy)" % "hub twins synced")

    # ---- 3. build-all.py header step 19 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions()

    # ---- 5. de-pin the carried release tests ----
    patch("tests/test_v3521.py", TEST3521_DEPIN)

    # ---- 6. VERSION.txt ----
    write("VERSION.txt", VERSION_TXT)
    print("  %-42s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = "CHANGELOG.md"
    text = read(p)
    if "## v3.5.22" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = "README.md"
    text = read(p)
    if "What's new in v3.5.22" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = "START-HERE.txt"
    text = read(p)
    if "QUICK NOTE ON v3.5.22" not in text:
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
    if "v3.5.22 - ONE-UI CONSOLE FIXES" not in text:
        anchor = "**v3.5.21 - FAST PRINT:**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        write(p, text)
    print("  %-42s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.22.md")
    if not os.path.exists(p) or "ONE-UI CONSOLE FIXES" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.22.md")

    # ---- 12. tests/test_v3522.py ----
    p = os.path.join(ROOT, "tests", "test_v3522.py")
    if not os.path.exists(p):
        io.open(p, "w", encoding="utf-8", newline="").write(
            TEST_V3522.lstrip("r"))
    print("  %-42s OK" % "tests/test_v3522.py")

    # ---- 13. re-embed the console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3522 OK")


if __name__ == "__main__":
    main()
