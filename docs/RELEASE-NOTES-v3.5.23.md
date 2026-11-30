# Release notes - AdvPrint Pro v3.5.23
## DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-30

### The owner's order

> "thanks 3.5.22 is now base extra ipp feature privious working +
> add extra domain:port printer.local:port same time ip:port so that
> when ip of center pc change it also work domain be customabae some
> network one unique domain must otherwise it conflect, so custom
> domain also support, so any time new ip same network can acceess
> and print 192.168.x.x now ip:port and domain:port both working for
> hub so tools be pore profetional, doc ipp:// but in doc it show
> httpp:// that not work ipp, now ip and domain both mode same time
> workable. update 3.5.23"

### What v3.5.23 is

The 3.5.22 working code + DOMAIN MODE (the hub answers by NAME next
to its IP, the name survives DHCP IP changes, the name is
customizable and enforced unique per network) + the ipp:// doc fix
(every paste-a-printer-URL surface now teaches the scheme that
actually works).

1. **THE DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME.**
   The hub announces `<hub_domain>` (default `printer.local`) on the
   LAN with ONE extra A record (+ AAAA) riding the existing
   pure-stdlib mDNS responder. Every device that speaks mDNS
   (Windows 10+, macOS, iOS, Android, Linux/avahi) resolves the name
   with no DNS server needed: the console opens at
   `http://printer.local:9235` AND the printer adds as
   `ipp://printer.local:9235/ipp/print` WHILE
   `192.168.x.x:9235` / `ipp://192.168.x.x:9235/ipp/print` keep
   working. When the center PC's DHCP IP changes, the responder's
   existing IP-change path says goodbye with TTL 0 and re-announces
   the SAME name with the NEW IP - any time a new IP, the same
   network can access and print by name.
2. **THE CUSTOM UNIQUE DOMAIN.** `config.json "hub_domain"` - set
   from the console LAN tab's Domain-address card (type + Save, the
   same POST /config gate): any unique DNS name, lowercase
   letters/digits/hyphens/dots, validated BEFORE it reaches
   config.json; `""` turns the extra name off. The name must be
   unique per network - see 3.
3. **ONE UNIQUE DOMAIN PER NETWORK - OR THE HUB RENAMES ITSELF.**
   Before claiming a NEW name the responder PROBES the LAN three
   times (RFC 6762 section 6 simplified: a response that actually
   NAMES the candidate from another host = taken; unrelated answers
   are ignored). A taken name auto-switches to `printer-2.local` /
   `-3` / ... and is never re-claimed (the dead list). A PASSIVE
   WATCH also scans every received mDNS response for another
   responder announcing OUR live name with a DIFFERENT A record -
   the realistic case: two centers both left on the default
   `printer.local` - and after two sightings this hub renames itself
   the same way. Every conflict lands in the log AND in /health
   (`hub_domain_conflict`) AND in the console LAN card (the CONFLICT
   chip with the readable reason).
4. **THE ipp:// DOC FIX.** The product taught users to PASTE an
   `http://` URL in places the OS refuses it: the guide's
   "Windows paste form" tip + Windows 11 step 6 + Windows 10 step 5
   (both example boxes too), the /ipp/print landing page's Windows
   step, and the ONE UI add-printer card's Windows row. ALL of them
   now show the `ipp://` form (`ipp://host:port/ipp/print` - the
   exact string the COPY chip carries), the landing page marks the
   ipp:// line "paste THIS one into the add-printer box" and demotes
   the http:// form to a labelled browser-test link, and the ONE UI
   `ippGuideWin` span is filled with `ippUrl()` (the ipp:// URL) now.
   The Android manual-add text keeps its accepted ipp:// form; the
   built-in quick-start fallback and the legacy dashboard's
   add-by-URL follow the same rule.
5. **THE DOMAIN ADDRESS CARD IN THE LAN TAB.** The live name + port
   as copyable chips (domain console URL + ipp:// domain printer
   URL), a Save-domain input with Enter-key support, the
   ON AIR / CONFLICT / OFF chip, domain URL chips inside the
   add-printer card (Windows / macOS / Android rows name the domain
   form) and the ipp QR note lists the domain printer-add URL when
   the extra name is live.

### Verified

- tests/test_v3523.py locks the whole surface: the hub_domain config
  surface, the mDNS domain machinery at the wire level (rrset carries
  the domain A record, A queries for the name are answered, the probe
  detects a foreign claim and ignores unrelated answers, the conflict
  fallback chain, the passive watch), the live-hub /config +
  /health behaviour, the console domain card + ipp:// fills, the
  landing page and the guide texts.
- The domain machinery was additionally proven against hand-built
  mDNS packets (probe -> taken -> rename, noise immunity, watch ->
  rename) before the release.
- Full pytest suite: zero new failures vs the 3.5.16 baseline.

### Upgrade path

1. Run `AdvPrint-Pro-Setup-3.5.23.exe` right on top of 3.5.22 (no
   uninstall needed): config.json (now with `hub_domain`), printers,
   History and the Startup shortcut are kept. The extra name starts
   working the moment the hub boots - nothing to configure.
2. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key).

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.22** stays in full: THE ONE-UI CONSOLE FIXES - the instant
  History filter (bindHistoryFilters, even offline), the poll
  mirrors, the subtitle under the title in all 17 tabs, Docs in
  every tab (data-docs -> the guide at that tab's own section), the
  never-stale quick-start modal (_docsGen + cache-buster).
- **v3.5.21** stays in full: FAST PRINT - the warn-and-go status
  map, the hold grace, the never-blocking cached reads + one fresh
  re-check, retry_base_seconds 10, the 8 s hold-release pass.
- **v3.5.20** stays in full: THE IPP JOB STATUS FIX - the sender
  device sees the print finish as COMPLETED.
- **v3.5.19** stays in full: the modern version-free guide with its
  per-section addresses, the install finish page, the no-blink
  Hidden-printers card, the compact locked preview.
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
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the locked
  `?view=1` HTML viewer (compact), inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field for held jobs and
  the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER**, **v3.5.11 SECURITY HARDENING**
  (the audit trail records every admin session and every release
  action), **v3.5.10 ONE POWER SWITCH**, **v3.5.9 UNBREAKABLE DEB
  BUILD** (SCANNER-PROOF staging and the `_read_visible` verification
  of every staged file), **v3.5.8 REAL WINDOW BUTTONS**, **v3.5.7
  SILENT WINDOWS**, **v3.5.5 BUILD GATES** - all unchanged.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (8+ spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header step 20, MANIFEST-3.5.23.txt - all
carry 3.5.23. tests/test_v3523.py locks the whole surface.
