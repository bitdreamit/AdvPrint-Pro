# Release notes - AdvPrint Pro v3.5.21
## FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's order

> "Printing Time Faster needed when from other phpne pc ipp it take
> many time more then 1mim some time 5min but needed instant faster
> this process some timereceipt two pc in one itserve needed faster
> but this process very bad . how profetionaly it faster printing
> hub update 3.5.21 fastest improvement profetionaly and standard
> processing better improvment this speed.thanks"

### What v3.5.21 is

The 3.5.20 working code + the professional speed fix for shared
(IPP / LAN / phone) printing, done at the root: the hub ALWAYS
printed the page - the minutes were lost BETWEEN acceptance and
the backend, in the hold machinery.

1. **The status map stops turning warnings into blockers.**
   Windows reports `DetectedErrorState 3` (Low Paper) and
   `5` (Low Toner) for weeks while the printer keeps printing
   normally - the old map answered "paper-out" / "error", and with
   Printer status hold ON every job sat HELD until Windows flipped
   the state (minutes). They are READY now. The real blockers stay
   blocking: Out of Paper, No Toner, Door Open, Jammed, Offline,
   Service Requested, WorkOffline.
2. **The HOLD GRACE (`hold_grace_seconds`, default 45).** A local
   (spooler-backed) job that has waited past the grace prints
   ANYWAY - the OS print spooler natively buffers the page and
   delivers it the moment the device answers, which is exactly how
   CUPS / a real print server behave. Worst case is now a bounded
   45 s instead of "sometimes 5 minutes".
   `hold_grace_seconds: 0` restores the old strict wait. Direct IP
   destinations (raw 9100 / upstream IPP) always keep the strict
   wait - they have no spooler buffer.
3. **The print path never stops to measure status.** The worker's
   hold check reads `printer_ready_fast()` - the standing cache the
   /health thread refreshes in the background (single-flight) - so
   a cold WMI / AV-slowed PowerShell (up to 8 s per scan) no longer
   sits between the job and the backend. When the cached map says
   blocked, the worker re-checks ONCE with a fresh scan before it
   actually holds a local job: a stale offline from up to 20 s ago
   no longer holds a printer that is answering right now.
4. **Faster automatic retries.** `retry_base_seconds` default
   30 -> 10 (10 s / 20 s / 40 s backoff). Existing configs upgrade
   ONCE on the first 3.5.21 boot, gated by a
   `.fastprint-migrated-3521` marker in the data folder - a value
   the user set deliberately is never touched.
5. **Faster hold release.** The held-job release pass runs every
   8 s (was 15 s), reads the cached map (never blocks the worker)
   and applies the same hold grace - a held job past the grace is
   requeued and prints anyway.
6. **End to end verified:** tests/test_v3521.py locks the whole
   surface (the warn-and-go map, the grace, the never-blocking
   reads, the fresh re-check, the migration, the 8 s release pass,
   the twins and the carried guarantees);
   scripts/smoke_v3521.py boots the REAL hub and replays the
   phone/PC IPP flow measuring acceptance -> backend latency.

### Verified (full release gate chain)

- Full pytest suite: zero new failures vs the 3.5.16 baseline.
- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.21.exe` right on top of 3.5.20 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept; the retry backoff upgrades once to 10 s.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension ID
   stays the same - same signing key). From then on the extension
   auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.20** stays in full: THE IPP JOB STATUS FIX - every IPP
  job group carries job-printer-uri + time-at-creation /
  time-at-processing / time-at-completed in printer-up-time units,
  the db state map completes forwarded/held/scheduled, and the
  submit responses report the job's REAL state - the sender device
  sees the print finish as COMPLETED.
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
scripts/build-all.py header step 18, MANIFEST-3.5.21.txt - all
carry 3.5.21. tests/test_v3521.py locks the whole surface.
