# Release notes - AdvPrint Pro v3.5.18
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
