#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.13 - VERSION BUMP + FEATURE DOCS (everything
# outside the hub/console twins, which patch_3513_hub.py and
# patch_3513_console.py own).
#
# Bump surface (every spot the v3.5.12 release bumped, per the
# 27-point verification): VERSION.txt, manifest.json, popup.html
# (comment + ver span), api.js _apVerFallback, i18n.js (header +
# en + bn brandLine), options.html bar, setup.nsi (7 spots),
# CHANGELOG / README / START-HERE new-release sections,
# docs/RELEASE-NOTES-v3.5.13.md (new), docs/API.md (/jobs/{id}/file
# view lock + raw mode), build-all.py header note (step 12).
# Historical feature tags (v3.5.12 power-panel rows, managed.json
# key descriptions, background.js comments, RELEASE-NOTES-v3.5.12)
# stay untouched - they name the version that INTRODUCED the thing.
# test_v3512.py is de-pinned the same way test_v3511.py was.
# ============================================================
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.12", "3.5.13"

CHANGES = [
    # ---------------- VERSION.txt ----------------
    ("VERSION.txt", None),  # rewritten wholesale below

    # ---------------- extension ----------------
    ("extension/manifest.json", [
        ('"version": "3.5.12"', '"version": "3.5.13"'),
    ]),
    ("extension/popup.html", [
        ('<!-- AdvPrint Pro v3.5.12 - the toolbar popup (user-approved ONE design).',
         '<!-- AdvPrint Pro v3.5.13 - the toolbar popup (user-approved ONE design).'),
        ('<span class="ver" id="ver">v3.5.12</span>',
         '<span class="ver" id="ver">v3.5.13</span>'),
    ]),
    ("extension/content/api.js", [
        ('var _apVerFallback = "3.5.12";', 'var _apVerFallback = "3.5.13";'),
    ]),
    ("extension/i18n.js", [
        ('/* AdvPrint Pro v3.5.12 - UI language: English + Bangla',
         '/* AdvPrint Pro v3.5.13 - UI language: English + Bangla'),
        ('brandLine: "Version 3.5.12 - AdvPrint Pro',
         'brandLine: "Version 3.5.13 - AdvPrint Pro'),
        ('brandLine: "সংস্করণ 3.5.12 - AdvPrint Pro',
         'brandLine: "সংস্করণ 3.5.13 - AdvPrint Pro'),
    ]),
    ("extension/options.html", [
        ('by Bit Dream IT — Innovative Healthcare Solutions · v3.5.12',
         'by Bit Dream IT — Innovative Healthcare Solutions · v3.5.13'),
    ]),

    # ---------------- installer ----------------
    ("installer/setup.nsi", [
        ("3.5.12", "3.5.13"),  # all 7 spots are bump surface
    ]),
    ("installer/deb/DEBIAN/control", [
        ("Version: 3.5.12", "Version: 3.5.13"),
    ]),

    # ---------------- build-all.py header note ----------------
    ("scripts/build-all.py", [
        ('''#      true). See RELEASE-NOTES-v3.5.12.md. No gate-chain change -
#      this note documents the release.
# ============================================================''',
         '''#      true). See RELEASE-NOTES-v3.5.12.md. No gate-chain change -
#      this note documents the release.
#
#  12. v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH (the owner's
#      asks). GET /jobs/<id>/file?view=1 serves a LOCKED HTML viewer
#      page that can never print by itself (window.print overridden,
#      Ctrl+P / Cmd+P intercepted, PDF kept away from external
#      viewers that honour an embedded OpenAction print command);
#      ?raw=1 serves the original PDF inline without the lock; the
#      default stays a download. The History tab gains a Refresh
#      button (one-click re-fetch, date-filter aware). No
#      gate-chain change - this note documents the release.
# ============================================================'''),
    ]),

    # ---------------- docs ----------------
    ("docs/API.md", [
        ('| `GET /jobs/{id}/file` | Download the original PDF of a job |',
         '| `GET /jobs/{id}/file` | Download the original PDF of a job. '
         '**v3.5.13:** `?view=1` opens a LOCKED HTML preview that never '
         'prints (window.print overridden, Ctrl+P / Cmd+P intercepted, '
         'PDF embedded - external PDF handlers are never invoked); '
         '`?raw=1` serves the original PDF inline without the lock; no '
         'parameter = attachment download |'),
    ]),

    # ---------------- test de-pin (test_v3511 pattern) ----------------
    ("tests/test_v3512.py", [
        ('''    assert V == "3.5.12"
    assert advprint.VERSION == V
    assert advprint.VERSION_NAME.startswith("v%s (CRX SIGNATURE VERIFIED" % V)''',
         '''    # v3.5.13: dynamic version (reads VERSION.txt) - the release
    # notes strings stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as test_v3511 / test_v353 / test_v359).
    assert advprint.VERSION == V
    assert advprint.VERSION_NAME.startswith("v%s (" % V)'''),
    ]),
]

VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.13 - built 2026-11-22\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

README_SECTION = '''## What's new in v3.5.13 (history view lock + history refresh)

1. **History "View" is now a LOCKED preview - it never prints.** A
   stored PDF can carry an embedded print command that external PDF
   viewers fire the moment the file opens, so previewing a history
   row could feed paper to the printer by itself. `/jobs/<id>/file?view=1`
   now serves a locked HTML viewer page: the PDF is embedded, the
   page overrides `window.print()`, intercepts **Ctrl+P / Cmd+P**, and
   the banner shows the job details plus the message that this page
   never prints. The **Reprint** button in the History tab stays the
   one deliberate way to print again.
2. **`?raw=1`** serves the original PDF inline without the lock (the
   viewer's `<embed>` uses it; call it yourself when you really want
   the classic browser PDF view). The default stays a download.
3. **History Refresh button.** Console > History gains a Refresh
   button next to *Clear dates* - one click re-fetches the list now
   instead of waiting for the 3 s poll (date-filter aware).

'''

README_ANCHOR = "## What's new in v3.5.12 (rate-limit control + auto-update by default)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.12 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.13 - START HERE"
START_SECTION = '''QUICK NOTE ON v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH
-----------------------------------------------------------
1. The History tab "View" button is a LOCKED preview now: the page
   embeds the PDF but can never print by itself (window.print is
   overridden and Ctrl+P / Cmd+P are intercepted). To print again,
   use the Reprint button in the History tab - viewing never feeds
   paper. Need the raw browser PDF view? /jobs/<id>/file?raw=1.
2. New Refresh button in the History tab (next to Clear dates):
   one click re-fetches the history instead of waiting for the 3 s
   poll.

'''
START_ANCHOR = "QUICK NOTE ON v3.5.12 - RATE-LIMIT CONTROL + AUTO-UPDATE BY DEFAULT"

CHANGELOG_SECTION = '''## v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH (2026-11-22)

The two v3.5.13 changes the owner asked for ("Fix History view button
to view this history it print auto it need lock - this history
already has option reprint" / "history refresh button also add"):

### Added

- **HISTORY VIEW LOCK**: `GET /jobs/<id>/file?view=1` (the History tab
  "View" button) no longer serves the raw PDF inline. It now serves a
  locked HTML viewer page that embeds the stored PDF and can never
  print by itself: `window.print()` is overridden, Ctrl+P / Cmd+P is
  intercepted, `beforeprint` is flagged, and every print attempt
  answers with the readable message "view is locked - this preview
  never prints. Use the Reprint button in the History tab". The page
  is `text/html`, so the browser never hands the file to an external
  PDF viewer - the reported failure mode (a PDF's embedded OpenAction
  print command firing the moment the file opens) is structurally
  gone. The banner shows job #, title, printer, status and time.
  Reprint (in the History tab since v2.7.0) stays the one deliberate
  way to print again.
- **`?raw=1`**: serves the original PDF inline WITHOUT the lock - the
  locked viewer's `<embed>` uses it, and a user who deliberately
  wants the classic browser PDF view can call it. The default
  (no parameter) response stays an attachment download.
- **HISTORY REFRESH BUTTON**: the History tab gains a Refresh button
  next to "Clear dates" - one click re-fetches the list now instead
  of waiting for the 3 s poll; with a From/To date filter active it
  re-runs the server-side date query.

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), hub VERSION + VERSION_NAME ("v3.5.13 (HISTORY VIEW LOCK +
HISTORY REFRESH ...)"), console boot fallbacks x3 + hub stat card,
CHANGELOG/README/START-HERE sections, docs/API.md - all carry 3.5.13.

'''
CHANGELOG_ANCHOR = "## v3.5.12 - SILENT-PRINT RATE LIMIT CONTROL"

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.13
## HISTORY VIEW LOCK + HISTORY REFRESH
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's asks

> "Fix History view button to view this history it print auto it need
> lock . this history already has option reprint . base 3.5.12 update
> 3.5.13 history refresh button also add"

Two features on the v3.5.12 base, bumped to 3.5.13 everywhere.

### 1. History View LOCK (view-only preview, never auto-prints)

The History tab "View" button opens `/jobs/<id>/file?view=1`. Before
v3.5.13 that served the stored PDF with `Content-Disposition: inline`
- and a PDF can carry an embedded OpenAction print command that
external PDF viewers fire the moment the file opens, so a preview
could turn into an automatic print. The history already has a
REPRINT button (per row, bulk "Reprint selected", "Reprint all
non-printed", extension panel), so viewing must never print.

v3.5.13 fixes it at the SERVER layer (`_send_view_lock_html`):

- `?view=1` serves a LOCKED HTML viewer page (`text/html`) instead of
  the raw PDF - the browser never hands the file to an external PDF
  handler, and Chrome's PDF plug-in ignores PDF-embedded JavaScript,
  so the auto-print path is structurally impossible.
- The page embeds the PDF via the new `?raw=1` mode (same endpoint,
  same token, full-width preview pane).
- `window.print()` is overridden; Ctrl+P / Cmd+P is intercepted
  (capture phase, `preventDefault`); `beforeprint` is flagged. Every
  print attempt answers with the readable message:
  **"view is locked - this preview never prints. Use the Reprint
  button in the History tab."**
- The banner shows the job #, title, printer, status and time plus a
  "VIEW LOCKED" badge and the Reprint hint.
- Security hygiene: `Content-Security-Policy` (self + inline only,
  `frame-ancestors 'self'`), `Cache-Control: no-store`, job fields
  HTML-escaped, token kept in the documented `/jobs/{id}/file`
  query-token navigation exception, `Referrer-Policy: no-referrer`
  still global (v3.5.11).
- `?raw=1` serves the original PDF inline WITHOUT the lock (the
  viewer's `<embed>` uses it; a user who deliberately wants the
  classic browser PDF view can call it). The default (no parameter)
  stays an attachment download. Raw `.prn` spool files keep the old
  behavior (download-only, never viewable).

### 2. History REFRESH button

Console > History gains a Refresh button next to "Clear dates":

- with a From/To date filter active it re-runs the server-side
  `/jobs?date_from=&date_to=` query;
- otherwise it rides the normal poll (re-reads `/jobs`, re-renders
  the table, KPIs and selection counters) and toasts "History
  refreshed";
- no more waiting for the 3 s auto-refresh or reloading the page to
  see a job another device just printed.

### Version data in ALL files (the full bump surface)

VERSION.txt - manifest.json (version + update_url) - popup.html
(comment + ver span) - api.js _apVerFallback - i18n.js (header +
en + bn brandLine) - options.html bar - setup.nsi (7 spots incl.
VIProductVersion 3.5.13.0) - hub advprint.py VERSION +
VERSION_NAME ("v3.5.13 (HISTORY VIEW LOCK + HISTORY REFRESH ...)") -
console.html + embedded CONSOLE_HTML boot fallbacks x3 + hub stat
card - CHANGELOG.md - README.md - START-HERE.txt - docs/API.md -
docs/RELEASE-NOTES-v3.5.13.md (this file).

### Kept from v3.5.12 (untouched)

- hookPrintAllow(tabId) per-tab rate limit for page-triggered silent
  printing (max 3 jobs / 10 s, owner-tunable via Console > Power
  Switches, readable "rate limited" error);
- automatic extension updates ON by default (manifest update_url ->
  /extension/updates.xml + 6-hourly in-extension check with a
  click-to-update notification);
- the whole v3.5.11 security hardening and the v3.5.10 one-power-
  switch model.

### Tests

- NEW tests/test_v3513.py locks the version coherence, the locked
  viewer (server + console), the raw mode and the refresh button;
- tests/test_v3512.py de-pinned (dynamic version, release-notes file
  pinned to v3.5.12 as immutable history) - same pattern as
  test_v3511;
- NEW scripts/smoke_v3513.py boots the real hub and verifies the
  lock page, the raw mode, the default download and /ui.
'''


def die(msg):
    sys.exit("bump_3513: " + msg)


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    text = io.open(p, encoding="utf-8").read()
    dirty = False
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
            dirty = True
        elif new not in text:
            die("%s: anchor missing: %r..." % (rel, old[:70]))
    if dirty:
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-28s OK" % rel)
    else:
        print("  %-28s already OK" % rel)


def main():
    # ---- 1. simple pair-patches ----
    for rel, pairs in CHANGES:
        if pairs is None:
            continue
        patch(rel, pairs)

    # setup.nsi: report the count so the 7-spot promise is checked
    nsi = io.open(os.path.join(ROOT, "installer/setup.nsi"),
                  encoding="utf-8").read()
    if "3.5.12" in nsi or nsi.count("3.5.13") < 7:
        die("setup.nsi bump incomplete (%d new-version spots)"
            % nsi.count("3.5.13"))

    # ---- 2. VERSION.txt ----
    io.open(os.path.join(ROOT, "VERSION.txt"), "w",
            encoding="utf-8", newline="").write(VERSION_TXT)
    print("  %-28s OK" % "VERSION.txt")

    # ---- 3. CHANGELOG.md ----
    p = os.path.join(ROOT, "CHANGELOG.md")
    text = io.open(p, encoding="utf-8").read()
    if "## v3.5.13" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "CHANGELOG.md")

    # ---- 4. README.md ----
    p = os.path.join(ROOT, "README.md")
    text = io.open(p, encoding="utf-8").read()
    if "What's new in v3.5.13" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "README.md")

    # ---- 5. START-HERE.txt ----
    p = os.path.join(ROOT, "START-HERE.txt")
    text = io.open(p, encoding="utf-8").read()
    if "QUICK NOTE ON v3.5.13" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "START-HERE.txt")

    # ---- 6. new release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.13.md")
    if not os.path.exists(p):
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-28s OK" % "docs/RELEASE-NOTES-v3.5.13.md")

    print("bump_3513 OK")


if __name__ == "__main__":
    main()
