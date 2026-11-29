# Release notes - AdvPrint Pro v3.5.22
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
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the locked `?view=1` HTML viewer (compact), inline `?raw=1`, the readable "view is locked" answer, the `held_reason` field for held jobs and the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER** stays: hookPrintRateMax / hookPrintWindowSec, the readable "rate limited" error and the self-hosted updates.xml updater.
- **v3.5.11 SECURITY HARDENING** stays in full: the chunked pre-auth gate, config.json 0600 / data dir 0700, Referrer-Policy no-referrer, mkstemp raw spooling, the SQL column allow-list, the userActivation print gate - and the audit trail that records every admin session and every release action.
- **v3.5.10 ONE POWER SWITCH** stays (popup + console + options = the same switch).
- **v3.5.9 UNBREAKABLE DEB BUILD** stays: SCANNER-PROOF staging and the `_read_visible` verification of every staged file.
- **v3.5.8 REAL WINDOW BUTTONS** stays: the ONE UI titlebar/menubar/statusbar window chrome.
- **v3.5.7 SILENT WINDOWS** stays: CREATE_NO_WINDOW on every helper the hub launches - zero flicker.
- **v3.5.5 BUILD GATES** stay: complete-tree, twin-drift, NSIS-reference and manifest guards - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (8+ spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 19, MANIFEST-3.5.22.txt - all
carry 3.5.22. tests/test_v3522.py locks the whole surface.
