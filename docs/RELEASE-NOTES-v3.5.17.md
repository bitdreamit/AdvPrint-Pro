# Release notes - AdvPrint Pro v3.5.17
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

### The owner's follow-up fix (same 3.5.17 build)

> "no need try every time load call and load - no need load once
> hide it manually unhide/enabled"

**Hidden printers are NEVER loaded again.** Once hidden:

- the status scan drops every hidden name (result AND standing
  cache) - nothing in the hub sees, tracks or probes a hidden
  printer's state; hide/show/preset flush the cached status map
  the moment they run (no rescan, zero load);
- GET /printers?all=1 answers hidden rows STATICALLY - status is
  the literal `hidden`, no `ipp_queue`, no `ipp_path`; the grey
  card is NAME-only and the console loads it once per visit,
  never per poll;
- a job naming a hidden printer still prints by exact name
  (unknown printers never block) and the name self-heal never
  "corrects" a hidden name;
- the manual **Unhide** is the only thing that loads a printer
  again.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins
+ embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 14, MANIFEST-3.5.17.txt - all
carry 3.5.17. tests/test_v3517.py locks the whole surface.
