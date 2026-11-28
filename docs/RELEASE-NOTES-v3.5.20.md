# Release notes - AdvPrint Pro v3.5.20
## THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-28

### The owner's order

> "When print through ipp complete print by hub but sender device
> it not show complete status it has simple bug for all Share
> Printing ipp related update 3.5.20 on base 3.5.19"

### What v3.5.20 is

The 3.5.19 working code + one focused Share-Printing fix, done
properly. The hub always PRINTED LAN / phone jobs - the bug was
status-only: the device that submitted the job never learned that
the print had finished.

1. **Every IPP job group now carries the FULL RFC 8011 job
   description.**
   - `job-printer-uri` (REQUIRED by RFC 8011 4.3.2) was missing
     from every job answer. The strict sender stacks - the
     Microsoft IPP Class Driver (Windows 10/11), Android's Default
     Print Service, iOS PrintKit and CUPS - correlate the polled
     job by printer uri; without the attribute the status update
     was rejected and the sender stayed on "pending/sent" forever
     while the hub had already printed. It now rides EVERY group
     the hub emits: Print-Job, Print-URI, Send-Document,
     Create-Job, Get-Job-Attributes, Get-Jobs, Cancel-Job -
     echoed per queue, so a per-printer queue shows its own URI.
   - The RFC time stamps now exist: `time-at-creation` always,
     `time-at-processing` once the job is seen processing or
     later, `time-at-completed` the moment a job reports terminal
     (completed / canceled / aborted). All three are in
     PRINTER-UP-TIME units (seconds since hub start, the same base
     `printer-up-time` uses) - the old code sent raw epoch seconds
     for open sessions and never sent the completion stamp at all.
     Rows older than the current hub run clamp to 0.
2. **The db state map is complete.** `forwarded` now maps to
   COMPLETED + job-completed-successfully (from the sender's point
   of view the job is DONE the moment the hub hands it on - the
   old default left it pending forever), `held` reports the RFC
   keyword `job-hold-until-specified`, `scheduled` reports a
   proper pending.
3. **The submit responses report the REAL state.** Print-Job /
   Print-URI / Send-Document read the fresh db row back and answer
   with the job's actual job-state + time-at-creation (a
   queue-mode job says pending, an instant print may already say
   printing/completed) instead of the hardcoded pending the old
   code always answered.
4. **End to end verified the way real devices drive a queue:**
   Print-Job over HTTP -> poll Get-Job-Attributes with the binary
   job-id until COMPLETED -> time-at-completed present in
   printer-up-time units -> the Create-Job + Send-Document
   session flow (macOS / iOS / Android) and the completed side of
   Get-Jobs behave the same. tests/test_v3520.py locks the whole
   surface; scripts/smoke_v3520.py boots the REAL hub and replays
   the Windows + CUPS + Android flows over HTTP.

### Verified (full release gate chain)

- `tests/test_v3520.py` locks the release end to end (the full job
  description on every group, the time-stamp units, the state map,
  the real-state submit responses, the live sender-device polling
  cycle on a real hub, the twins and the carried guarantees).
- Full pytest suite: zero new failures vs the 3.5.16 baseline.
- `scripts/build-all.py` gate chain green: CRX3 packed with the
  stable key and Chrome-verified (extension ID unchanged), the
  embedded CRX copies sync-checked, the manifest version guard,
  the extension zip, the NSIS Setup EXE (every `File` reference
  resolves) and the WSL-free pure-Python DEB.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.20.exe` right on top of 3.5.19 (no
   uninstall needed): config.json, printers (including the
   `printers_hidden` list), History and the Startup shortcut are
   kept.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension ID
   stays the same - same signing key). From then on the extension
   auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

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
scripts/build-all.py header step 17, MANIFEST-3.5.20.txt - all
carry 3.5.20. tests/test_v3520.py locks the whole surface.
