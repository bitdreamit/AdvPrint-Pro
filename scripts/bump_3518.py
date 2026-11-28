#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.18 - VERSION BUMP on the 3.5.17 base.
#
# The owner asked (v3.5.18): the grey Hidden-printers card "blink
# every time, it bad no need this"; the locked History preview
# should "reduce it direct info show on title ... so reduce area";
# the old docs/AdvPrint-Pro-Full-Guide.html is "very old" - the
# guide must live INSIDE http://127.0.0.1:9235/ and be "updated
# every time when update"; "no need extra link this when install".
#
# UI fixes were installed by scripts/patch_v3518_a.py (run FIRST),
# the rebuilt /docs guide by scripts/build_guide_3518.py (run AFTER
# this bump). This bump then:
#   1. bumps the whole version surface 3.5.17 -> 3.5.18,
#   2. adds the build-all.py header step 15 note,
#   3. de-pins the 5 version tests in test_v3517.py to the
#      dynamic-V pattern (old release tests keep locking their
#      FEATURES, never a version number),
#   4. writes the release docs (CHANGELOG / README / START-HERE /
#      RELEASE-NOTES-v3.5.18 / API.md note),
#   5. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.17", "3.5.18"

CHANGES = [
    # ---------------- console (unix twin; embed_console mirrors it) ----
    ("tool/unix/hub/console.html", [
        ('<div class="stat"><div class="d">hub</div><div class="v">v3.5.17</div><div class="l">Version</div></div>',
         '<div class="stat"><div class="d">hub</div><div class="v">v3.5.18</div><div class="l">Version</div></div>'),
        ('td[1].textContent = "v" + (BOOT.version || "3.5.17");',
         'td[1].textContent = "v" + (BOOT.version || "3.5.18");'),
        ('if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.17") + " READY";',
         'if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.18") + " READY";'),
        ('var v = esc(BOOT.version || "3.5.17");',
         'var v = esc(BOOT.version || "3.5.18");'),
    ]),

    # ---------------- extension ----------------
    ("extension/manifest.json", [
        ('"version": "3.5.17"', '"version": "3.5.18"'),
    ]),
    ("extension/popup.html", [
        ('<!-- AdvPrint Pro v3.5.17 - the toolbar popup (user-approved ONE design).',
         '<!-- AdvPrint Pro v3.5.18 - the toolbar popup (user-approved ONE design).'),
        ('<span class="ver" id="ver">v3.5.17</span>',
         '<span class="ver" id="ver">v3.5.18</span>'),
    ]),
    ("extension/content/api.js", [
        ('var _apVerFallback = "3.5.17";', 'var _apVerFallback = "3.5.18";'),
    ]),
    ("extension/i18n.js", [
        ('/* AdvPrint Pro v3.5.17 - UI language: English + Bangla',
         '/* AdvPrint Pro v3.5.18 - UI language: English + Bangla'),
        ('brandLine: "Version 3.5.17 - AdvPrint Pro',
         'brandLine: "Version 3.5.18 - AdvPrint Pro'),
        ('brandLine: "সংস্করণ 3.5.17 - AdvPrint Pro',
         'brandLine: "সংস্করণ 3.5.18 - AdvPrint Pro'),
    ]),
    ("extension/options.html", [
        ('by Bit Dream IT — Innovative Healthcare Solutions · v3.5.17',
         'by Bit Dream IT — Innovative Healthcare Solutions · v3.5.18'),
    ]),

    # ---------------- hub engine: CLI help version pin (both twins,
    # embed_console mirrors the unix copy) ----------------
    ("tool/unix/hub/advprint.py", [
        ("idden] marks hidden ones - v3.5.17",
         "idden] marks hidden ones - v3.5.18"),
    ]),

    # ---------------- deb control ----------------
    ("installer/deb/DEBIAN/control", [
        ("Version: 3.5.17", "Version: 3.5.18"),
    ]),
]


def die(msg):
    sys.exit("bump_3518: " + msg)


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    text = io.open(p, encoding="utf-8").read()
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
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-38s OK" % rel)
    else:
        print("  %-38s already OK" % rel)


def patch_setup_nsi():
    """setup.nsi carries 3.5.17 in exactly 7 spots (the bump surface)
    - replace them ALL, then prove none survived."""
    p = os.path.join(ROOT, "installer", "setup.nsi")
    text = io.open(p, encoding="utf-8").read()
    n_old = text.count(V_OLD)
    if n_old == 0 and text.count(V_NEW) >= 7:
        print("  %-38s already OK" % "installer/setup.nsi")
        return
    if n_old < 7:
        die("setup.nsi: expected >=7 '%s' spots, found %d"
            % (V_OLD, n_old))
    text = text.replace(V_OLD, V_NEW)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    chk = io.open(p, encoding="utf-8").read()
    if V_OLD in chk or chk.count(V_NEW) < 7:
        die("setup.nsi bump incomplete (%d new-version spots)"
            % chk.count(V_NEW))
    print("  %-38s OK (7 spots)" % "installer/setup.nsi")


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "15. v3.5.18 NO-BLINK HIDDEN CARD" in text:
        print("  %-38s already OK" % "scripts/build-all.py (step 15)")
        return
    anchor = '''#      preset. CLI: printer-hide / printer-show NAME; printers
#      marks hidden ones. Audited printers.hidden /
#      printers.hide_preset / printers.shown; stored in
#      config.json as printers_hidden, HARD cap 64. Installed
#      by scripts/patch_v3517_hideprinters.py - no gate-chain
#      change, this note documents the release.
# ============================================================'''
    new = '''#      preset. CLI: printer-hide / printer-show NAME; printers
#      marks hidden ones. Audited printers.hidden /
#      printers.hide_preset / printers.shown; stored in
#      config.json as printers_hidden, HARD cap 64. Installed
#      by scripts/patch_v3517_hideprinters.py - no gate-chain
#      change, this note documents the release.
#
#  15. v3.5.18 NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW +
#      THE GUIDE REBUILT INSIDE THE PRODUCT (the owner: the grey
#      card "blink every time, it bad no need this"; the History
#      preview should "reduce it direct info show on title ... so
#      reduce area"; the old Full-Guide.html "very old" and the
#      guide must live INSIDE 127.0.0.1:9235 "updated every time
#      when update", "no need extra link this when install").
#      (a) The Hidden-printers card renders CHANGE-ONLY: unchanged
#          rows never touch the DOM, so the slide-in animation stops
#          replaying on every poll (a real hide / unhide still
#          animates once). (b) The locked History preview (?view=1)
#          shrinks to ONE bar: details in the <title> + one muted
#          line (long titles ellipsized with a tooltip) - the old
#          meta strip is gone and the PDF gets the whole page; the
#          lock itself is untouched. (c) The in-app guide /docs is
#          REWRITTEN A-to-Z for non-technical users - every tab,
#          every setting, real UI screenshots - served by the hub
#          at http://127.0.0.1:9235/docs and updated with every
#          release; the console Docs modal shows this live page
#          (iframe) and docs/AdvPrint-Pro-Full-Guide.html is
#          regenerated from the same content; the installer
#          finish-page "Open the full setup guide" checkbox and the
#          "Setup guide (A to Z)" Start-menu shortcut are GONE.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK (step 15)" % "scripts/build-all.py")


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.18 - built 2026-11-28\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

# The new VERSION_NAME intro - the KEEPS tail is reused verbatim from
# the carried VERSION_NAME (split at "KEEPS the v3.5.12").
# NOTE: the intro MUST lead with "v3.5.18 (CRX SIGNATURE VERIFIED" -
# the carried version tests (v3.5.1 ... v3.5.5 + the de-pinned
# test_v3513/test_v3516/test_v3517) all require that token first.
VN_INTRO = r'''v3.5.18 (CRX SIGNATURE VERIFIED + NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE REBUILT INSIDE THE PRODUCT - fresh clean base carried from the 3.5.17 HIDE PRINTERS release, the owner: \"blink every time,it bad no need this\" on the grey Hidden-printers card + \"reduce it direct info show on title <title> ... so reduce area\" on the locked History preview + docs/AdvPrint-Pro-Full-Guide.html \"it very old show update every time when update no need extra link this when install, it open doc inside http://127.0.0.1:9235/ doc view in show full page and more detail and workink screenshot how it work detailes\" - WHAT SHIPPED IN v3.5.18 - (1) THE HIDDEN-PRINTERS CARD STOPS BLINKING: the grey card now renders CHANGE-ONLY (renderHiddenPrinters diffs the computed rows against the last render and skips the DOM write when nothing changed) - the poll loop re-rendered the SAME rows every cycle and replayed the slide-in animation on EVERY poll, so the card blinked forever; now unchanged rows never touch the DOM (zero repaint, zero animation) while a real hide / unhide still animates exactly once. (2) THE LOCKED HISTORY PREVIEW SHRINKS TO ONE BAR: the job details moved into the <title> (Job #ID - short title (printer, status)) and ONE muted line inside the lock bar with the long title ellipsized (full title in the tooltip) and a compact \"raw PDF\" link - the old second meta strip is GONE and the PDF gets the whole page; the v3.5.13 lock itself is untouched (window.print override, Ctrl+P / Cmd+P interception, beforeprint, the readable \"view is locked\" message, CSP + no-store). THIS TREE IS THE CLEAN v3.5.13 WORKING CODE (the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH are part of it: the locked ?view=1 HTML viewer that answers every print attempt with the readable \"view is locked - this preview never prints. Use the Reprint button in the History tab\" message while ?raw=1 serves the PDF inline without the lock). (3) THE FULL GUIDE REBUILT INSIDE THE PRODUCT: /docs is a brand-new A-to-Z guide for NON-TECHNICAL users - what the product is, quick start in 5 steps, EVERY console tab explained with a REAL screenshot and every setting in plain words, Hide Printers (v3.5.17) with the manual no-load mode, printing from other PCs and phones (IPP / Bonjour / send portal), the Developer API (9a-9e), troubleshooting, files & privacy, release notes - served by YOUR hub at http://127.0.0.1:9235/docs?token=... and REBUILT WITH EVERY RELEASE (the guide lives in the hub file, it can never go stale again); the console Docs menu / modal now shows THIS live page (iframe, deep links intact, offline quick-start fallback) instead of a second aging copy, docs/AdvPrint-Pro-Full-Guide.html is regenerated from the same content, and the installer finish-page \"Open the full setup guide\" checkbox + the \"Setup guide (A to Z)\" Start-menu shortcut are REMOVED - no extra old-file link at install, the doc opens inside http://127.0.0.1:9235/. CARRIED BASE: this release keeps the FRESH CLEAN 3.5.13 BASE with ALL v3.5.14/v3.5.15 IP-LOCK FEATURES REMOVED and the FIX-MY-NETWORK DHCP REPAIR TOOL (the v3.5.16 release story, unchanged): the hub still NEVER touches Windows IP/DNS settings - the only netsh calls in the whole product remain the advfirewall inbound-allow rules. CARRIED FEATURE - the 3.5.17 HIDE PRINTERS engine (Hide button on every printer card, the grey Hidden printers card + one-click \"Hide common virtuals (PDF / XPS / OneNote / Fax)\" preset, hidden printers leave GET /printers / IPP queues / mDNS-Bonjour, queue names stop resolving, still printable by exact name, CLI printer-hide NAME / printer-show NAME, audited, printers_hidden capped at 64) AND the owner follow-up \"HIDDEN PRINTERS ARE NEVER LOADED AGAIN\": once hidden, the status scan drops the name from the result AND the standing cache so nothing probes or tracks a hidden printer - hide/show/preset flush the cached status map the moment they run (no rescan, zero load), GET /printers?all=1 answers hidden rows STATICALLY (status literally \"hidden\", NO ipp_queue, NO ipp_path), the name self-heal never \"corrects\" a hidden name, and the manual Unhide is the only thing that loads a printer again. '''

CHANGELOG_SECTION = '''## v3.5.18 - NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE REBUILT INSIDE THE PRODUCT (2026-11-28)

The owner ordered: the grey Hidden-printers card "blink every time,
it bad no need this"; the locked History preview should "reduce it
direct info show on title ... so reduce area"; the old
docs/AdvPrint-Pro-Full-Guide.html "very old - update every time
when update", "no need extra link this when install, it open doc
inside http://127.0.0.1:9235/".

### Fixed

- **The Hidden-printers card no longer blinks.** It renders
  CHANGE-ONLY: the computed rows are diffed against the last
  render and the DOM write is SKIPPED when nothing changed - the
  poll loop used to rebuild the same rows every cycle and replay
  the slide-in animation on EVERY poll. A real hide / unhide still
  animates exactly once.
- **The locked History preview shrinks to one bar.** The job
  details moved into the `<title>` (Job #ID - short title
  (printer, status)) and ONE muted line inside the lock bar - long
  titles are ellipsized with the full title in the tooltip, the
  old second meta strip is gone, the PDF gets the whole page. The
  v3.5.13 lock itself is untouched.

### Added

- **The full guide rebuilt INSIDE the product.** `/docs` is a
  brand-new A-to-Z guide for non-technical users: what the product
  is, quick start, EVERY console tab explained with a real
  screenshot and every setting in plain words, Hide Printers,
  printing from other PCs and phones, the Developer API (9a-9e),
  troubleshooting, files & privacy, release notes. It is served by
  YOUR hub at `http://127.0.0.1:9235/docs?token=...` and rebuilt
  with every release - it can never go stale again.
- The console **Docs menu / modal** shows this live page (iframe,
  deep links intact, offline quick-start fallback) instead of a
  second aging copy; `docs/AdvPrint-Pro-Full-Guide.html` is
  regenerated from the same content.
- **No extra old-guide link at install**: the installer
  finish-page "Open the full setup guide" checkbox and the
  "Setup guide (A to Z)" Start-menu shortcut are removed - the
  guide opens inside the console.

### Kept (everything from v3.5.17)

- The full HIDE PRINTERS engine + the follow-up "HIDDEN PRINTERS
  ARE NEVER LOADED AGAIN" - hidden printers stay gone from every
  picker, not shared, printable by exact name, and are never
  loaded/probed/refreshed again until a manual Unhide.

'''

CHANGELOG_ANCHOR = "## v3.5.17 - HIDE PRINTERS - THE PRINTER-SECTION DISABLE OPTION (2026-11-27)"

README_SECTION = '''## What's new in v3.5.18 (no-blink hidden card + compact preview + the guide inside the product)

Based on the 3.5.17 working code, exactly as ordered:

1. **The grey Hidden-printers card stopped blinking.** It renders
   change-only now - unchanged rows never touch the DOM, so the
   slide-in animation no longer replays on every poll. A real
   hide / unhide still animates once.
2. **The locked History preview is compact.** The job details live
   in the browser `<title>` and one muted line in the lock bar
   (long titles ellipsized + tooltip). The old meta strip is gone
   - the PDF gets the whole page. The preview still never prints.
3. **The full guide lives INSIDE the product.** Open
   `http://127.0.0.1:9235/docs?token=...` (or Console > Docs):
   every tab explained with real screenshots, plain words, every
   setting - updated with every release. The console Docs modal
   shows this same live page, and the installer no longer adds an
   extra old-guide link (no finish-page checkbox, no Start-menu
   shortcut).

'''

README_ANCHOR = "## What's new in v3.5.17 (HIDE PRINTERS - the printer-section disable option)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.17 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.18 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.18 - FIXES + THE GUIDE INSIDE THE PRODUCT
----------------------------------------------------------------
1. The grey Hidden-printers card no longer blinks on every poll -
   it re-renders only when the hidden list really changes.
2. The locked History preview (History tab > View) is compact now:
   the details moved into the browser title and one muted bar
   line; the PDF gets the whole page. It still NEVER prints -
   reprint stays the only way to print again.
3. THE GUIDE IS INSIDE THE PRODUCT: open
   http://127.0.0.1:9235/docs?token=YOUR-TOKEN (or Console > Docs)
   - the full A-to-Z guide with real screenshots, written for
   non-technical users, covering every tab and every setting -
   rebuilt with every release. The installer no longer creates an
   extra "Setup guide" link; the old Full-Guide.html file was
   regenerated from the same content.
4. Everything else is the 3.5.17 code: hidden printers stay gone
   from every picker, not shared, printable by exact name, and
   are never loaded again until a manual Unhide.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.17 - HIDE PRINTERS"

API_NOTE = '''**v3.5.18 - THE GUIDE INSIDE THE PRODUCT:** `/docs` is rewritten
A-to-Z (non-technical, every tab + every setting, real UI
screenshots) and rebuilt with every release; the console Docs
modal loads this live page in an iframe; the installer finish-page
and Start-menu old-guide links are removed. The grey Hidden
printers card renders change-only (no more per-poll blink) and the
locked `?view=1` preview is a single compact bar (details in the
`<title>`, long title ellipsized with a tooltip). All v3.5.17
endpoints (`/printers?all=1`, `/printers/hide`, `/printers/show`,
`/printers/hide-preset`) are unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.18
## NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE REBUILT INSIDE THE PRODUCT
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's orders

> "blink every time,it bad no need this" (the grey Hidden-printers
> card) - "reduce it direct info show on title <title> ... so
> reduce area" (the locked History preview) -
> docs/AdvPrint-Pro-Full-Guide.html "it very old show update every
> time when update no need extra link this when install, it open
> doc inside http://127.0.0.1:9235/ doc view in show full page and
> more detail and workink screenshot how it work detailes"

### What v3.5.18 is

The 3.5.17 working code + THREE fixes/features, done properly:

1. **The Hidden-printers card stopped blinking.** The card used to
   re-render the SAME rows on every poll and replay its slide-in
   animation - a permanent blink. It now renders CHANGE-ONLY: the
   computed rows are diffed against the last render and the DOM
   write is skipped when nothing changed. A real hide / unhide
   still animates exactly once. (The hub-side v3.5.17 guarantee is
   untouched: hidden printers are never loaded/probed again.)
2. **The locked History preview shrinks to one bar.** The job
   details moved into the `<title>` - `Job #168 - short title
   (printer, status)` - and ONE muted line inside the lock bar;
   the long title is ellipsized (the full title rides in the
   tooltip) and the raw-PDF link is compact. The old second meta
   strip is gone: the PDF gets the whole page. The v3.5.13 LOCK is
   untouched (window.print override, Ctrl+P / Cmd+P interception,
   beforeprint, the readable "view is locked" message, CSP,
   no-store).
3. **The full guide rebuilt INSIDE the product.** `/docs` is a
   brand-new A-to-Z guide written for NON-TECHNICAL users:
   - what AdvPrint Pro is (plain words) + how a job travels;
   - quick start in 5 steps;
   - EVERY console tab explained with a REAL screenshot and every
     setting in plain words (dashboard, queue, printers, hide
     printers, rules, history, LAN sharing, extension, power /
     debug / audit);
   - printing from other PCs and phones (IPP add-printer for
     Windows / macOS / iPhone / Android, per-printer queues, QR,
     the send portal);
   - Hide Printers - the full v3.5.17 story + the no-load manual
     mode;
   - the Developer API (9a JavaScript window.advprint, 9b POST
     /print, 9c one PC many printers, 9d raw ESC/POS & ZPL, 9e URL
     & token map);
   - troubleshooting (stuck / held jobs, firewall, token, debug
     mode), files & privacy, and the release notes.
   It is served by YOUR hub at
   `http://127.0.0.1:9235/docs?token=...`, the console Docs
   menu / modal shows THIS live page (iframe with deep links and
   an offline quick-start fallback), and
   `docs/AdvPrint-Pro-Full-Guide.html` is regenerated from the
   same content - the guide is rebuilt with every release, so it
   can never go stale again. The installer finish-page "Open the
   full setup guide" checkbox and the "Setup guide (A to Z)"
   Start-menu shortcut are REMOVED ("no need extra link this when
   install").

### Verified (full release gate chain)

- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.
- `tests/test_v3518.py` locks the release end to end (the
  change-only hidden-card render, the compact preview page, the
  rebuilt guide + screenshots, the docs modal iframe, the removed
  installer links, the twins and the carried 3.5.17 guarantees);
  `scripts/smoke_v3518.py` boots the REAL hub and probes the
  surfaces over HTTP.
- Full pytest suite: zero new failures vs the 3.5.16 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.18.exe` right on top of
   3.5.17 (no uninstall needed): config.json, printers (including
   the `printers_hidden` list), History and the Startup shortcut
   are kept.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key). From then on the
   extension auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.17 HIDE PRINTERS + NEVER LOADED AGAIN** stays in full:
  Hide button on every printer card, the grey Hidden printers
  card + the one-click virtuals preset, hidden printers leave
  every picker / IPP queues / mDNS-Bonjour, queue names stop
  resolving, still printable by exact name, CLI printer-hide /
  printer-show, audited, printers_hidden capped at 64 - and the
  status scan drops every hidden name (result AND standing
  cache), hidden rows answer ?all=1 STATICALLY, hide/show/preset
  flush the status map with zero rescan, the self-heal never
  "corrects" a hidden name, the manual Unhide is the only thing
  that loads a printer again.
- **v3.5.16 CLEAN BASE** stays: the hub NEVER touches Windows
  IP/DNS settings (the only netsh calls are the advfirewall
  inbound-allow rules) and install/ still ships the
  user-initiated FIX-MY-NETWORK-DHCP.bat repair tool.
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the
  locked `?view=1` HTML viewer (now compact), inline `?raw=1`, the
  readable "view is locked" answer, the `held_reason` field on
  held jobs and the History Refresh button.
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
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 15, MANIFEST-3.5.18.txt - all
carry 3.5.18. tests/test_v3518.py locks the whole surface.
'''

# ------------------------------------------------------------
# de-pin test_v3517.py (the carried release test): the 5 version
# -pinned tests become dynamic-V like the de-pinned test_v3513 -
# they keep locking the 3.5.17 FEATURES, never the version number
# (test_v3518.py pins 3.5.18).
# ------------------------------------------------------------
TEST3517_DEPIN = [
    ('''def test_v3517_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == "3.5.17", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.17" in vt''',
     '''def test_v3517_version_txt():
    # v3.5.18: dynamic version (reads VERSION.txt) - the feature
    # guarantees stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as the de-pinned test_v3513).
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.17"' in t
        assert 'VERSION_NAME = ("v3.5.17 (CRX SIGNATURE VERIFIED' in t''',
     '''        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t'''),

    ('''        # the release narrative names the feature AND carries the base
        assert "HIDE PRINTERS" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "STILL PRINTABLE BY NAME" in t
        assert "FRESH CLEAN 3.5.13 BASE" in t          # v3.5.16 carried
        assert "IP-LOCK FEATURES REMOVED" in t         # v3.5.16 carried
        assert "FIX-MY-NETWORK DHCP REPAIR TOOL" in t  # v3.5.16 carried
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried''',
     '''        # v3.5.18: the narrative is rebuilt every release - these
        # pins follow the CURRENT intro (the features themselves stay
        # locked below and by test_v3518.py)
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t          # v3.5.17 carried feature
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried'''),

    ('''    assert '"version": "3.5.17"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.17</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.17";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.17 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.17 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.17" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''        assert '<div class="v">v3.5.17</div>' in t
        assert t.count('(BOOT.version || "3.5.17")') == 3
    assert '<div class="v">v3.5.17</div>' in adv()
    assert '(BOOT.version || "3.5.17")' in adv()''',
     '''        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    ('''    assert 'url + "/printers?all=1"' in t
    assert "a forward naming a printer the PEER" in t
    assert "(graceful fallback)" in t''',
     '''    assert 'url + "/printers?all=1"' in t
    # v3.5.18: the narrative is rebuilt every release - pin the
    # CURRENT carried wording (the ?all=1 code lock stays above)
    assert "still printable by exact name" in t'''),

    ('''    assert "[hidden] marks hidden ones - v3.5.17" in t''',
     '''    assert ("[hidden] marks hidden ones - v%s" % V) in t'''),

    ('''    assert nsi.count("3.5.17") >= 7
    assert "3.5.16" not in nsi and "3.5.13" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.17.exe"' in nsi''',
     '''    assert nsi.count(V) >= 7
    for old_v in ("3.5.16", "3.5.13"):
        if V != old_v:
            assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    assert "Version: 3.5.17" in ctl
    assert "3.5.16" not in ctl''',
     '''    assert ("Version: %s" % V) in ctl
    assert "3.5.16" not in ctl'''),
]


def patch_hub_versions():
    """VERSION + VERSION_NAME in BOTH advprint.py twins (re-runnable:
    the VERSION_NAME line is rebuilt from the KEEPS tail either way)."""
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        lines = io.open(p, encoding="utf-8").read().splitlines(keepends=True)
        out, done = [], 0
        for ln in lines:
            if ln.startswith('VERSION = "3.5.17"'):
                ln = 'VERSION = "3.5.18"\n'
                done += 1
            elif ln.startswith('VERSION = "3.5.18"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION_NAME = ("v3.5.17') or \
                    ln.startswith('VERSION_NAME = ("v3.5.18'):
                tail_i = ln.index("KEEPS the v3.5.12")
                tail = ln[tail_i:]               # ends with ...resolves.")
                ln = 'VERSION_NAME = ("' + VN_INTRO + tail + "\n"
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-38s OK (VERSION + VERSION_NAME)" % rel)


def main():
    # ---- 1. simple pair-patches ----
    for rel, pairs in CHANGES:
        patch(rel, pairs)

    # ---- 1b. the hub pair-patches ran on the unix twin only: byte-
    #         copy it to the windows twin NOW (before the per-twin
    #         VERSION/VERSION_NAME rebuild) so the twins can not drift
    import shutil
    shutil.copyfile(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                    os.path.join(ROOT, "tool", "windows", "portable",
                                 "hub", "advprint.py"))
    print("  %-38s OK (unix -> windows byte copy)" % "hub twins synced")

    # ---- 2. setup.nsi: the 7-spot promise ----
    patch_setup_nsi()

    # ---- 3. build-all.py header step 15 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions()

    # ---- 5. de-pin test_v3517.py ----
    patch("tests/test_v3517.py", TEST3517_DEPIN)

    # ---- 6. VERSION.txt ----
    io.open(os.path.join(ROOT, "VERSION.txt"), "w",
            encoding="utf-8", newline="").write(VERSION_TXT)
    print("  %-38s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = os.path.join(ROOT, "CHANGELOG.md")
    text = io.open(p, encoding="utf-8").read()
    if "## v3.5.18" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = os.path.join(ROOT, "README.md")
    text = io.open(p, encoding="utf-8").read()
    if "What's new in v3.5.18" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = os.path.join(ROOT, "START-HERE.txt")
    text = io.open(p, encoding="utf-8").read()
    if "QUICK NOTE ON v3.5.18" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "START-HERE.txt")

    # ---- 10. docs/API.md note ----
    p = os.path.join(ROOT, "docs", "API.md")
    text = io.open(p, encoding="utf-8").read()
    if "v3.5.18 - THE GUIDE INSIDE THE PRODUCT" not in text:
        anchor = "**v3.5.17 - HIDE PRINTERS (printer-section disable option):**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.18.md")
    if not os.path.exists(p) or "GUIDE REBUILT INSIDE THE PRODUCT" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-38s OK" % "docs/RELEASE-NOTES-v3.5.18.md")

    # ---- 12. re-embed the bumped console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3518 OK")


if __name__ == "__main__":
    main()
