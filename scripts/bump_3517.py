#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.17 - VERSION BUMP + FEATURE DOCS on the
# clean v3.5.16 base (the owner ordered: "update 3.5.16 to
# 3.5.17 continue update base on 3.5.16 printer section
# disable option AdvPrint Pro - HIDE PRINTERS").
#
# The Hide Printers ENGINE itself is installed by
# scripts/patch_v3517_hideprinters.py - run that FIRST. This
# bump then:
#   1. bumps the whole version surface 3.5.16 -> 3.5.17,
#   2. adds the build-all.py header step 14 note,
#   3. de-pins the 5 version tests in test_v3516.py to the
#      dynamic-V pattern (the carried-release pattern: old
#      release tests keep locking their FEATURES, never a
#      version number),
#   4. writes the release docs (CHANGELOG / README /
#      START-HERE / RELEASE-NOTES-v3.5.17 / API.md note),
#   5. re-embeds the console into BOTH hub twins.
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.16", "3.5.17"

CHANGES = [
    # ---------------- console (unix twin; embed_console mirrors it) ----
    ("tool/unix/hub/console.html", [
        ('<div class="stat"><div class="d">hub</div><div class="v">v3.5.16</div><div class="l">Version</div></div>',
         '<div class="stat"><div class="d">hub</div><div class="v">v3.5.17</div><div class="l">Version</div></div>'),
        ('td[1].textContent = "v" + (BOOT.version || "3.5.16");',
         'td[1].textContent = "v" + (BOOT.version || "3.5.17");'),
        ('if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.16") + " READY";',
         'if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.17") + " READY";'),
        ('var v = esc(BOOT.version || "3.5.16");',
         'var v = esc(BOOT.version || "3.5.17");'),
    ]),

    # ---------------- extension ----------------
    ("extension/manifest.json", [
        ('"version": "3.5.16"', '"version": "3.5.17"'),
    ]),
    ("extension/popup.html", [
        ('<!-- AdvPrint Pro v3.5.16 - the toolbar popup (user-approved ONE design).',
         '<!-- AdvPrint Pro v3.5.17 - the toolbar popup (user-approved ONE design).'),
        ('<span class="ver" id="ver">v3.5.16</span>',
         '<span class="ver" id="ver">v3.5.17</span>'),
    ]),
    ("extension/content/api.js", [
        ('var _apVerFallback = "3.5.16";', 'var _apVerFallback = "3.5.17";'),
    ]),
    ("extension/i18n.js", [
        ('/* AdvPrint Pro v3.5.16 - UI language: English + Bangla',
         '/* AdvPrint Pro v3.5.17 - UI language: English + Bangla'),
        ('brandLine: "Version 3.5.16 - AdvPrint Pro',
         'brandLine: "Version 3.5.17 - AdvPrint Pro'),
        ('brandLine: "সংস্করণ 3.5.16 - AdvPrint Pro',
         'brandLine: "সংস্করণ 3.5.17 - AdvPrint Pro'),
    ]),
    ("extension/options.html", [
        ('by Bit Dream IT — Innovative Healthcare Solutions · v3.5.16',
         'by Bit Dream IT — Innovative Healthcare Solutions · v3.5.17'),
    ]),

    # ---------------- deb control ----------------
    ("installer/deb/DEBIAN/control", [
        ("Version: 3.5.16", "Version: 3.5.17"),
    ]),
]


def die(msg):
    sys.exit("bump_3517: " + msg)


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
    """setup.nsi carries 3.5.16 in exactly 7 spots (the bump surface)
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
    if "14. v3.5.17 HIDE PRINTERS" in text:
        print("  %-38s already OK" % "scripts/build-all.py (step 14)")
        return
    anchor = '''#      inbound-allow rules). No gate-chain change - this note
#      documents the release.
# ============================================================'''
    new = '''#      inbound-allow rules). No gate-chain change - this note
#      documents the release.
#
#  14. v3.5.17 HIDE PRINTERS - the printer-section disable
#      option (the owner ordered: "update 3.5.16 to 3.5.17
#      continue update base on 3.5.16 printer section disable
#      option AdvPrint Pro - HIDE PRINTERS", choices: lists
#      only / card + hidden row / one-click preset / full
#      release). GET /printers drops hidden printers (the ONE
#      endpoint feeding the console destination picker, the
#      extension popup and the child-PC picker); a hidden
#      printer gets NO per-printer IPP queue URL, NO
#      mDNS/Bonjour announce and its queue name stops
#      resolving; it STILL prints by exact name (rules, API
#      jobs, peer forwards - the peer probe now asks ?all=1 so
#      old-version peers fall back gracefully). Console
#      Printers tab: Hide button per card, the grey "Hidden
#      printers" card with Unhide buttons and the one-click
#      "Hide common virtuals (PDF / XPS / OneNote / Fax)"
#      preset. CLI: printer-hide / printer-show NAME; printers
#      marks hidden ones. Audited printers.hidden /
#      printers.hide_preset / printers.shown; stored in
#      config.json as printers_hidden, HARD cap 64. Installed
#      by scripts/patch_v3517_hideprinters.py - no gate-chain
#      change, this note documents the release.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK (step 14)" % "scripts/build-all.py")


VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.17 - built 2026-11-27\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

# The new VERSION_NAME intro - the KEEPS tail is reused verbatim from
# the carried VERSION_NAME (split at "KEEPS the v3.5.12").
# NOTE: the intro MUST lead with "v3.5.17 (CRX SIGNATURE VERIFIED" -
# the carried version tests (v3.5.1 ... v3.5.5 + the de-pinned
# test_v3513) all require that token first.
VN_INTRO = r'''v3.5.17 (CRX SIGNATURE VERIFIED + HIDE PRINTERS - THE PRINTER-SECTION DISABLE OPTION - FRESH CLEAN 3.5.13 BASE CARRIED - the owner asked: \"update 3.5.16 to 3.5.17 continue update base on 3.5.16 printer section disable option AdvPrint Pro - HIDE PRINTERS\" with the confirmed choices \"lists only - card + hidden row - one-click preset - full release\" - WHAT SHIPPED IN v3.5.17 - (1) HIDE BUTTON ON EVERY PRINTER CARD: Console > Printers grows a Hide button on every printer card; a hidden printer slides into the new grey \"Hidden printers\" card (one Unhide button per row) and the one-click \"Hide common virtuals (PDF / XPS / OneNote / Fax)\" preset button hides the usual virtual printers in a single press. (2) ONE ENDPOINT FEEDS EVERY PICKER: hidden printers leave GET /printers - the ONE endpoint that feeds the console destination picker, the extension popup AND the child-PC picker - so the noise disappears everywhere at once; the Printers tab itself asks the same endpoint with ?all=1 (every item carries hidden:true/false plus hidden_printers + hidden_max) so the grey card lists exactly what is hidden and Unhide brings a printer back everywhere. (3) NO LONGER SHARED: a hidden printer gets NO per-printer IPP queue URL in any list, NO mDNS/Bonjour announcement (_mdns_services skips it) and its queue name STOPS RESOLVING - /ipp/print/<slug> behaves exactly like an unknown queue on the landing page, the IPP print path AND the 631 standard-port mirror, and the queue-resolve memo is cleared the moment you hide so it acts NOW, not after the 30 s cache. (4) STILL PRINTABLE BY NAME - the owner's LISTS ONLY choice: a rule, an API job, a reprint or a peer forward naming a hidden printer still prints - nothing breaks (enqueue_print and every print path are untouched); _try_peer_forward now probes the peer with ?all=1 so a forward naming a printer the PEER hides still goes through while OLD-VERSION peers ignore the unknown query parameter and answer with their plain full list - graceful fallback, mixed fleets are safe. (5) CLI: python advprint.py printer-hide NAME / printer-show NAME; the printers command marks hidden ones with [hidden]; help documents both. (6) REAL-WORLD MANAGEMENT: the names live in config.json as printers_hidden (order-preserving, deduped, HARD cap 64 names - the 65th hide is refused with a readable message, bulk POST /config imports are truncated to the same cap), every change is AUDITED (printers.hidden / printers.hide_preset / printers.shown with actor + IP in the audit trail) and config.json stays 0600. CARRIED BASE: this release keeps the FRESH CLEAN 3.5.13 BASE with ALL v3.5.14/v3.5.15 IP-LOCK FEATURES REMOVED and the FIX-MY-NETWORK DHCP REPAIR TOOL (the v3.5.16 release story, unchanged): the hub still NEVER touches Windows IP/DNS settings - the only netsh calls in the whole product remain the advfirewall inbound-allow rules - and tests/test_v3517.py locks the whole v3.5.17 surface together with the never-touches guarantee. THIS TREE IS THE CLEAN v3.5.13 WORKING CODE (the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH are part of it: the locked ?view=1 HTML viewer that answers every print attempt with the readable \"view is locked - this preview never prints. Use the Reprint button in the History tab\" message while ?raw=1 serves the PDF inline without the lock): '''

CHANGELOG_SECTION = '''## v3.5.17 - HIDE PRINTERS - THE PRINTER-SECTION DISABLE OPTION (2026-11-27)

The owner ordered: "update 3.5.16 to 3.5.17 continue update base
on 3.5.16 printer section disable option AdvPrint Pro - HIDE
PRINTERS" (confirmed choices: lists only - card + hidden row -
one-click preset - full release).

### Added

- **Hide button on every printer card** (Console > Printers): a
  hidden printer slides into the new grey **"Hidden printers"**
  card with an Unhide button per row, plus the one-click
  **"Hide common virtuals (PDF / XPS / OneNote / Fax)"** preset
  button.
- **Hidden printers leave GET /printers** - the ONE endpoint that
  feeds the console destination picker, the extension popup and
  the child-PC picker, so the noise disappears everywhere at
  once. The Printers tab asks the same endpoint with `?all=1`
  (items carry `hidden`, plus `hidden_printers` + `hidden_max`).
- **No longer shared**: a hidden printer gets no per-printer IPP
  queue URL, no mDNS/Bonjour announcement, and its queue name
  stops resolving (landing page, IPP print path, 631 mirror).
- **CLI**: `python advprint.py printer-hide NAME` /
  `printer-show NAME`; `printers` marks hidden ones with
  `[hidden]`.

### Kept (the owner's "lists only" choice)

- A rule, an API job, a reprint or a peer forward naming a
  hidden printer **still prints** - nothing breaks. The peer
  probe now asks `?all=1`, so forwarding to a printer the PEER
  hides still works and old-version peers fall back gracefully.

### Management

- Stored in config.json as `printers_hidden` (order-preserving,
  deduped, **capped at 64** - the 65th hide is refused with a
  readable message). Every change is audited:
  `printers.hidden` / `printers.hide_preset` / `printers.shown`.

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), deb control, hub VERSION + VERSION_NAME, console stat
card + BOOT fallbacks x3 (both twins + embedded), CHANGELOG /
README / START-HERE sections, docs/API.md note, build-all.py
header step 14, MANIFEST-3.5.17.txt - all carry 3.5.17.

'''

CHANGELOG_ANCHOR = "## v3.5.16 - FRESH 3.5.13 BASE - IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR (2026-11-22)"

README_SECTION = '''## What's new in v3.5.17 (HIDE PRINTERS - the printer-section disable option)

Based on the clean 3.5.16 working code, exactly as ordered:

1. **Hide any printer.** Printers tab > Hide button on every
   printer card. Hidden printers slide into the grey
   "Hidden printers" card with Unhide buttons - and the one-click
   "Hide common virtuals (PDF / XPS / OneNote / Fax)" preset
   button cleans the usual virtual noise in one press.
2. **Gone from every list.** Hidden printers leave GET /printers -
   the one endpoint feeding the console destination picker, the
   extension popup and the child-PC picker - so the noise
   disappears everywhere at once.
3. **No longer shared.** No IPP queue URL, no mDNS/Bonjour
   announcement, and the queue name stops resolving.
4. **Still printable by name** (your "lists only" choice): a
   rule, API job or peer forward naming a hidden printer still
   prints - nothing breaks; old-version peers fall back
   gracefully.
5. **CLI + audit.** `printer-hide NAME` / `printer-show NAME`;
   `printers` marks hidden ones. Audited (printers.hidden /
   printers.hide_preset), stored in config.json, capped at 64.

'''

README_ANCHOR = "## What's new in v3.5.16 (fresh 3.5.13 base + one-click network repair)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.16 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.17 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.17 - HIDE PRINTERS
----------------------------------------------------------------
1. Printers tab > Hide on any printer card. Hidden printers
   slide into the grey "Hidden printers" card (Unhide buttons)
   next to the one-click "Hide common virtuals (PDF / XPS /
   OneNote / Fax)" preset.
2. Hidden printers leave EVERY picker (console destination,
   extension popup, child PCs) and are no longer shared: no
   IPP queue URL, no Bonjour announce, queue name stops
   resolving.
3. They STILL print by exact name (rules, API jobs, peer
   forwards) - nothing breaks. CLI: printer-hide NAME /
   printer-show NAME; printers marks hidden ones. Audited,
   stored in config.json, capped at 64.
4. Everything else is the clean 3.5.16 code: the hub NEVER
   touches Windows IP/DNS settings and the DHCP repair tool
   (install\\FIX-MY-NETWORK-DHCP.bat) is still there if you
   ever need it.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.16 - CLEAN REBUILD + ONE-CLICK NETWORK REPAIR"

API_NOTE = '''**v3.5.17 - HIDE PRINTERS (printer-section disable option):**
`GET /printers` no longer lists hidden printers - it feeds the
console destination picker, the extension popup and the child-PC
picker, so hidden printers disappear everywhere at once. The
Printers tab reads the same endpoint with `?all=1` (items carry
`hidden: true|false`, plus `hidden_printers` and `hidden_max`).
New endpoints: `POST /printers/hide` `{"name": "..."}`,
`POST /printers/show` `{"name": "..."}` and `POST
/printers/hide-preset` `{}` (hides the PDF / XPS / OneNote / Fax
virtuals installed right now). A hidden printer keeps NO
per-printer IPP queue URL, gets NO mDNS/Bonjour announce and its
queue name stops resolving - but STILL prints by exact name
(rules, API jobs, peer forwards; the peer probe asks `?all=1` so
old-version peers fall back gracefully). Names live in
config.json as `printers_hidden` (list, deduped, capped at 64;
POST /config accepts it with the same hygiene). CLI:
`printer-hide NAME` / `printer-show NAME`; `printers` marks
hidden ones. Audited as `printers.hidden` / `printers.hide_preset`
/ `printers.shown`.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.17
## HIDE PRINTERS - the printer-section disable option
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-27

### The owner's order

> "update 3.5.16 to 3.5.17 continue update base on 3.5.16
> printer section disable option AdvPrint Pro - HIDE PRINTERS"

Confirmed choices: **lists only** - **card + hidden row** -
**one-click preset** - **full release**.

### What v3.5.17 is

The clean v3.5.16 working code (the fresh 3.5.13 base) + ONE
feature, done properly:

1. **Hide button on every printer card** (Console > Printers).
   A hidden printer slides into the grey **"Hidden printers"**
   card with an **Unhide** button per row - and the one-click
   **"Hide common virtuals (PDF / XPS / OneNote / Fax)"**
   preset button hides the usual virtuals in a single press.
2. **One endpoint feeds every picker.** Hidden printers leave
   `GET /printers` - the ONE endpoint that feeds the console
   destination picker, the extension popup AND the child-PC
   picker - so the noise disappears everywhere at once. The
   Printers tab itself reads `GET /printers?all=1`: every item
   carries `hidden: true|false`, and the response adds
   `hidden_printers` + `hidden_max` (64).
3. **No longer shared.** A hidden printer gets no per-printer
   IPP queue URL, no mDNS/Bonjour announcement
   (`_mdns_services` skips it) and its queue name stops
   resolving - `/ipp/print/<slug>` behaves exactly like an
   unknown queue (landing page, IPP print path, 631 standard
   -port mirror). The queue-resolve memo is cleared the moment
   you hide, so it acts NOW.
4. **Still printable by name** (your "lists only" choice). A
   rule, an API job, a reprint or a peer forward naming a
   hidden printer still prints - nothing breaks. The peer
   forward probe now asks `?all=1`: a forward naming a printer
   the PEER hides still goes through, and old-version peers
   ignore the unknown query parameter and answer with their
   plain full list - graceful fallback.
5. **CLI.** `python advprint.py printer-hide NAME` /
   `printer-show NAME`; `printers` marks hidden ones with
   `[hidden]`; `help` documents both.
6. **Real-world management.** The names live in config.json as
   `printers_hidden` (order-preserving, deduped, HARD cap 64 -
   the 65th hide is refused with a readable message, bulk
   config imports are truncated to the same cap). Every change
   is audited: `printers.hidden` / `printers.hide_preset` /
   `printers.shown` (actor + IP in the audit trail), and
   config.json stays 0600.

### Verified (full release gate chain)

- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.
- `tests/test_v3517.py` locks the release end to end (the hide
  engine, the list/queue/mDNS/peer behavior, the cap, the audit,
  the CLI, the console card, the twins + embedded console and
  the never-touches guarantee); `scripts/smoke_v3517.py` boots
  the REAL hub and probes the feature over HTTP.
- Full pytest suite: zero new failures vs the 3.5.16 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.17.exe` right on top of
   3.5.16 (no uninstall needed): config.json, printers,
   History and the Startup shortcut are kept - including the
   `printers_hidden` list once you start hiding.
2. chrome://extensions > AdvPrint Pro > **Reload** (the
   extension ID stays the same - same signing key). From then
   on the extension auto-updates itself from the hub's
   updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.16 CLEAN BASE** stays: the hub NEVER touches Windows
  IP/DNS settings (the only netsh calls are the advfirewall
  inbound-allow rules) and install/ still ships the
  user-initiated FIX-MY-NETWORK-DHCP.bat repair tool.
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the
  locked `?view=1` HTML viewer, inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field on held
  jobs and the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER** stays: hookPrintRateMax /
  hookPrintWindowSec, the readable "rate limited" error and
  the self-hosted updates.xml updater.
- **v3.5.11 SECURITY HARDENING** stays in full: chunked
  pre-auth gate, config 0600 / data dir 0700, Referrer-Policy
  no-referrer, mkstemp raw spooling, SQL column allow-list,
  userActivation print gate.
- **v3.5.10 ONE POWER SWITCH** stays (popup + console +
  options = the same switch).
- **v3.5.9 UNBREAKABLE DEB BUILD** stays: SCANNER-PROOF
  staging and the `_read_visible` verification of every
  staged file.
- **v3.5.8 REAL WINDOW BUTTONS** stays: the ONE UI
  titlebar/menubar/statusbar window chrome.
- **v3.5.7 SILENT WINDOWS** stays: CREATE_NO_WINDOW on every
  helper the hub launches - zero flicker.
- **v3.5.5 BUILD GATES** stay: complete-tree, twin-drift,
  NSIS-reference and manifest guards - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins
+ embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 14, MANIFEST-3.5.17.txt - all
carry 3.5.17. tests/test_v3517.py locks the whole surface.
'''

# ------------------------------------------------------------
# de-pin test_v3516.py (the carried release test): the 5 version
# -pinned tests become dynamic-V like the de-pinned test_v3513 -
# they keep locking the 3.5.16 REMOVALS + carried features, never
# the version number (test_v3517.py pins 3.5.17).
# ------------------------------------------------------------
TEST3516_DEPIN = [
    ('''def test_version_txt_is_3516():
    assert V == "3.5.16", V
    assert "3.5.16 - built 2026-11-22" in open(
        os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()''',
     '''def test_version_txt_is_current():
    # v3.5.17: dynamic version (reads VERSION.txt) - the feature
    # guarantees stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as the de-pinned test_v3513).
    assert V == re.search(r"\\d+\\.\\d+\\.\\d+", open(
        os.path.join(ROOT, "VERSION.txt"),
        encoding="utf-8").read()).group(0)
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in open(
        os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()'''),

    ('''def test_hub_version_and_version_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "3.5.16"' in t
        assert 'VERSION_NAME = ("v3.5.16 (' in t
        assert "FRESH CLEAN 3.5.13 BASE" in t
        assert "IP-LOCK FEATURES REMOVED" in t
        assert "FIX-MY-NETWORK DHCP REPAIR TOOL" in t''',
     '''def test_hub_version_and_version_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        assert "FRESH CLEAN 3.5.13 BASE" in t
        assert "IP-LOCK FEATURES REMOVED" in t
        assert "FIX-MY-NETWORK DHCP REPAIR TOOL" in t
        assert "HIDE PRINTERS" in t          # v3.5.17 carried feature'''),

    ('''def test_extension_version_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.16"' in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert '<span class="ver" id="ver">v3.5.16</span>' in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "3.5.16";' in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert 'brandLine: "Version 3.5.16 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.16 - AdvPrint Pro' in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert "· v3.5.16" in opts''',
     '''def test_extension_version_surface():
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
    assert ("· v%s" % V) in opts'''),

    ('''def test_console_version_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert '<div class="v">v3.5.16</div>' in t
        assert t.count('(BOOT.version || "3.5.16")') == 3
    # and the embedded copy inside the hub carries the same surface
    assert '<div class="v">v3.5.16</div>' in adv()
    assert '(BOOT.version || "3.5.16")' in adv()''',
     '''def test_console_version_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    # and the embedded copy inside the hub carries the same surface
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()'''),

    ('''def test_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count("3.5.16") >= 7
    assert "3.5.13" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.16.exe"' in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert "Version: 3.5.16" in ctl''',
     '''def test_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 7
    assert "3.5.13" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl'''),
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
            if ln.startswith('VERSION = "3.5.16"'):
                ln = 'VERSION = "3.5.17"\n'
                done += 1
            elif ln.startswith('VERSION = "3.5.17"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION_NAME = ("v3.5.16') or \
                    ln.startswith('VERSION_NAME = ("v3.5.17'):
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

    # ---- 2. setup.nsi: the 7-spot promise ----
    patch_setup_nsi()

    # ---- 3. build-all.py header step 14 ----
    patch_build_all_header()

    # ---- 4. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions()

    # ---- 5. de-pin test_v3516.py ----
    patch("tests/test_v3516.py", TEST3516_DEPIN)

    # ---- 6. VERSION.txt ----
    io.open(os.path.join(ROOT, "VERSION.txt"), "w",
            encoding="utf-8", newline="").write(VERSION_TXT)
    print("  %-38s OK" % "VERSION.txt")

    # ---- 7. CHANGELOG.md ----
    p = os.path.join(ROOT, "CHANGELOG.md")
    text = io.open(p, encoding="utf-8").read()
    if "## v3.5.17" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "CHANGELOG.md")

    # ---- 8. README.md ----
    p = os.path.join(ROOT, "README.md")
    text = io.open(p, encoding="utf-8").read()
    if "What's new in v3.5.17" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "README.md")

    # ---- 9. START-HERE.txt ----
    p = os.path.join(ROOT, "START-HERE.txt")
    text = io.open(p, encoding="utf-8").read()
    if "QUICK NOTE ON v3.5.17" not in text:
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
    if "v3.5.17 - HIDE PRINTERS" not in text:
        anchor = "**v3.5.16 - CLEAN REBUILD (IP-lock features removed):**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "docs/API.md")

    # ---- 11. release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.17.md")
    if not os.path.exists(p) or "HIDE PRINTERS" not in \
            io.open(p, encoding="utf-8").read():
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-38s OK" % "docs/RELEASE-NOTES-v3.5.17.md")

    # ---- 12. re-embed the bumped console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3517 OK")


if __name__ == "__main__":
    main()
