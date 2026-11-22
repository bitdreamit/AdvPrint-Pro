# Release notes - AdvPrint Pro v3.5.16
## FRESH CLEAN 3.5.13 BASE - IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's report

> "3.5.13 is back need your later all version has problem it ipv4
> and dns set blank when pc start every time go to blank ipv4 and
> dns for this resion no internet connect every time goes to reset
> this then work so later 3.5.13 feturee remove and freash 3.5.13
> to 3.5.16"

The owner also sent a photo of the Windows IPv4 Properties dialog
showing "Use the following IP address" selected with the IP,
subnet, gateway AND both DNS fields BLANK - the state that kills
the internet at every boot until the adapter is reset to DHCP.

### What actually went wrong (the honest diagnosis)

- The v3.5.14/v3.5.15 LAN tab carried a **"Share IP lock" card**
  whose how-to told the owner to set a STATIC IP in Windows and pin
  it. An adapter left on "Use the following IP address" with blank
  fields has no IP and no DNS - exactly the owner's screenshot.
- AdvPrint's CODE never writes Windows IP settings - this was
  verified line-by-line on the fresh base: the only `netsh` calls
  in the whole product (hub + installer + uninstaller) are the
  `advfirewall` inbound-ALLOW RULE additions for ports 9235 / 9100
  / 631 / 5353. There is no `netsh interface ip set address`, no
  DNS write, no Tcpip registry write anywhere.
- But the product LED the user into that state, so the guidance is
  GONE and the clean behavior is locked by tests.

### What v3.5.16 is

Built from the **clean v3.5.13 source tree** - the exact working
version the owner rolled back to - re-numbered 3.5.16, with:

1. **ALL post-3.5.13 IP features REMOVED** (they only ever existed
   in 3.5.14/3.5.15; this clean base never had them):
   - the LAN tab "Share IP lock" card + the static-IP how-to,
   - config keys `share_ip_lock` / `share_last_ip` /
     `share_ip_history` / `share_use_mdns`,
   - `POST /share/ip/retry` + the `/health share_ip` object,
   - the mDNS name-URL advertise row,
   - the extension LAN-PC auto-heal (`hubUrlLanAlts` + `lanHeal`).
2. **FIX-MY-NETWORK-DHCP.bat** - NEW one-click repair, shipped in
   the install/ folder. USER-INITIATED ONLY: nothing runs it
   automatically (not the hub, not the extension, not the
   installer). Double-click -> Administrator prompt -> every
   adapter goes back to "Obtain an IP address automatically" +
   "Obtain DNS server address automatically". That is the same
   reset the owner performed by hand, in one click.
3. **The never-touches guarantee** (locked by tests/test_v3516.py):
   no `netsh interface`, no `set address` other than
   `source=dhcp` inside the repair bat, no DNS writes, no Tcpip
   registry writes - in the hub, the console, the extension, the
   installer and the uninstaller.

### FIX MY NETWORK NOW - the owner's PC (3 steps)

1. Open the AdvPrint Pro install folder and double-click
   **`install\FIX-MY-NETWORK-DHCP.bat`**. Accept the Administrator
   prompt. Wait for "Done".
2. If Wi-Fi did not reconnect by itself: click the Wi-Fi icon and
   connect once (the password is saved).
3. If the internet is still missing: restart the PC once more.

Manual alternative (same result, no double-click):

- Control Panel > Network and Internet > Network Connections >
  Wi-Fi > Properties > **Internet Protocol Version 4 (TCP/IPv4)** >
  Properties > select **"Obtain an IP address automatically"** AND
  **"Obtain DNS server address automatically"** > OK > OK.
  (This is the dialog in the owner's screenshot - both radio
  sections currently point at the empty "Use the following..."
  choice.)

### Upgrade path - over 3.5.14 / 3.5.15

1. Run `AdvPrint-Pro-Setup-3.5.16.exe` right on top (no uninstall
   needed): the hub files are replaced; config.json, printers,
   History and the Startup shortcut are kept. The stale
   `share_ip_lock` etc. keys left in config.json by 3.5.14/3.5.15
   are simply ignored by the clean 3.5.16 code.
2. Run `install\FIX-MY-NETWORK-DHCP.bat` once (repairs the
   adapter setting that the old versions' guidance left behind).
3. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key). From then on the
   extension auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.11 SECURITY HARDENING** stays in full: the chunked
  pre-auth gate + strict chunk sizes, config 0600 / data dir 0700,
  Referrer-Policy no-referrer, the mkstemp raw spooling, the SQL
  column allow-list and the userActivation gate - every fix keeps
  its AUDIT trail (the hub.log audit lines).
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the
  locked `?view=1` HTML viewer, inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field on held jobs
  and the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER** stays: hookPrintRateMax /
  hookPrintWindowSec, the readable "rate limited" error and the
  self-hosted updates.xml updater.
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
- **IP changes need NO product feature**: the hub binds to EVERY
  address the network currently offers (v3.3.0 per-interface
  listeners) and follows DHCP changes by itself - exactly the
  working 3.5.13 behavior. If the PC's IP changes, the OTHER PCs
  re-copy the URLs (the console Copy button always shows the
  CURRENT address) or the router is given a DHCP reservation;
  no AdvPrint setting is involved.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header note, MANIFEST-3.5.16.txt - all carry
3.5.16. tests/test_v3516.py locks the whole surface.
