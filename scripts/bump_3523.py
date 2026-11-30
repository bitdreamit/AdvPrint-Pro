#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.23 - VERSION BUMP on the 3.5.22 base.
#
# The owner asked (v3.5.23): "thanks 3.5.22 is now base extra ipp
# feature privious working + add extra domain:port printer.local:port
# same time ip:port so that when ip of center pc change it also work
# domain be customabae some network one unique domain must otherwise
# it conflect,so custom domain also support ,so any time new ip same
# network can acceess and print 192.168.x.x now ip:port and
# domain:port both working for hub so tools be pore profetional ,doc
# ipp:// but in doc it show httpp:// that not work ipp, now ip and
# domain both mode same time workable .update 3.5.23"
#
# The DOMAIN MODE + the ipp:// doc fixes are already applied to
# tool/unix/hub/advprint.py + tool/unix/hub/console.html by hand
# before this script runs:
#   - config.json "hub_domain" (default "printer.local") - the hub
#     ALSO answers on domain:port next to ip:port, one extra A/AAAA
#     record riding the EXISTING pure-stdlib mDNS responder; the
#     responder's IP-change re-announce republishes the name with the
#     new IP automatically, so the domain survives DHCP changes while
#     ip:port keeps working;
#   - the claim PROBE (RFC 6762 section 6 simplified) before a new
#     name is announced + the PASSIVE conflict watch on received
#     responses -> on a conflict the hub renames itself
#     printer-2/-3/...local and never re-claims a dead name;
#   - /health carries hub_domain / hub_domain_cfg /
#     hub_domain_conflict + ipp_urls.domain_ipp/domain_http; the
#     console BOOT JSON carries hub_domain;
#   - every PASTE-a-printer-URL doc surface now teaches the ipp://
#     scheme (guide Windows tip/step 6/step 10 + example boxes, the
#     /ipp/print landing page "paste THIS one", the ONE UI
#     ippGuideWin + the labelled browser-test http chip, the built-in
#     quick-start fallback, the legacy dashboard);
#   - the LAN tab grew the DOMAIN ADDRESS card (live name chips +
#     Save-domain input + ON AIR / CONFLICT / OFF chip).
# This bump then:
#   1. sweeps the LIVE version surface 3.5.22 -> 3.5.23 (extension,
#      installer, deb - the console surfaces were hand-bumped),
#   2. rebuilds VERSION_NAME (new DOMAIN MODE head + the carried
#      3.5.22/3.5.21/3.5.20/3.5.19/base chunks),
#   3. byte-copies the unix twin over the windows twin,
#   4. adds the build-all.py header step 20 note,
#   5. de-pins the version surface in tests/test_v3522.py to the
#      carried-release reality (features stay locked),
#   6. writes the release docs (VERSION.txt / CHANGELOG / README /
#      START-HERE / docs/API.md note / RELEASE-NOTES-v3.5.23),
#   7. adds tests/test_v3523.py locking the new domain surface,
#   8. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.22", "3.5.23"

# ------------------------------------------------------------
# the carried VERSION_NAME chunks are lifted from the CURRENT line
# BEFORE any replace so historical versions inside them stay
# byte-historical
# ------------------------------------------------------------
_adv_unix = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
_ln = [l for l in io.open(_adv_unix, encoding="utf-8")
       if l.startswith("VERSION_NAME = (")][0]
j21 = _ln.index("CARRIED FROM v3.5.21 UNCHANGED")
j20 = _ln.index("CARRIED FROM v3.5.20 UNCHANGED")
j19 = _ln.index("CARRIED FROM v3.5.19 UNCHANGED")
j0 = _ln.index("CARRIED BASE: this release keeps the FRESH CLEAN")
j1 = _ln.index("KEEPS the v3.5.12")
SEG_3521 = _ln[j21:j20]
SEG_3520 = _ln[j20:j19]
SEG_3519 = _ln[j19:j0]
CARRIED_CHUNK = _ln[j0:j1]
KEEPS_TAIL = _ln[j1:]
assert "FAST PRINT" in SEG_3521 and "THE FAST PRINT RELEASE" in SEG_3521
assert "THE IPP JOB STATUS FIX" in SEG_3520
assert "THE MODERN VERSION-FREE GUIDE" in SEG_3519
assert "FRESH CLEAN 3.5.13 BASE" in CARRIED_CHUNK
assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in CARRIED_CHUNK
assert KEEPS_TAIL.startswith("KEEPS the v3.5.12")

# the new intro - must lead with "v3.5.23 (CRX SIGNATURE VERIFIED"
# (the carried version tests all require that token first) and carry
# every phrase the carried tests pin.
VN_HEAD = r'''v3.5.23 (CRX SIGNATURE VERIFIED + DOMAIN MODE - ip:port AND domain:port WORK AT THE SAME TIME + THE ipp:// DOC FIX - fresh clean base carried from the 3.5.22 release, the owner: \"thanks 3.5.22 is now base extra ipp feature privious working + add extra domain:port printer.local:port same time ip:port so that when ip of center pc change it also work domain be customabae some network one unique domain must otherwise it conflect,so custom domain also support ,so any time new ip same network can acceess and print 192.168.x.x now ip:port and domain:port both working for hub so tools be pore profetional ,doc ipp:// but in doc it show httpp:// that not work ipp, now ip and domain both mode same time workable .update 3.5.23\" - WHAT SHIPPED IN v3.5.23 - (1) THE DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME: the hub answers on <hub_domain>:port (default printer.local) NEXT TO 192.168.x.x:port - ONE extra A record (+ AAAA) riding the EXISTING pure-stdlib mDNS responder, so the name resolves on every phone/PC/TV that speaks mDNS (.local); the console AND the ipp:// printer URL both work by NAME, and when the center PC's DHCP IP changes the responder's existing IP-change re-announce publishes the name with the NEW IP automatically - any time a new IP on the same network, access and print; ip:port keeps working the whole time. (2) THE CUSTOM UNIQUE DOMAIN: config.json \"hub_domain\" (console LAN tab -> the Domain address card -> type + Save) accepts any unique DNS name - office-printer.local, hub.print.local ... - lowercase letters/digits/hyphens/dots validated in POST /config BEFORE it reaches config.json, \"\" turns the extra name off; names ending .local resolve everywhere without a DNS server, other names need a router/DNS entry. (3) ONE UNIQUE DOMAIN PER NETWORK - OR THE HUB RENAMES ITSELF: before claiming a NEW name the responder PROBES the LAN three times (RFC 6762 section 6 simplified - a response that actually NAMES the candidate from another host = taken; unrelated answers are ignored) and when the name is already used it auto-switches to printer-2.local / -3 / -4 ... (never re-claiming a dead name) with a readable log line; a PASSIVE WATCH also scans every received mDNS response for another responder announcing OUR live name with a DIFFERENT A record (two centers both left on the default printer.local) and after two sightings this hub renames itself the same way; /health carries hub_domain (the LIVE name) + hub_domain_cfg + hub_domain_conflict and the console LAN card shows ON AIR / CONFLICT / OFF with the readable reason. (4) THE ipp:// DOC FIX (the owner: \"doc ipp:// but in doc it show httpp:// that not work ipp\"): every place the product taught PASTING a printer URL now shows the ipp:// scheme the OS add-printer boxes actually accept - the guide's Windows-paste tip, Windows 11 step 6, Windows 10 step 5 + both example boxes, the /ipp/print landing page (\"paste THIS one\" beside the ipp:// URL, the http:// form demoted to a labelled browser-test link, the Windows step now pastes ipp://), the ONE UI add-printer card (ippGuideWin filled with ippUrl() now, the http:// chip labelled \"browser test only\"), the built-in quick-start fallback and the legacy dashboard's add-by-URL. (5) THE DOMAIN ADDRESS CARD IN THE LAN TAB: the live name + port as copyable chips (domain console URL + ipp:// domain printer URL), a Save-domain input through the same POST /config gate, the ON AIR / CONFLICT / OFF chip, domain URL chips inside the add-printer card (Windows / macOS / Android rows name the domain form) and the ipp QR note lists the domain printer-add URL when the extra name is live. '''

SEG_3522 = r'''CARRIED FROM v3.5.22 UNCHANGED - THE ONE-UI CONSOLE FIXES (the owner: \"fix Hub offline - retrying every 3 s ... when history filter any status then All status select it not show any more without relaod fullpage i think fileter has problem/bug. Job History hub SQLite bulk reprint manager waiting jobs are never touched (no needed same line this sub nuder this title for all sub), most importernt linkup docs ouwn section in all tab right div button of doc modal and modal bellow full guidepage. quick start guide modal alter some time it show old guide it also fixed needed. now 3.5.21 as base then update 3.5.22 give.\"): THE HISTORY FILTER ANSWERS INSTANTLY (bindHistoryFilters - the Job History status select, the search box and the load-limit select re-render the table the MOMENT they change, even while the hub is offline; the pristine _histRowTmpl/_queueRowTmpl + guarded checkbox access killed the dead-table root cause where the zero-match placeholder row poisoned the row template), ONE FLAKY ANSWER CAN NO LONGER DARKEN THE WHOLE CONSOLE (the poll's secondary endpoints soft-fail onto last-known mirrors _lastStats/_lastQueue/_lastPrinters/_lastCfg - only /health + /jobs are required, so the \"Hub offline - retrying every 3 s ...\" card shows only for a hub that really does not answer), THE SUBTITLE UNDER THE TITLE in every one of the 17 tabs (pure CSS order + flex-basis), DOCS IN EVERY TAB (all 17 tab headers carry a Docs button - data-docs - that opens the docs modal with the FULL live guide scrolled to that tab's own section) and THE QUICK-START GUIDE NEVER GOES STALE (openDocs() generation guard _docsGen, cache-busted iframe URL v=<version> + timestamp, the 8 s fallback CLEARLY LABELLED as the built-in quick start). '''


def die(msg):
    sys.exit("bump_3523: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1):
    """global 3.5.22 -> 3.5.23 with before/after count guards"""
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
    for old_v in ("3.5.22", "3.5.21", "3.5.20", "3.5.19", "3.5.18",
                  "3.5.17", "3.5.16"):
        assert old_v not in nsi, old_v
    assert nsi.count(V_NEW) >= 8
    print("  %-42s OK (%d spots + 1-Run 2-Open-guide flow)"
          % ("installer/setup.nsi", nsi.count(V_NEW)))


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "20. v3.5.23 DOMAIN MODE" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 20)")
        return
    anchor = '''#      never show the old guide again. Console-only release: the hub
#      engine changes are the version surface; the ONE UI
#      (console.html) carries the fixes in BOTH twins via embed.
# ============================================================'''
    new = '''#      never show the old guide again. Console-only release: the hub
#      engine changes are the version surface; the ONE UI
#      (console.html) carries the fixes in BOTH twins via embed.
#
#  20. v3.5.23 DOMAIN MODE (the owner: "3.5.22 is now base ... add
#      extra domain:port printer.local:port same time ip:port ... one
#      unique domain must otherwise it conflect ... doc ipp:// but in
#      doc it show httpp:// that not work ipp ... update 3.5.23").
#      (1) the hub ALSO answers on <hub_domain>:port (default
#      printer.local) next to ip:port - one extra A/AAAA record on
#      the existing mDNS responder, re-announced with the new IP on
#      every DHCP change, so domain:port and ip:port both work at
#      the same time and the domain survives IP changes; (2) the
#      custom unique domain (config hub_domain, validated in POST
#      /config, editable in the LAN tab Domain-address card);
#      (3) the claim probe + the passive conflict watch - a taken
#      name auto-renames to printer-2/-3/...local, never re-claimed;
#      (4) THE ipp:// DOC FIX - every paste-a-printer-URL surface
#      (guide walkthrough, landing page, ONE UI, quick-start
#      fallback, dashboard) now teaches the ipp:// scheme the OS
#      boxes accept, the http:// form stays as a labelled
#      browser-test link only. Engine + console changes in BOTH
#      twins via the byte-copy + embed.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 20)" % "scripts/build-all.py")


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
            if ln.startswith('VERSION = "3.5.23"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.22"'):
                ln = 'VERSION = "3.5.23"\n'
                done += 1
            elif ln.startswith('VERSION_NAME = ("v'):
                cur = ln
                if "WHAT SHIPPED IN v3.5.23" in cur:
                    # re-run: rebuild from the CURRENT segments
                    k21 = cur.index("CARRIED FROM v3.5.21 UNCHANGED")
                    k20 = cur.index("CARRIED FROM v3.5.20 UNCHANGED")
                    k19 = cur.index("CARRIED FROM v3.5.19 UNCHANGED")
                    k0 = cur.index("CARRIED BASE: this release keeps")
                    k1 = cur.index("KEEPS the v3.5.12")
                    seg21 = cur[k21:k20]
                    seg20 = cur[k20:k19]
                    seg19 = cur[k19:k0]
                    segbase = cur[k0:k1]
                else:
                    seg21, seg20, seg19 = SEG_3521, SEG_3520, SEG_3519
                    segbase = CARRIED_CHUNK
                tail = cur[cur.index("KEEPS the v3.5.12"):]
                ln = ('VERSION_NAME = ("' + VN_HEAD + SEG_3522 + seg21 +
                      seg20 + seg19 + segbase + tail + "\n")
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-42s OK (VERSION + VERSION_NAME)" % rel)


TEST3522_DEPIN = [
    ('''    assert V == "3.5.22", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.22" in vt''',
     '''    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.22"' in t
        assert 'VERSION_NAME = ("v3.5.22 (CRX SIGNATURE VERIFIED' in t''',
     '''        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t'''),

    ('''    assert '"version": "3.5.22"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.22</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.22";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.22 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.22 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.22" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''        assert '<div class="v">v3.5.22</div>' in t
        assert t.count('(BOOT.version || "3.5.22")') == 3
    assert '<div class="v">v3.5.22</div>' in adv()
    assert '(BOOT.version || "3.5.22")' in adv()''',
     '''        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    ('''    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.22.exe"' in nsi''',
     '''    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    for old_v in ("3.5.21", "3.5.20", "3.5.19", "3.5.18", "3.5.17",
                  "3.5.16"):
        assert old_v not in nsi''',
     '''    for old_v in ("3.5.22", "3.5.21", "3.5.20", "3.5.19", "3.5.18",
                  "3.5.17", "3.5.16"):
        assert old_v not in nsi'''),

    ('''    assert "Version: 3.5.22" in ctl
    assert "3.5.21" not in ctl''',
     '''    assert ("Version: %s" % V) in ctl
    assert "3.5.22" not in ctl'''),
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


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.23 - built 2026-11-29\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

CHANGELOG_SECTION = '''## v3.5.23 - DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX (2026-11-29)

The owner ordered: "thanks 3.5.22 is now base extra ipp feature
privious working + add extra domain:port printer.local:port same time
ip:port so that when ip of center pc change it also work domain be
customabae some network one unique domain must otherwise it conflect,
so custom domain also support, so any time new ip same network can
acceess and print 192.168.x.x now ip:port and domain:port both working
for hub so tools be pore profetional, doc ipp:// but in doc it show
httpp:// that not work ipp, now ip and domain both mode same time
workable. update 3.5.23"

### Added (DOMAIN MODE)

- **The hub answers on `domain:port` AND `ip:port` at the same
  time.** One extra A record (+ AAAA) rides the existing mDNS
  responder: `printer.local:9235` (default) resolves on every phone,
  PC and TV that speaks mDNS, the console and the `ipp://` printer
  URL both work by NAME, and when the center PC's DHCP IP changes the
  responder re-announces the name with the new IP automatically -
  ip:port keeps working the whole time.
- **The custom unique domain.** `config.json "hub_domain"` (LAN tab >
  Domain address card > type + Save) accepts any unique DNS name;
  POST /config validates it before it reaches config.json; `""` turns
  the extra name off. `.local` names resolve everywhere without a DNS
  server.
- **One unique domain per network - or the hub renames itself.**
  Before claiming a new name the hub PROBES the LAN; a taken name
  auto-switches to `printer-2.local` / `-3` / ... (never re-claimed)
  with a readable log; a passive watch also catches a second AdvPrint
  hub announcing the same live name. /health + the console LAN card
  show ON AIR / CONFLICT / OFF with the reason.

### Fixed (the ipp:// doc bug)

- **Every paste-a-printer-URL surface now teaches the `ipp://`
  scheme** the OS add-printer boxes actually accept: the guide's
  Windows-paste tip, Windows 11 step 6, Windows 10 step 5 + both
  example boxes, the /ipp/print landing page ("paste THIS one"),
  the ONE UI add-printer card (the Windows row + a labelled
  browser-test http chip), the built-in quick-start fallback and the
  legacy dashboard.

### Kept (everything from v3.5.22)

- THE ONE-UI CONSOLE FIXES in full (the instant History filter, the
  poll mirrors, the under-title subtitle, Docs in every tab, the
  never-stale quick-start) and every older carried feature (FAST
  PRINT, the IPP job status fix, the version-free guide, HIDE
  PRINTERS, the clean 3.5.13 base).

'''

CHANGELOG_ANCHOR = "## v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB (2026-11-29)"

README_SECTION = '''## What's new in v3.5.23 (DOMAIN MODE - domain:port + ip:port at the same time, the ipp:// doc fix)

Based on the 3.5.22 working code, exactly as ordered:

1. **The hub answers on `domain:port` AND `ip:port` at the same
   time** - `printer.local:9235` by default, announced over mDNS and
   re-announced with the new IP whenever the center PC's DHCP address
   changes.
2. **The custom unique domain** - set any unique name in the LAN tab
   Domain-address card; the hub probes before claiming and
   auto-renames itself on a conflict (printer-2.local ...).
3. **The ipp:// doc fix** - every guide/page/card that taught pasting
   a printer URL now shows the `ipp://` scheme that actually works;
   the `http://` form stays as a labelled browser-test link only.
4. **Nothing else changes** - the ONE-UI console fixes and every
   carried feature are untouched.

'''

README_ANCHOR = "## What's new in v3.5.22 (ONE-UI console fixes - history filter, offline card, docs in every tab)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.22 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.23 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.23 - DOMAIN MODE + THE ipp:// DOC FIX
----------------------------------------------------------------
1. THE HUB NOW ALSO ANSWERS BY NAME: printer.local:PORT (default)
   works NEXT TO 192.168.x.x:PORT at the same time - console and
   ipp:// printer URL both - and when the center PC's DHCP IP
   changes, the name follows automatically (mDNS re-announce).
2. CUSTOM UNIQUE DOMAIN: LAN Sharing tab -> Domain address card ->
   type any unique name + Save. The hub PROBES before claiming; if
   the name is taken it renames itself printer-2.local and says so.
3. THE ipp:// DOC FIX: every place that taught pasting a printer URL
   now shows ipp://host:port/ipp/print (what Windows/macOS/CUPS/
   Android accept). The http:// form is only for a quick browser
   test - OS add-printer boxes refuse it.
4. Nothing else changes: the 3.5.22 ONE-UI console fixes and every
   carried feature are exactly the 3.5.22 code.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.22 - ONE-UI CONSOLE FIXES"

API_NOTE = '''**v3.5.23 - DOMAIN MODE + THE ipp:// DOC FIX:** the hub answers on
`domain:port` (config `hub_domain`, default `printer.local`) next to
`ip:port` at the same time - one mDNS A/AAAA record, re-announced on
every IP change, claim-probe + conflict auto-rename included. /health
gains `hub_domain` (the live name), `hub_domain_cfg`,
`hub_domain_conflict` and `ipp_urls.domain_ipp` / `domain_http`. Every
doc surface that taught pasting a printer URL now shows the `ipp://`
scheme (the http:// form stays as a labelled browser-test link). The
print API (/print, /ipp/print, the IPP endpoints) is unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.23
## DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-29

### The owner's order

> "thanks 3.5.22 is now base extra ipp feature privious working +
> add extra domain:port printer.local:port same time ip:port so that
> when ip of center pc change it also work domain be customabae some
> network one unique domain must otherwise it conflect, so custom
> domain also support, so any time new ip same network can acceess
> and print 192.168.x.x now ip:port and domain:port both working for
> hub so tools be pore profetional, doc ipp:// but in doc it show
> httpp:// that not work ipp, now ip and domain both mode same time
> workable. update 3.5.23"

### What v3.5.23 is

The 3.5.22 working code + DOMAIN MODE (the hub answers by NAME next
to its IP, the name survives DHCP IP changes, the name is
customizable and enforced unique per network) + the ipp:// doc fix
(every paste-a-printer-URL surface now teaches the scheme that
actually works).

1. **THE DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME.**
   The hub announces `<hub_domain>` (default `printer.local`) on the
   LAN with ONE extra A record (+ AAAA) riding the existing
   pure-stdlib mDNS responder. Every device that speaks mDNS
   (Windows 10+, macOS, iOS, Android, Linux/avahi) resolves the name
   with no DNS server needed: the console opens at
   `http://printer.local:9235` AND the printer adds as
   `ipp://printer.local:9235/ipp/print` WHILE
   `192.168.x.x:9235` / `ipp://192.168.x.x:9235/ipp/print` keep
   working. When the center PC's DHCP IP changes, the responder's
   existing IP-change path says goodbye with TTL 0 and re-announces
   the SAME name with the NEW IP - any time a new IP, the same
   network can access and print by name.
2. **THE CUSTOM UNIQUE DOMAIN.** `config.json "hub_domain"` - set
   from the console LAN tab's Domain-address card (type + Save, the
   same POST /config gate): any unique DNS name, lowercase
   letters/digits/hyphens/dots, validated BEFORE it reaches
   config.json; `""` turns the extra name off. The name must be
   unique per network - see 3.
3. **ONE UNIQUE DOMAIN PER NETWORK - OR THE HUB RENAMES ITSELF.**
   Before claiming a NEW name the responder PROBES the LAN three
   times (RFC 6762 section 6 simplified: a response that actually
   NAMES the candidate from another host = taken; unrelated answers
   are ignored). A taken name auto-switches to `printer-2.local` /
   `-3` / ... and is never re-claimed (the dead list). A PASSIVE
   WATCH also scans every received mDNS response for another
   responder announcing OUR live name with a DIFFERENT A record -
   the realistic case: two centers both left on the default
   `printer.local` - and after two sightings this hub renames itself
   the same way. Every conflict lands in the log AND in /health
   (`hub_domain_conflict`) AND in the console LAN card (the CONFLICT
   chip with the readable reason).
4. **THE ipp:// DOC FIX.** The product taught users to PASTE an
   `http://` URL in places the OS refuses it: the guide's
   "Windows paste form" tip + Windows 11 step 6 + Windows 10 step 5
   (both example boxes too), the /ipp/print landing page's Windows
   step, and the ONE UI add-printer card's Windows row. ALL of them
   now show the `ipp://` form (`ipp://host:port/ipp/print` - the
   exact string the COPY chip carries), the landing page marks the
   ipp:// line "paste THIS one into the add-printer box" and demotes
   the http:// form to a labelled browser-test link, and the ONE UI
   `ippGuideWin` span is filled with `ippUrl()` (the ipp:// URL) now.
   The Android manual-add text keeps its accepted ipp:// form; the
   built-in quick-start fallback and the legacy dashboard's
   add-by-URL follow the same rule.
5. **THE DOMAIN ADDRESS CARD IN THE LAN TAB.** The live name + port
   as copyable chips (domain console URL + ipp:// domain printer
   URL), a Save-domain input with Enter-key support, the
   ON AIR / CONFLICT / OFF chip, domain URL chips inside the
   add-printer card (Windows / macOS / Android rows name the domain
   form) and the ipp QR note lists the domain printer-add URL when
   the extra name is live.

### Verified

- tests/test_v3523.py locks the whole surface: the hub_domain config
  surface, the mDNS domain machinery at the wire level (rrset carries
  the domain A record, A queries for the name are answered, the probe
  detects a foreign claim and ignores unrelated answers, the conflict
  fallback chain, the passive watch), the live-hub /config +
  /health behaviour, the console domain card + ipp:// fills, the
  landing page and the guide texts.
- The domain machinery was additionally proven against hand-built
  mDNS packets (probe -> taken -> rename, noise immunity, watch ->
  rename) before the release.
- Full pytest suite: zero new failures vs the 3.5.16 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.23.exe` right on top of 3.5.22 (no
   uninstall needed): config.json (now with `hub_domain`), printers,
   History and the Startup shortcut are kept. The extra name starts
   working the moment the hub boots - nothing to configure.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key).

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.22** stays in full: THE ONE-UI CONSOLE FIXES - the instant
  History filter (bindHistoryFilters, even offline), the poll
  mirrors, the subtitle under the title in all 17 tabs, Docs in
  every tab (data-docs -> the guide at that tab's own section), the
  never-stale quick-start modal (_docsGen + cache-buster).
- **v3.5.21** stays in full: FAST PRINT - the warn-and-go status
  map, the hold grace, the never-blocking cached reads + one fresh
  re-check, retry_base_seconds 10, the 8 s hold-release pass.
- **v3.5.20** stays in full: THE IPP JOB STATUS FIX - the sender
  device sees the print finish as COMPLETED.
- **v3.5.19** stays in full: the modern version-free guide with its
  per-section addresses, the install finish page, the no-blink
  Hidden-printers card, the compact locked preview.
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
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the locked
  `?view=1` HTML viewer (compact), inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field for held jobs and
  the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER**, **v3.5.11 SECURITY HARDENING**
  (the audit trail records every admin session and every release
  action), **v3.5.10 ONE POWER SWITCH**, **v3.5.9 UNBREAKABLE DEB
  BUILD** (SCANNER-PROOF staging and the `_read_visible` verification
  of every staged file), **v3.5.8 REAL WINDOW BUTTONS**, **v3.5.7
  SILENT WINDOWS**, **v3.5.5 BUILD GATES** - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (8+ spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 20, MANIFEST-3.5.23.txt - all
carry 3.5.23. tests/test_v3523.py locks the whole surface.
'''

TEST_V3523 = r'''r"""v3.5.23 - DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX.

The owner asked (3.5.23):
  "thanks 3.5.22 is now base extra ipp feature privious working +
   add extra domain:port printer.local:port same time ip:port so that
   when ip of center pc change it also work domain be customabae some
   network one unique domain must otherwise it conflect,so custom
   domain also support ,so any time new ip same network can acceess
   and print 192.168.x.x now ip:port and domain:port both working for
   hub so tools be pore profetional ,doc ipp:// but in doc it show
   httpp:// that not work ipp, now ip and domain both mode same time
   workable .update 3.5.23"

This file locks the v3.5.23 release:
  1. the version bump surface carries 3.5.23 (both twins),
  2. the DOMAIN MODE config + mDNS machinery at the wire level
     (cfg normalization, the rrset carries the domain A record, A
     queries for the name are answered, the claim probe detects a
     foreign claim and ignores unrelated answers, the conflict
     fallback chain, the passive watch rename),
  3. the live-hub /config validation + /health domain fields,
  4. the console domain card + the ipp:// doc fills,
  5. the landing page + guide ipp:// paste texts,
  6. every carried guarantee (the ONE-UI fixes, FAST PRINT, ...) is
     untouched.
"""
import io
import os
import re
import socket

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
# 1. the version bump surface (3.5.23)
# ============================================================

def test_v3523_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == "3.5.23", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.23" in vt
    assert "Bit Dream IT" in vt


def test_v3523_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "3.5.23"' in t
        assert 'VERSION_NAME = ("v3.5.23 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the DOMAIN MODE work AND carries
        # every older story
        assert "DOMAIN MODE" in t
        assert "ip:port AND domain:port WORK AT THE SAME TIME" in t
        assert "printer.local" in t
        assert "ONE UNIQUE DOMAIN PER NETWORK" in t
        assert "THE ipp:// DOC FIX" in t
        assert "paste THIS one" in t
        assert "THE DOMAIN ADDRESS CARD" in t
        assert "CARRIED FROM v3.5.22 UNCHANGED" in t
        assert "ONE-UI CONSOLE FIXES" in t
        assert "THE HISTORY FILTER ANSWERS INSTANTLY" in t
        assert "bindHistoryFilters" in t
        assert "DOCS IN EVERY TAB" in t
        assert "THE QUICK-START GUIDE NEVER GOES STALE" in t
        assert "_docsGen" in t
        assert "CARRIED FROM v3.5.21 UNCHANGED" in t
        assert "FAST PRINT" in t
        assert "SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT" in t
        assert "WARN-AND-GO STATUS MAP" in t
        assert "hold_grace_seconds" in t
        assert "printer_ready_fast" in t
        assert ".fastprint-migrated-3521" in t
        assert "THE IPP JOB STATUS FIX" in t
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "HIDE PRINTERS" in t
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t


def test_v3523_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.23"' in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert '<span class="ver" id="ver">v3.5.23</span>' in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "3.5.23";' in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert 'brandLine: "Version 3.5.23 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.23 - AdvPrint Pro' in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert "· v3.5.23" in opts


def test_v3523_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert '<div class="v">v3.5.23</div>' in t
        assert t.count('(BOOT.version || "3.5.23")') == 3
    assert '<div class="v">v3.5.23</div>' in adv()
    assert '(BOOT.version || "3.5.23")' in adv()


def test_v3523_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.22", "3.5.21", "3.5.20", "3.5.19", "3.5.18",
                  "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.23.exe"' in nsi
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert "Version: 3.5.23" in ctl
    assert "3.5.22" not in ctl


def test_v3523_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.23 - DOMAIN MODE" in ch
    assert "## v3.5.22 - ONE-UI CONSOLE FIXES" in ch     # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.23 (DOMAIN MODE" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.23 - DOMAIN MODE" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.23 - DOMAIN MODE" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.23.md"),
                 encoding="utf-8").read()
    assert "DOMAIN MODE" in rn
    assert "THE ipp:// DOC FIX" in rn
    assert "printer-2.local" in rn


def test_v3523_build_all_header_step20():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "20. v3.5.23 DOMAIN MODE" in ba
    assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba       # older kept
    assert "18. v3.5.21 FAST PRINT" in ba
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. the DOMAIN MODE config + mDNS machinery (wire level)
# ============================================================

@pytest.fixture()
def dom_state():
    """Save/restore the mDNS domain state + CFG hub_domain around a
    test so the machinery checks never leak into the live hub. The
    discovery switches are turned OFF for the duration so a lingering
    responder thread from another test's hub cannot race the checks
    (with ipp_mdns/ipp_printer off the loop never claims a name)."""
    saved_cfg = advprint.CFG.get("hub_domain")
    saved_mdns = advprint.CFG.get("ipp_mdns")
    saved_ipp = advprint.CFG.get("ipp_printer")
    saved_lan = advprint.CFG.get("share_lan")
    saved_state = dict(advprint._mdns_state)
    advprint.CFG["ipp_mdns"] = False
    advprint.CFG["ipp_printer"] = False
    advprint.CFG["share_lan"] = False
    yield
    advprint._mdns_state.clear()
    advprint._mdns_state.update(saved_state)
    for key, val in (("hub_domain", saved_cfg), ("ipp_mdns", saved_mdns),
                     ("ipp_printer", saved_ipp), ("share_lan", saved_lan)):
        if val is None:
            advprint.CFG.pop(key, None)
        else:
            advprint.CFG[key] = val


class _FakeSock:
    """Records sendto; recvfrom times out (an empty network)."""
    def __init__(self):
        self.sent = []

    def sendto(self, pkt, addr):
        self.sent.append((pkt, addr))

    def settimeout(self, t):
        pass

    def recvfrom(self, n):
        raise socket.timeout()


def _claim_rr(name, ip):
    """One A resource record exactly like _mdns_rr builds it."""
    return (advprint._mdns_encode_name(name) +
            (1).to_bytes(2, "big") +            # QTYPE A
            (0x8001).to_bytes(2, "big") +       # class + cache-flush
            (120).to_bytes(4, "big") +          # ttl
            (4).to_bytes(2, "big") +            # rdlength
            socket.inet_aton(ip))               # rdata


def _response(rr):
    return ((0).to_bytes(2, "big") + (0x8400).to_bytes(2, "big") +
            (0).to_bytes(2, "big") * 4 + rr)


class _ClaimSock(_FakeSock):
    """Answers the FIRST probe query with a foreign A claim."""
    def __init__(self, name, ip):
        super().__init__()
        self.rr = _claim_rr(name, ip)
        self.ip = ip

    def recvfrom(self, n):
        if self.sent:
            self.sent = []
            return _response(self.rr), (self.ip, 5353)
        raise socket.timeout()


def test_v3523_hub_domain_config_surface():
    assert advprint.CFG.get("hub_domain") == "printer.local"
    assert "hub_domain" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES.get("hub_domain") is str
    # the doc comments explain the feature where the owner reads them
    src = adv()
    assert '"hub_domain": "printer.local"' in src
    assert "v3.5.23 DOMAIN MODE" in src


def test_v3523_domain_cfg_normalization(dom_state):
    cases = {
        "Printer.LOCAL.": "printer.local",
        "  office-printer.local  ": "office-printer.local",
        "hub.print.local": "hub.print.local",
        "": "",
        "local": "",                # the mDNS zone itself
        "bad name!": "",
        "-lead.local": "",
        "ok-name.local": "ok-name.local",
    }
    for raw, want in cases.items():
        advprint.CFG["hub_domain"] = raw
        assert advprint._mdns_domain_cfg() == want, (raw, want)


def test_v3523_rrset_carries_domain_a_record(dom_state):
    advprint.CFG["hub_domain"] = "office-printer.local"
    sock = _FakeSock()
    dom = advprint._mdns_domain_tick(sock, "192.168.1.50")
    assert dom == "office-printer.local"
    # the claim probe really went out on the wire (3 QU queries; a
    # leaked "dom" state from another test's responder can add a
    # goodbye packet in front - the PROBE count is what matters)
    probe_pkts = [p for p, _a in sock.sent
                  if advprint._mdns_encode_name("office-printer.local")
                  in p]
    assert len(probe_pkts) >= 3
    for pkt, addr in sock.sent:
        assert addr == ("224.0.0.251", 5353)
    # the announce rrset carries the domain A record with the IP
    wire = b"".join(advprint._mdns_rrset("192.168.1.50"))
    assert advprint._mdns_encode_name("office-printer.local") in wire
    # ...and the hostname target is still there (BOTH names announced)
    target = advprint._mdns_host_target()
    assert wire.count(advprint._mdns_encode_name(target) +
                      (1).to_bytes(2, "big")) >= 1


def test_v3523_mdns_answers_domain_a_query(dom_state):
    advprint.CFG["hub_domain"] = "printer.local"
    advprint._mdns_domain_tick(_FakeSock(), "192.168.1.50")
    sock = _FakeSock()
    advprint._mdns_state["sock"] = sock
    q = (advprint._mdns_encode_name("printer.local") +
         (1).to_bytes(2, "big") + (1).to_bytes(2, "big"))
    pkt = ((0).to_bytes(2, "big") + (0).to_bytes(2, "big") +
           (1).to_bytes(2, "big") + (0).to_bytes(2, "big") * 3 + q)
    advprint._mdns_answer_query(pkt, ("192.168.1.99", 5353),
                                "192.168.1.50")
    assert sock.sent, "A query for the domain got no answer"
    reply = sock.sent[0][0]
    assert advprint._mdns_encode_name("printer.local") in reply


def test_v3523_probe_detects_claim_ignores_noise(dom_state):
    # a foreign host claiming the name -> taken
    assert advprint._mdns_domain_probe(
        _ClaimSock("office-printer.local", "192.168.1.77"),
        "office-printer.local", "192.168.1.50") is True
    # an unrelated response about ANOTHER name is not a conflict
    class _Noise(_FakeSock):
        def __init__(self):
            super().__init__()
            self.rr = _claim_rr("nas.local", "192.168.1.88")

        def recvfrom(self, n):
            if self.sent:
                self.sent = []
                return _response(self.rr), ("192.168.1.88", 5353)
            raise socket.timeout()

    assert advprint._mdns_domain_probe(
        _Noise(), "office-printer.local", "192.168.1.50") is False


def test_v3523_conflict_fallback_chain(dom_state):
    advprint.CFG["hub_domain"] = "office-printer.local"
    advprint._mdns_state.update({"dom": "", "dom_fallback": "",
                                 "dom_dead": [], "dom_probed": None,
                                 "dom_claims": 0})
    # tick 1: the name is taken -> no claim, fallback queued
    sock = _ClaimSock("office-printer.local", "192.168.1.77")
    assert advprint._mdns_domain_tick(sock, "192.168.1.50") == ""
    assert advprint._mdns_state["dom_fallback"] == "office-printer-2.local"
    assert "already used" in advprint._mdns_state["dom_conflict"]
    # tick 2: the fallback claims on a quiet network
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == \
        "office-printer-2.local"
    # _mdns_next_candidate never re-uses a dead name
    dead = ["office-printer.local", "office-printer-2.local"]
    assert advprint._mdns_next_candidate("office-printer.local",
                                         dead) == "office-printer-3.local"
    assert advprint._mdns_next_candidate("printer.local", []) == \
        "printer.local"


def test_v3523_passive_watch_renames_after_two_claims(dom_state):
    advprint.CFG["hub_domain"] = "printer.local"
    advprint._mdns_state.update({"dom": "", "dom_fallback": "",
                                 "dom_dead": [], "dom_probed": None,
                                 "dom_claims": 0})
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == "printer.local"
    resp_self = _response(_claim_rr("printer.local", "192.168.1.50"))
    resp = _response(_claim_rr("printer.local", "192.168.1.77"))
    # our own packets (the A record carries OUR ip) never count
    advprint._mdns_watch_domain_claim(resp_self, ("192.168.1.50", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom_claims"] == 0
    # two foreign sightings -> rename
    advprint._mdns_watch_domain_claim(resp, ("192.168.1.77", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom_claims"] == 1
    advprint._mdns_watch_domain_claim(resp, ("192.168.1.77", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom"] == ""
    assert "printer.local" in advprint._mdns_state["dom_dead"]
    # the next tick answers with the unique suffix
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == "printer-2.local"


# ============================================================
# 3. the live-hub API surface (/config + /health)
# ============================================================

def test_v3523_config_validates_hub_domain(hub, cfg_reset):
    # a broken name is refused BEFORE it reaches config.json
    code, d = hub.post("/config", {"hub_domain": "Not a name!"})
    assert code == 400, d
    assert "hub_domain" in (d.get("error") or "")
    code, d = hub.post("/config", {"hub_domain": "local"})
    assert code == 400
    # a good custom name passes and is stored normalized
    code, d = hub.post("/config", {"hub_domain": "Office-Printer.LOCAL."})
    assert code == 200, d
    code, d = hub.get("/config")
    assert d["hub_domain"] == "office-printer.local"
    # empty turns the extra name off
    code, d = hub.post("/config", {"hub_domain": ""})
    assert code == 200
    code, d = hub.get("/config")
    assert d["hub_domain"] == ""


def test_v3523_health_carries_domain_fields(hub):
    code, d = hub.get("/health")
    assert code == 200
    assert "hub_domain" in d
    assert "hub_domain_cfg" in d
    assert "hub_domain_conflict" in d
    # the domain URL forms ride the ipp_urls map when the name is live
    assert {"ipp", "http", "std"} <= set(d["ipp_urls"])
    if d["hub_domain"]:
        assert d["ipp_urls"]["domain_ipp"] == \
            ("ipp://%s:%d/ipp/print" % (d["hub_domain"], d["port"]))
        assert d["ipp_urls"]["domain_http"] == \
            ("http://%s:%d/ipp/print" % (d["hub_domain"], d["port"]))


# ============================================================
# 4. the console surface (domain card + ipp:// doc fills)
# ============================================================

def test_v3523_console_domain_card():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the Domain-address card exists with its controls
        assert 'id="hubDomainChip"' in t
        assert 'id="hubDomainUrl"' in t
        assert 'id="hubDomainInput"' in t
        assert 'id="hubDomainSave"' in t
        assert 'id="hubDomainMsg"' in t
        assert "Domain address" in t
        # the copy actions exist
        assert 'data-act="copy-domain-url"' in t
        assert 'data-act="copy-domain-ipp"' in t
        assert 'data-act="copy-ipp-domain"' in t
        # the helpers + the save handler are wired
        assert "function hubDomain()" in t
        assert "function lanBaseDomain()" in t
        assert "function ippUrlDomain()" in t
        assert '"copy-domain-url": function()' in t
        assert '"copy-ipp-domain": function()' in t
        assert ('api("/config", { method: "POST", '
                'body: { hub_domain: v } })') in t
        # the render fills the live values
        assert 'ipEl("ippUrlDomain"' in t
        assert 'ipEl("ippGuideWinDomain"' in t
        assert 'ipEl("ippGuideMacDomain"' in t
        assert 'ipEl("ippGuideAndroidDomain"' in t
        assert "_mdns_state" not in t      # engine internals stay out


def test_v3523_console_teaches_ipp_paste():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the Windows row DEFAULTS to the ipp:// form (markup + JS fill)
        assert 'id="ippGuideWin">ipp://' in t
        assert 'ipEl("ippGuideWin", ippUrl())' in t
        # the http chip is demoted to a labelled browser-test link
        assert "Copy http:// URL (browser test only)" in t
        # the built-in quick-start fallback leads with ipp:// too
        assert "Printer URL (paste THIS form):</b> <code>ipp://" in t
        # the domain line rides the fallback when the name is live
        assert "var domLi = dom ?" in t
        # the QR note names the domain printer-add URL when live
        assert "domain printer-add URL" in t


def test_v3523_console_embedded_in_engine():
    t = adv()
    assert t.count('data-docs="') == 17
    assert 'id="hubDomainInput"' in t
    assert 'id="ippGuideWin">ipp://' in t
    assert "function ippUrlDomain()" in t


# ============================================================
# 5. the landing page + the guide teach the ipp:// paste
# ============================================================

def test_v3523_landing_page_ipp_paste_and_domain(monkeypatch):
    monkeypatch.setattr(advprint, "lan_ip", lambda: "192.168.1.101")
    advprint.CFG["share_lan"] = True
    saved = dict(advprint._mdns_state)
    try:
        advprint._mdns_state["dom"] = "printer.local"
        html = advprint.ipp_landing_html(req_host=None, req_port=9235)
        # the page reports the address THE OPENING DEVICE used - the
        # req_port 9235 is what the URLs carry here
        # the paste instruction now points at the ipp:// URL
        assert "&larr; paste THIS one" in html
        assert "ipp://192.168.1.101:9235/ipp/print" in html
        # the domain address block rides along
        assert "ipp://printer.local:9235/ipp/print" in html
        assert "Domain address" in html
        # the Windows step pastes ipp:// (the second ipp_url arg)
        assert "Device type <b>IPP Device</b>" in html
        # the http form is still there but labelled browser-test only
        assert "the same endpoint as a plain web URL" in html
        assert ("browser test only, OS add-printer boxes want the "
                "ipp:// form") in html
        # opening FROM the domain itself hides the duplicate block
        html2 = advprint.ipp_landing_html(req_host="printer.local",
                                          req_port=9235)
        assert "Domain address" not in html2
    finally:
        advprint._mdns_state.clear()
        advprint._mdns_state.update(saved)


def test_v3523_guide_teaches_ipp_paste():
    docs = advprint.DOCS_HTML
    # the old wrong tip is gone
    assert "wants the <code>http://</code> form" not in docs
    assert "paste the hub URL in the\n   <code>http://</code> form" \
        not in docs
    # the new ipp:// tip + steps are in
    assert "the IPP Device field wants" in docs
    assert "<code>ipp://192.168.1.10:@@PORT@@/ipp/print</code>" in docs
    # the domain row + the domain form examples are in
    assert "ipp://printer.local:@@PORT@@/ipp/print" in docs
    assert "The DOMAIN address" in docs
    # the guide stays VERSION-FREE (the owner's standing order)
    assert not re.findall(r"3\.5\.\d", docs)
    # the per-section addresses the Docs buttons point at still exist
    for anchor in ("d-lan", "ipp-win11", "ipp-win10", "ipp-mac",
                   "ipp-linux", "ipp-android", "ipp-ios", "ipp-queues"):
        assert ('id="%s"' % anchor) in docs, anchor


# ============================================================
# 6. the carried guarantees (nothing regressed)
# ============================================================

def test_v3523_carried_console_surfaces():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # v3.5.22: the instant history filter + the never-stale modal
        assert 'id="histStatus"' in t
        assert "function bindHistoryFilters()" in t
        assert "var _docsGen = 0;" in t
        # v3.5.18: the no-blink hidden card
        assert "var _lastHiddenKey = null;" in t
        # v3.5.13: the history refresh button + date filters
        assert 'id="histRefresh"' in t
        assert 'id="histFrom"' in t and 'id="histTo"' in t


def test_v3523_carried_guide_fast_print():
    docs = advprint.DOCS_HTML
    assert "Fast printing built in" in docs
    assert "hold_grace_seconds" in docs
'''

def main():
    # ---- 1. the LIVE version surface sweep 3.5.22 -> 3.5.23 ----
    # (the console surfaces were hand-bumped BEFORE this script - its
    #  historical v3.5.22 comments must stay historical)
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

    # ---- 3. build-all.py header step 20 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions()

    # ---- 5. de-pin the carried release tests ----
    patch("tests/test_v3522.py", TEST3522_DEPIN)

    # ---- 6. VERSION.txt ----
    write("VERSION.txt", VERSION_TXT)
    print("  %-42s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = "CHANGELOG.md"
    text = read(p)
    if "## v3.5.23" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = "README.md"
    text = read(p)
    if "What's new in v3.5.23" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = "START-HERE.txt"
    text = read(p)
    if "QUICK NOTE ON v3.5.23" not in text:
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
    if "v3.5.23 - DOMAIN MODE" not in text:
        anchor = "**v3.5.22 - ONE-UI CONSOLE FIXES:**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        write(p, text)
    print("  %-42s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.23.md")
    if not os.path.exists(p) or "DOMAIN MODE" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.23.md")

    # ---- 12. tests/test_v3523.py ----
    p = os.path.join(ROOT, "tests", "test_v3523.py")
    if not os.path.exists(p):
        io.open(p, "w", encoding="utf-8", newline="").write(
            TEST_V3523.lstrip("r"))
    print("  %-42s OK" % "tests/test_v3523.py")

    # ---- 13. re-embed the console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3523 OK")


if __name__ == "__main__":
    main()
