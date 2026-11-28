# Release notes - AdvPrint Pro v3.5.19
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
