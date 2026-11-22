# Release notes - AdvPrint Pro v3.5.14
## SHARE IP LOCK + IP-CHANGE RECOVERY
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's ask

> "update extra feture and ui add this share ip lock when comput
> open some time it ip change how solve this can static ip hub repen
> try last ip to diagian ip previous ip same if failed it tray own
> then when laptop printer connect a network when it goes other
> network it ip problem and change this time share connect ip ipp or
> share from other not work how also solve"

### Why shares break after a reboot (the problem)

DHCP hands this PC a NEW IP at every boot. The hub itself follows
fine - since v3.3.0 the LAN listeners bind EVERY current interface
IPv4 + IPv6 and the 3-second health refresher rebinds on any
interface change. What BREAKS is the OTHER side: the Send links,
invites and `ipp://IP/ipp/print` printers saved on other PCs still
point at the OLD address. Phones that discovered the hub via
AirPrint/mDNS recover by themselves (the hub re-announces with the
new IP + cache-flush records); PCs that added the printer BY IP do
not - until now nothing explained that or remembered the old IP.

### 1. SHARE IP LOCK (the static-IP answer)

`share_ip_lock` (config key + Console > LAN Sharing > Share IP
lock): set a static IP on this PC (Windows: Settings > Network >
Ethernet/Wi-Fi > IP assignment > Manual; or reserve the IP in the
router - a DHCP reservation), then pin it here. Every share URL
advertises exactly that IP. Validation: IPv4 literal only (or
empty = auto). While the locked IP is not on any adapter right now
(cable out, PC moved networks), the hub falls back to the
auto-detected IP and says so (`lock_active: false` + a readable
lock_note in /health + the card) instead of advertising a dead
address - and the lock re-activates by itself when the IP is back.

### 2. LAST-IP DIAGNOSIS - "try last IP"

The hub persists the LAN IP it served on: `share_last_ip` plus a
last-8 `share_ip_history` ring (same 0600 + atomic write as every
config.json update). At every boot (`share_ip_boot_check`):

- **IP unchanged since the last run** - "every saved Send/IPP link
  on other PCs still works";
- **IP CHANGED `<old> -> <new>`** - "saved links pointing at <old>
  stopped working. Fix it: re-copy the share URLs (Console > LAN
  Sharing > Share IP lock), re-add the printer at the new URL,
  keep it added by the mDNS name <hostname>.local (follows IP
  changes by itself), or set a static IP / DHCP reservation and
  pin it as the Share IP lock";
- **back on a PREVIOUS address** - "saved links pointing at it
  work again without any change";
- **locked IP missing** - the hub serves on the auto IP and says
  when the lock re-activates.

The bind itself never depends on the remembered IP - the
per-interface listeners already serve every current address; the
diagnosis is the explanation + memory half. The verdict survives
the run in `/health share_ip.changed / changed_from / verdict`
even though the memory was already updated for the NEXT boot.

### 3. LIVE WATCH + discovery re-announce

The health refresher (every 3 s) follows the ADVERTISED IP at
runtime: a DHCP renew or a network move mid-run is logged
(`[SHARE-IP] share IP changed live: old -> new`), persisted, and
the mDNS/AirPrint loop is forced to re-announce at the new
address - phones discover the hub there without touching anything.

### 4. The LAN tab card + the retry endpoint

Console > LAN Sharing > **Share IP lock** (v3.5.14 card): current
share IP + URLs, last run served (SAME / CHANGED / FIRST RUN
chips), the mDNS name with Copy, the served-IP history, the
readable verdict, the lock input with Lock/Clear, **Try last IP**
(`POST /share/ip/retry`, token-gated + audited `share.ip_retry`)
and Copy-URLs. The note explains the three fixes (static IP,
mDNS name, moved laptop = use the same network or an extra admin
IP from the Console admin access card).

### 5. Stale-bookmark hint on 421

The 421 Misdirected Request answer (foreign Host header) now
carries a `hint` naming the mDNS name and the re-copy path - the
most common way a stale link surfaces.

### Version data in ALL files (the full bump surface)

VERSION.txt - manifest.json (version + update_url) - popup.html
(comment + ver span) - api.js _apVerFallback - i18n.js (header +
en + bn brandLine) - options.html bar - setup.nsi (7 spots incl.
VIProductVersion 3.5.14.0) - deb control - hub advprint.py VERSION
+ VERSION_NAME ("v3.5.14 (CRX SIGNATURE VERIFIED + SHARE IP LOCK +
IP-CHANGE RECOVERY ...)") - console.html + embedded CONSOLE_HTML
boot fallbacks x3 + hub stat card - CHANGELOG.md - README.md -
START-HERE.txt - docs/API.md - docs/RELEASE-NOTES-v3.5.14.md
(this file).

### Kept from v3.5.13 (untouched)

- the HISTORY VIEW LOCK: /jobs/<id>/file?view=1 stays a locked HTML
  viewer (window.print overridden, Ctrl+P / Cmd+P intercepted,
  ?raw=1 embed, Reprint stays the one deliberate way to reprint);
- the History tab Refresh button;
- the v3.5.12 rate-limit control (hookPrintRateMax /
  hookPrintWindowSec, readable "rate limited" error) + automatic
  extension updates ON by default (manifest update_url +
  in-extension 6-hourly check);
- the v3.5.11 SECURITY HARDENING in full: strict chunked-body
  grammar + chunked-is-large pre-auth gate, `auto_queued` as a
  REAL BOOLEAN with the hold text in its own `held_reason` field,
  config.json 0600 + data dir 0700 (NoNewPrivileges/PrivateTmp
  unit), Referrer-Policy: no-referrer everywhere, mkstemp raw
  spool files, userActivation-gated silent print, the SQL
  identifier allow-list, and the readable-history scan helpers
  (`_read_visible`) the audit tested;
- the v3.5.10 ONE POWER SWITCH (popup + console + Options = the
  SAME switch, last writer wins, the queue card live);
- the v3.5.9 UNBREAKABLE DEB BUILD (SCANNER-PROOF staging) with
  every remote console session audited (`audit_enabled`);
- the v3.5.8 REAL WINDOW BUTTONS + BRAND + TAB MEMORY console;
- the v3.5.7 SILENT WINDOWS guarantee (CREATE_NO_WINDOW on every
  helper the hub launches, zero flicker);
- the v3.5.6 LAN ADMIN CONSOLE (ui_admin_mode + admin_ips, loopback
  never locked out).

### Tests

- NEW tests/test_v3514.py locks the version coherence, the three
  config keys, the diagnosis/watch/retry engine, the /health
  payload, the /share/ip/retry route, the 421 hint, the LAN card
  and the docs;
- tests/test_v3513.py de-pinned (dynamic version + dynamic
  START-HERE title, release-notes file pinned to v3.5.13 as
  immutable history) - same pattern as test_v3511/test_v3512;
- NEW scripts/smoke_v3514.py boots the real hub and verifies the
  /health share_ip object, the retry endpoint, the config lock
  round-trip, the LAN card UI and the carried v3.5.13 features.
