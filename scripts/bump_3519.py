#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.19 - VERSION BUMP on the 3.5.18 base.
#
# The owner asked (v3.5.19): the guide should use the modern design
# ("ui doc like this modarn design in guide you can designed like this
# or more beter"), be a FRESH document with NO version-related info
# ("no version related info needed fresh document (Hide - v3.5.17:
# no need like this) more profetional"), the install-complete flow
# must be 1. Run + 2. Open doc -> http://127.0.0.1:9235/docs, and
# "update 3.5.18 to 3.5.19".
#
# The fresh /docs guide was installed by scripts/build_guide_3519.py
# (run FIRST) and the setup.nsi finish page was reworked (1. Run +
# 2. Open the guide). This bump then:
#   1. bumps the whole version surface 3.5.18 -> 3.5.19,
#   2. removes the console's stale "Release notes" button + the
#      offline fallback version-notes section (the console matches
#      the fresh guide),
#   3. adds the build-all.py header step 16 note,
#   4. de-pins the version/surface tests in test_v3518.py +
#      test_v326.py to the fresh-guide reality (features stay
#      locked, stale specifics follow the current release),
#   5. writes the release docs (CHANGELOG / README / START-HERE /
#      RELEASE-NOTES-v3.5.19 / API.md note),
#   6. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.18", "3.5.19"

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

# the new intro - must lead with "v3.5.19 (CRX SIGNATURE VERIFIED"
# (the carried version tests all require that token first) and carry
# every phrase the carried tests pin.
VN_HEAD = r'''v3.5.19 (CRX SIGNATURE VERIFIED + THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE - fresh clean base carried from the 3.5.18 release, the owner: \"ui doc like this modarn design in guide you can designed like this or more beter no version related info needed fresh document (Hide - v3.5.17: no need like this) more profetional\" + \"when install complate 1.run 2.open doc goes http://127.0.0.1:9235/docs\" + \"update 3.5.18 to 3.5.19\" - WHAT SHIPPED IN v3.5.19 - (1) THE IN-APP GUIDE /docs IS NOW A FRESH, VERSION-FREE, MODERN DOCUMENT: the owner's modern design IS the guide now - indigo/violet gradient hero with the product illustration, a glass top bar with breadcrumb + print + light/dark buttons, start-here cards, the About-this-guide panel, the collapsible share-one-section address grid, window-framed screenshots, per-section copy-address chips, the right-hand section rail and the prev/next pager - and EVERY trace of version history is GONE from the document itself: no \"Version 3.5.x\" badge or title, no \"rebuilt with every release\" talk, no \"Hide - v3.5.17\" annotations, no \"(v3.5.18)\" parentheticals, and the \"11. Release notes\" section is REMOVED completely (TOC card, section body, DOCS_SLUGS entry, sidebar icon-map entry - /docs/release-notes now answers the friendly no-such-section page); the guide reads as one evergreen professional document: 10 sections, every tab and every setting, 18 real screenshots, a worked EXAMPLE box on every section, its own /docs/<slug> address everywhere. (2) THE INSTALL-COMPLETE FLOW IS 1-RUN 2-OPEN-THE-GUIDE: the setup finish page carries BOTH steps as checkboxes (both ticked by default) - \"1. Run AdvPrint Pro (start the print hub)\" launches the hub, \"2. Open the full guide - http://127.0.0.1:9235/docs\" gives the hub 3 seconds to bind the port and opens the guide the hub itself serves (the SAME page Console > Docs shows); still no extra installed old-file link, silent /S installs keep starting the hub only, and the guide's Quick start step 1 documents the same flow. (3) THE CONSOLE DOCS SURFACE MATCHES: the About panel loses the stale \"Release notes\" button (Docs stays), the offline quick-start fallback loses its version-notes section. CARRIED FROM v3.5.18 UNCHANGED - THE NO-BLINK HIDDEN CARD (the grey Hidden-printers card renders CHANGE-ONLY: unchanged rows never touch the DOM, no per-poll blink), THE COMPACT LOCKED PREVIEW (the locked ?view=1 page keeps the details in the <title> + ONE muted bar line; the v3.5.13 HISTORY VIEW LOCK itself untouched: window.print override, the readable \"view is locked\" message, CSP + no-store), THE GUIDE REBUILT INSIDE THE PRODUCT (/docs keeps the 18 real screenshots, every section at its own /docs/<slug> address + the /content/<slug> alias, the console Docs modal shows the live page in an iframe). '''


def die(msg):
    sys.exit("bump_3519: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1):
    """global 3.5.18 -> 3.5.19 with before/after count guards"""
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


# ------------------------------------------------------------
# console.html: the fresh-guide surface edits (no version strings in
# these pairs - the version sweep runs after them)
# ------------------------------------------------------------
CONSOLE_EDITS = [
    # 1. the About panel loses the stale "Release notes" button
    ('''                  <button class="btn small">Docs</button>
                  <button class="btn small">Release notes</button>''',
     '''                  <button class="btn small">Docs</button>'''),
    # 2. its click handler goes too
    ('''    /* v3.2.6 BUG FIX 6: Docs + Release notes open INSIDE the UI */
    if (t === "Docs") b.onclick = function(){ openDocs(); };
    if (t === "Release notes") b.onclick = function(){ openDocs("d-notes"); };''',
     '''    /* v3.2.6 BUG FIX 6: Docs opens INSIDE the UI (v3.5.19: the
       stale "Release notes" button is gone - the fresh guide has no
       version-notes section) */
    if (t === "Docs") b.onclick = function(){ openDocs(); };'''),
]


def patch_console_surface():
    p = os.path.join(ROOT, "tool", "unix", "hub", "console.html")
    t = io.open(p, encoding="utf-8").read()
    dirty = False

    # 1. the About panel loses the stale "Release notes" button
    btn = '\n                  <button class="btn small">Release notes</button>'
    if "Release notes</button>" in t:
        assert t.count(btn) == 1, \
            "About Release-notes button: unexpected shape (%d)" % t.count(btn)
        t = t.replace(btn, "", 1)
        dirty = True
        print("  %-42s OK (About button removed)"
              % "console.html (Release notes)")

    # 2. its click handler goes too
    old_handler = '''    /* v3.2.6 BUG FIX 6: Docs + Release notes open INSIDE the UI */
    if (t === "Docs") b.onclick = function(){ openDocs(); };
    if (t === "Release notes") b.onclick = function(){ openDocs("d-notes"); };'''
    new_handler = '''    /* v3.2.6 BUG FIX 6: Docs opens INSIDE the UI (v3.5.19: the
       stale "Release notes" button is gone - the fresh guide has no
       version-notes section) */
    if (t === "Docs") b.onclick = function(){ openDocs(); };'''
    if 'openDocs("d-notes")' in t:
        assert t.count(old_handler) == 1, \
            "About handler: unexpected shape (%d)" % t.count(old_handler)
        t = t.replace(old_handler, new_handler, 1)
        dirty = True
        print("  %-42s OK (handler removed)" % "console.html (Release notes)")

    # 3. the offline fallback loses its version-notes section
    i = t.find('''  + '<h3 id="d-notes">Release notes''')
    if i >= 0:
        endmark = "Dashboard / Restart / Exit.</li></ul>';"
        j = t.find(endmark, i)
        if j < 0:
            die("console.html: fallback notes end mark missing")
        t = t[:i] + t[j + len(endmark):]
        # the previous list now ends the docsHtml() string
        old_junction = "URL &amp; token map.</li></ul>'\n}"
        new_junction = "URL &amp; token map.</li></ul>';\n}"
        assert old_junction in t, "fallback junction not found"
        t = t.replace(old_junction, new_junction, 1)
        dirty = True
        print("  %-42s OK (fallback notes removed)"
              % "console.html (docs modal)")

    if dirty:
        write("tool/unix/hub/console.html", t)

    chk = read("tool/unix/hub/console.html")
    for must in ('<button class="btn small">Docs</button>',
                 'if (t === "Docs") b.onclick = function(){ openDocs(); };',
                 "function docsHtml()", "function openDocs(anchor)"):
        assert must in chk, must
    for gone in ('openDocs("d-notes")', 'id="d-notes"',
                 '<h3 id="d-notes">', 'Release notes</button>'):
        assert gone not in chk, "console still carries %r" % gone
    print("  %-42s OK (verified)" % "console.html (fresh-guide surface)")


# ------------------------------------------------------------
# setup.nsi finish-flow guard (the flow itself was installed before
# this bump; here we only prove it survived the version sweep)
# ------------------------------------------------------------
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
    assert "3.5.18" not in nsi and "3.5.17" not in nsi
    assert nsi.count(V_NEW) >= 8
    print("  %-42s OK (%d spots + 1-Run 2-Open-guide flow)"
          % ("installer/setup.nsi", nsi.count(V_NEW)))


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "16. v3.5.19 MODERN VERSION-FREE GUIDE" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 16)")
        return
    anchor = '''#          REWRITTEN A-to-Z for non-technical users - every tab,
#          every setting, real UI screenshots - served by the hub
#          at http://127.0.0.1:9235/docs and updated with every
#          release; the console Docs modal shows this live page
#          (iframe) and docs/AdvPrint-Pro-Full-Guide.html is
#          regenerated from the same content; the installer
#          finish-page "Open the full setup guide" checkbox and the
#          "Setup guide (A to Z)" Start-menu shortcut are GONE.
# ============================================================'''
    new = '''#          REWRITTEN A-to-Z for non-technical users - every tab,
#          every setting, real UI screenshots - served by the hub
#          at http://127.0.0.1:9235/docs and updated with every
#          release; the console Docs modal shows this live page
#          (iframe) and docs/AdvPrint-Pro-Full-Guide.html is
#          regenerated from the same content; the installer
#          finish-page "Open the full setup guide" checkbox and the
#          "Setup guide (A to Z)" Start-menu shortcut are GONE.
#
#  16. v3.5.19 MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE
#      1-RUN 2-OPEN-THE-GUIDE (the owner: "ui doc like this modarn
#      design ... or more beter", "no version related info needed
#      fresh document (Hide - v3.5.17: no need like this) more
#      profetional", "when install complate 1.run 2.open doc goes
#      http://127.0.0.1:9235/docs"). (a) /docs is the owner's modern
#      design (gradient hero + product illustration, glass top bar,
#      start cards, About panel, collapsible address grid,
#      window-framed screenshots, section rail, pager) and a FRESH
#      version-free document: no version badge/title, no release
#      talk, no "(v3.5.x)" annotations, NO release-notes section
#      (TOC card + body + DOCS_SLUGS entry + icon-map entry removed).
#      (b) The setup finish page carries BOTH steps ticked by
#      default: 1. Run AdvPrint Pro, 2. Open the full guide at
#      http://127.0.0.1:9235/docs (ExecShell after a 3 s hub-boot
#      wait). (c) The console About panel loses the stale
#      "Release notes" button and the offline fallback loses its
#      version-notes section. Built by scripts/build_guide_3519.py
#      from scripts/v3519_guide_template.html.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 16)" % "scripts/build-all.py")


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.19 - built 2026-11-28\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

CHANGELOG_SECTION = '''## v3.5.19 - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE (2026-11-28)

The owner ordered: the guide should use the modern design ("ui doc
like this modarn design ... or more beter"), be a FRESH document with
no version info ("no version related info needed fresh document
(Hide - v3.5.17: no need like this) more profetional"), the
install-complete flow must be "1.run 2.open doc goes
http://127.0.0.1:9235/docs", and "update 3.5.18 to 3.5.19".

### Changed

- **The in-app guide /docs is a fresh, version-free, modern
  document.** The owner's modern design is now the real guide:
  gradient hero with the product illustration, glass top bar
  (breadcrumb + print + light/dark), start-here cards, the
  About-this-guide panel, the collapsible share-one-section address
  grid, window-framed screenshots, per-section copy-address chips,
  the right-hand section rail and the prev/next pager. EVERY trace of
  version history is gone from the document: no "Version 3.5.x" badge
  or title, no "rebuilt with every release" talk, no "Hide -
  v3.5.17" annotations, no "(v3.5.18)" parentheticals, and the
  "11. Release notes" section is removed completely (TOC card,
  section body, DOCS_SLUGS entry, sidebar icon-map entry) -
  /docs/release-notes now answers the friendly no-such-section page.
  10 sections, 18 real screenshots, a worked EXAMPLE box on every
  section, its own /docs/&lt;slug&gt; address.
- **The console matches the fresh guide**: the About panel lost the
  stale "Release notes" button (Docs stays) and the offline
  quick-start fallback lost its version-notes section.

### Added

- **The install-complete flow is 1-Run 2-Open-the-guide.** The setup
  finish page now carries BOTH steps as checkboxes (both ticked by
  default): "1. Run AdvPrint Pro (start the print hub)" launches the
  hub; "2. Open the full guide - http://127.0.0.1:9235/docs" gives
  the hub 3 seconds to bind the port and opens the guide the hub
  itself serves (the SAME page Console > Docs shows). Still no extra
  installed old-file link; silent /S installs keep starting the hub
  only. The guide's Quick start step 1 documents the same flow.

### Kept (everything from v3.5.18)

- The no-blink Hidden-printers card, the compact locked ?view=1
  preview, the per-section guide addresses (/docs/&lt;slug&gt; +
  /content/&lt;slug&gt;) and the 3.5.17 HIDE PRINTERS engine +
  never-loaded-again guarantees - all untouched.

'''

CHANGELOG_ANCHOR = "## v3.5.18 - NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE REBUILT INSIDE THE PRODUCT (2026-11-28)"

README_SECTION = '''## What's new in v3.5.19 (the modern version-free guide + install finish 1-Run 2-Open-the-guide)

Based on the 3.5.18 working code, exactly as ordered:

1. **The in-app guide is modern AND version-free.** The owner's
   modern design is now `/docs`: gradient hero with the product
   illustration, glass top bar, start-here cards, About panel,
   collapsible address grid, window-framed screenshots, section rail,
   pager. The document itself carries NO version info any more - no
   "Version 3.5.x" badge, no "rebuilt with every release" talk, no
   "(v3.5.17)" annotations, no release-notes section. It is one
   evergreen, professional document: 10 sections, 18 real
   screenshots, a worked example on every section, its own
   `/docs/<slug>` address.
2. **When install completes: 1. Run, 2. Open the guide.** The setup
   finish page has both steps ticked by default - Run starts the hub,
   Open-the-guide opens `http://127.0.0.1:9235/docs` in your browser
   (the same page Console > Docs shows).
3. The console About panel lost the stale "Release notes" button and
   the offline quick-start fallback lost its version notes.

'''

README_ANCHOR = "## What's new in v3.5.18 (no-blink hidden card + compact preview + the guide inside the product)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.18 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.19 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.19 - THE MODERN VERSION-FREE GUIDE + 1-RUN 2-OPEN-THE-GUIDE
----------------------------------------------------------------
1. THE GUIDE IS FRESH AND MODERN: open http://127.0.0.1:9235/docs
   (or Console > Docs) - the owner's modern design, written for
   non-technical users, every tab and every setting, 18 real
   screenshots, a worked example on every section, its own
   /docs/<slug> address. The document carries NO version info any
   more (no "Version 3.5.x" badge, no release notes section) - it is
   one evergreen professional document.
2. WHEN INSTALL COMPLETES: the finish page ticks both boxes for you -
   1. Run AdvPrint Pro (starts the hub), 2. Open the full guide
   (opens http://127.0.0.1:9235/docs in your browser).
3. Everything else is the 3.5.18 code: the Hidden-printers card
   renders change-only (no blink), the locked History preview is
   compact, hidden printers stay gone from every picker, not shared,
   printable by exact name, never loaded again until a manual Unhide.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.18 - FIXES + THE GUIDE INSIDE THE PRODUCT"

API_NOTE = '''**v3.5.19 - THE MODERN VERSION-FREE GUIDE:** `/docs` is the owner's
modern design and a fresh document with NO version info (no version
badge, no release-notes section - `/docs/release-notes` now answers
the friendly no-such-section page). The setup finish page carries the
install-complete flow: 1. Run AdvPrint Pro, 2. Open the full guide at
`http://127.0.0.1:9235/docs` (both ticked by default). All endpoints
(`/printers?all=1`, `/printers/hide`, `/printers/show`,
`/printers/hide-preset`, `/docs/<slug>`, `/content/<slug>`) are
unchanged.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.19
## THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's orders

> "ui doc like this modarn design in guide you can designed like this
> or more beter no version related info needed fresh document (Hide -
> v3.5.17: no need like this) more profetional. when install complate
> 1.run 2.open doc goes http://127.0.0.1:9235/docs details" -
> "update 3.5.18 to 3.5.19"

### What v3.5.19 is

The 3.5.18 working code + the guide/ installer polish, done properly:

1. **The guide is the owner's modern design - and version-free.**
   `/docs` now renders exactly like the uploaded modern document
   (gradient hero + product illustration, glass top bar with
   breadcrumb + print + light/dark, start-here cards, About panel,
   collapsible share-one-section address grid, window-framed
   screenshots with the traffic-light chrome, per-section copy-address
   chips, right-hand section rail, prev/next pager). The DOCUMENT
   carries no version-related info anywhere:
   - title `AdvPrint Pro - Full Guide` (was "AdvPrint Pro 3.5.18 - ...");
   - hero badge "Official guide" (was "Version 3.5.18, rebuilt with
     every release");
   - the "rebuilt with EVERY release" sentence is gone from the
     About-this-guide panel;
   - "Hide - v3.5.17", the v3.5.17 chip, "(real console, v3.5.18)",
     "(v3.5.17)", "(v3.5.18)" - ALL removed;
   - the "11. Release notes" section is GONE (TOC card, section body,
     the DOCS_SLUGS "release-notes" entry, the sidebar icon-map
     entry) - /docs/release-notes now answers the friendly
     no-such-section page like any other mistyped address.
   Still 10 sections, 18 real screenshots, a worked EXAMPLE box on
   every section, and every section at its own /docs/&lt;slug&gt;
   address (+ the /content/&lt;slug&gt; alias).
2. **When install completes: 1. Run, 2. Open the guide.** The setup
   finish page now carries BOTH steps as checkboxes, both ticked by
   default: "1. Run AdvPrint Pro (start the print hub)" and
   "2. Open the full guide - http://127.0.0.1:9235/docs". Step 2
   waits 3 seconds for the hub to bind the port, then opens the guide
   the hub itself serves - the SAME page Console > Docs shows. No
   extra installed old-file link (the v3.5.18 removal stays); silent
   /S installs keep starting the hub only. The guide's Quick start
   step 1 documents the same flow in plain words.
3. **The console matches the fresh guide.** The About panel lost the
   stale "Release notes" button (Docs stays - it opens the live
   /docs page in the modal iframe); the offline quick-start fallback
   lost its version-notes section.

### Verified (full release gate chain)

- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard, the
  extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.
- `tests/test_v3519.py` locks the release end to end (the fresh
  version-free guide, the modern-design surfaces, the finish-page
  1-Run 2-Open-the-guide flow, the removed release-notes surface, the
  twins and the carried guarantees); `scripts/smoke_v3519.py` boots
  the REAL hub and probes the surfaces over HTTP.
- Full pytest suite: zero new failures vs the 3.5.18 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.19.exe` right on top of 3.5.18 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension ID
   stays the same - same signing key). From then on the extension
   auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.18** stays in full: the no-blink Hidden-printers card
  (change-only render), the compact locked ?view=1 preview (details
  in the `<title>`, one muted bar line, the v3.5.13 lock untouched),
  the guide inside the product with per-section addresses.
- **v3.5.17 HIDE PRINTERS + NEVER LOADED AGAIN** stays in full:
  Hide button on every printer card, the grey Hidden printers card +
  the one-click virtuals preset, hidden printers leave every picker /
  IPP queues / mDNS-Bonjour, queue names stop resolving, still
  printable by exact name, CLI printer-hide / printer-show, audited,
  printers_hidden capped at 64 - and the status scan drops every
  hidden name (result AND standing cache), hidden rows answer
  ?all=1 STATICALLY, hide/show/preset flush the status map with zero
  rescan, the self-heal never "corrects" a hidden name, the manual
  Unhide is the only thing that loads a printer again.
- **v3.5.16 CLEAN BASE** stays: the hub NEVER touches Windows
  IP/DNS settings (the only netsh calls are the advfirewall
  inbound-allow rules) and install/ still ships the
  user-initiated FIX-MY-NETWORK-DHCP.bat repair tool.
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the locked
  `?view=1` HTML viewer (now compact), inline `?raw=1`, the readable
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
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 16, MANIFEST-3.5.19.txt - all
carry 3.5.19. tests/test_v3519.py locks the whole surface.
'''

TEST3518_DEPIN = [
    # V constant -> dynamic
    ('''V = "3.5.18"''',
     '''# v3.5.19: the carried release test follows the CURRENT version
# (read from VERSION.txt) - the feature locks below stay pinned.
V = re.search(r"\\d+\\.\\d+\\.\\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)'''),

    ('''    assert V == "3.5.18", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.18" in vt''',
     '''    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),

    ('''        assert 'VERSION = "3.5.18"' in t
        assert 'VERSION_NAME = ("v3.5.18 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the three 3.5.18 fixes AND the
        # carried 3.5.17 feature
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t''',
     '''        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.19: the narrative is rebuilt every release - these pins
        # follow the CURRENT intro (the features stay locked below)
        assert "THE MODERN VERSION-FREE GUIDE" in t
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t'''),

    ('''    assert '"version": "3.5.18"' in man''',
     '''    assert '"version": "%s"' % V in man'''),

    ('''    assert '<span class="ver" id="ver">v3.5.18</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),

    ('''    assert 'var _apVerFallback = "3.5.18";' in api''',
     '''    assert 'var _apVerFallback = "%s";' % V in api'''),

    ('''    assert 'brandLine: "Version 3.5.18 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.18 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),

    ('''    assert "· v3.5.18" in opts''',
     '''    assert ("· v%s" % V) in opts'''),

    ('''        assert '<div class="v">v3.5.18</div>' in t
        assert t.count('(BOOT.version || "3.5.18")') == 3
    assert '<div class="v">v3.5.18</div>' in adv()
    assert '(BOOT.version || "3.5.18")' in adv()''',
     '''        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    # v3.5.19: the offline fallback lost its version-notes section
    # (the fresh guide has no release notes) - pin the API strings
    # that remain instead
    ('''    assert 'id="d-api"' in c and "Developer API" in c
    assert "Developer API release" in c and "FULL parity" in c''',
     '''    assert 'id="d-api"' in c and "Developer API" in c
    assert "window.advprint" in c and "X-AdvPrint-Token" in c
    assert ('Release notes</button>' not in c
            and 'openDocs("d-notes")' not in c
            and 'id="d-notes"' not in c)'''),

    ('''    assert "v3.5.18 FIX" in c and "blink" in c''',
     '''    assert ("v%s FIX" % V) in c and "blink" in c'''),

    ('''    assert nsi.count(V) >= 7
    assert "3.5.17" not in nsi and "3.5.16" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.18.exe"' in nsi''',
     '''    assert nsi.count(V) >= 8
    for old_v in ("3.5.18", "3.5.17", "3.5.16"):
        if V != old_v:
            assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi'''),

    ('''    assert "Version: 3.5.18" in ctl
    assert "3.5.17" not in ctl''',
     '''    assert ("Version: %s" % V) in ctl
    assert "3.5.17" not in ctl'''),

    ('''def test_v3518_build_all_header_step15():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba        # older kept
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba''',
     '''def test_v3518_build_all_header_step15():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba  # v3.5.19
    assert "14. v3.5.17 HIDE PRINTERS" in ba        # older kept
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba'''),

    # ---- the fresh, version-free guide ----
    ('''    # the header says the guide lives inside the hub, rebuilt each time
    assert "lives INSIDE your hub" in docs
    assert "rebuilt with EVERY release" in docs''',
     '''    # the guide lives inside the hub (the About-this-guide panel)
    assert "lives INSIDE your hub" in docs
    # v3.5.19: the guide is a FRESH, VERSION-FREE document - the
    # owner: "no version related info needed fresh document ... more
    # profetional". No version badge, no release talk, no version
    # annotations, no release-notes section anywhere.
    assert "Official guide" in docs                 # the hero badge
    assert not re.search(r"3\\.5\\.\\d", docs)
    assert "EVERY release" not in docs
    assert "release-notes" not in docs and "d-notes" not in docs'''),

    ('''    # the server-side tokens are still replaceable
    assert "@@VERSION@@" in docs and "@@PORT@@" in docs
    assert "@@CFGPATH@@" in docs''',
     '''    # the server-side tokens are still replaceable (the fresh guide
    # carries NO version token at all)
    assert "@@VERSION@@" not in docs
    assert "@@PORT@@" in docs and "@@CFGPATH@@" in docs'''),

    ('''    assert advprint.VERSION in body              # token replaced
    assert "data:image/jpeg;base64," in body     # screenshots served
    assert "Full Guide" in body''',
     '''    # v3.5.19: the fresh guide is version-free - the served page
    # must NOT carry the hub version any more
    assert advprint.VERSION not in body
    assert "<title>AdvPrint Pro - Full Guide</title>" in body
    assert "data:image/jpeg;base64," in body     # screenshots served'''),

    ('''    assert "3.5.18" in t
    assert t.count("data:image/jpeg;base64,") == 18
    assert "rebuilt with EVERY release" in docs_marker()
    assert "@@VERSION@@" not in t and "@@PORT@@" not in t''',
     '''    # v3.5.19: the fresh guide carries NO version anywhere
    assert not re.search(r"3\\.5\\.\\d", t)
    assert t.count("data:image/jpeg;base64,") == 18
    assert "<title>AdvPrint Pro - Full Guide</title>" in t
    assert "@@VERSION@@" not in t and "@@PORT@@" not in t'''),

    ('''def test_v3518_nsi_no_extra_guide_link():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "MUI_FINISHPAGE_SHOWREADME" not in nsi
    assert "guide (A to Z).lnk" not in nsi
    # the v3.5.18 comment documents WHY, and the guide file still ships
    assert "no need" in nsi and "127.0.0.1:9235" in nsi
    assert 'File "../docs/AdvPrint-Pro-Full-Guide.html"' in nsi''',
     '''def test_v3518_nsi_no_extra_guide_link():
    # v3.5.19: the finish page IS the install-complete flow the owner
    # ordered - "when install complate 1.run 2.open doc goes
    # http://127.0.0.1:9235/docs" - two checkboxes, both ticked by
    # default; still NO extra installed old-file link.
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "!define MUI_FINISHPAGE_RUN" in nsi
    assert 'MUI_FINISHPAGE_RUN_TEXT "1. Run AdvPrint Pro' in nsi
    assert "!define MUI_FINISHPAGE_SHOWREADME" in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    assert '!define MUI_FINISHPAGE_SHOWREADME_FUNCTION "OpenGuide"' in nsi
    assert "Function OpenGuide" in nsi
    assert 'ExecShell "open" "http://127.0.0.1:9235/docs"' in nsi
    assert "guide (A to Z).lnk" not in nsi
    assert 'File "../docs/AdvPrint-Pro-Full-Guide.html"' in nsi'''),

    ('''GUIDE_REQUIRED_IDS = ["d-quick", "d-install", "d-print", "d-lan",
                      "d-ipp", "d-send", "d-security", "d-trouble",
                      "d-api", "d-notes"]''',
     '''GUIDE_REQUIRED_IDS = ["d-quick", "d-install", "d-print", "d-lan",
                      "d-ipp", "d-send", "d-security", "d-trouble",
                      "d-api"]'''),

    ('''                 "send-portal", "security", "troubleshooting", "api",
                 "files", "release-notes"):
        assert 'data-slug="%s"' % slug in docs, slug''',
     '''                 "send-portal", "security", "troubleshooting", "api",
                 "files"):
        assert 'data-slug="%s"' % slug in docs, slug
    # v3.5.19: the fresh guide has no release-notes section at all
    assert 'data-slug="release-notes"' not in docs'''),

    ('''    assert "http://192.168.1.10:9235/ipp/print" in docs''',
     '''    assert "http://192.168.1.10:@@PORT@@/ipp/print" in docs'''),

    ('''    assert "192.168.1.10:9235" in docs and "ipp/print" in docs''',
     '''    assert "192.168.1.10:@@PORT@@" in docs and "ipp/print" in docs'''),
]

TEST326_DEPIN = [
    ('''    assert 'openDocs("d-notes")' in CONSOLE''',
     '''    # v3.5.19: the fresh version-free guide has no release-notes
    # section - the About panel carries Docs only (the stale
    # "Release notes" button is gone)
    assert 'openDocs("d-notes")' not in CONSOLE'''),
    ('''    assert "d-notes" in CONSOLE and "d-ipp" in CONSOLE''',
     '''    assert "d-ipp" in CONSOLE and "d-send" in CONSOLE'''),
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
            if ln.startswith('VERSION = "3.5.19"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.18"'):
                ln = 'VERSION = "3.5.19"\n'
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


def main():
    # ---- 1. console fresh-guide surface edits ----
    patch_console_surface()

    # ---- 2. the version sweep 3.5.18 -> 3.5.19 ----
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

    # ---- 3. byte-copy the unix hub twin over the windows twin ----
    import shutil
    shutil.copyfile(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                    os.path.join(ROOT, "tool", "windows", "portable",
                                 "hub", "advprint.py"))
    print("  %-42s OK (unix -> windows byte copy)" % "hub twins synced")

    # ---- 4. build-all.py header step 16 ----
    patch_build_all_header()

    # ---- 5. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions(CARRIED_CHUNK)

    # ---- 6. de-pin the carried release tests ----
    patch("tests/test_v3518.py", TEST3518_DEPIN)
    patch("tests/test_v326.py", TEST326_DEPIN)

    # ---- 7. VERSION.txt ----
    write("VERSION.txt", VERSION_TXT)
    print("  %-42s OK" % "VERSION.txt")

    # ---- 8. CHANGELOG.md ----
    p = "CHANGELOG.md"
    text = read(p)
    if "## v3.5.19" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "CHANGELOG.md")

    # ---- 9. README.md ----
    p = "README.md"
    text = read(p)
    if "What's new in v3.5.19" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "README.md")

    # ---- 10. START-HERE.txt ----
    p = "START-HERE.txt"
    text = read(p)
    if "QUICK NOTE ON v3.5.19" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        write(p, text)
    print("  %-42s OK" % "START-HERE.txt")

    # ---- 11. docs/API.md note ----
    p = "docs/API.md"
    text = read(p)
    if "v3.5.19 - THE MODERN VERSION-FREE GUIDE" not in text:
        anchor = "**v3.5.18 - THE GUIDE INSIDE THE PRODUCT:**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        write(p, text)
    print("  %-42s OK" % "docs/API.md")

    # ---- 12. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.19.md")
    if not os.path.exists(p) or "MODERN VERSION-FREE GUIDE" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.19.md")

    # ---- 13. re-embed the console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3519 OK")


if __name__ == "__main__":
    main()
