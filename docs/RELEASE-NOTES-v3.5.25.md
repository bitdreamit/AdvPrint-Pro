# AdvPrint Pro v3.5.25 - EXTENSION DELIVERY FIX

**THE ZIP WAY IN, THE AUTO-DELETED .CRX OUT + THE ONE-CLICK mDNS FIREWALL FIX**

Base: v3.5.24 (fresh clean base). The owner: "advprint.local only same
pc work diffrentpc not work. but main problem download extention crx
automatically block by browser not installed and nor download complete
browser auto delete this extention .crx fixed 3.5.25 based on 3.5.24".

## What v3.5.25 changes

### 1. THE EXTENSION ZIP DELIVERY (the .crx auto-delete fix)

Chrome's Safe Browsing flags a `.crx` downloaded from outside the
Chrome Web Store as a dangerous file and DELETES it the moment the
download completes ("This file may be dangerous, so Chrome has blocked
it"), and Chrome has refused to open a `.crx` file by hand for years.
The `.crx` was never meant for humans - it is the payload for the
ExtensionInstallForcelist policy installer and Chrome's own updater,
and both of those machine paths keep working untouched.

The HUMAN path in v3.5.25 is the ZIP:

- the hub embeds the whole unpacked extension as a ZIP (`EXT_ZIP_B64`,
  filled by the same embed step that carries the ONE UI console) and
  serves it OPEN at `/extension/advprint-pro-extension.zip`
  (`Content-Type: application/zip`,
  `Content-Disposition: attachment; filename="AdvPrint-Pro-Extension-<V>.zip"`),
- precedence: a NEWER `AdvPrint-Pro-Extension-*.zip` dropped next to
  the crx wins (the IT-admin drop-in story), then the embedded copy,
  then a source-tree run zips `extension/` on the fly,
- install = download ZIP on ANY PC of the LAN (ip:port) -> unzip ->
  chrome://extensions -> Developer mode ON -> **Load unpacked** ->
  pick the folder with `manifest.json` - works on Chrome, Edge,
  Brave, Vivaldi, Chromium and Opera, no Store, no policy, no admin,
- Firefox: about:debugging -> Load Temporary Add-on (temporary until
  restart - Firefox requires store signing for a permanent install).

### 2. THE CONSOLE LEADS WITH THE ZIP WAY

- the Extension tab's FIRST card is now "Install on this PC - the ZIP
  way": the one-click **Download extension ZIP** button + the 4-step
  guide + the Firefox note,
- the old **Download CRX** button is re-labelled **Download CRX
  (policy only)** with a readable warning that Chrome DELETES .crx
  downloads,
- `/extension/info` carries `zip_url`; the `/extension` landing page
  leads with the ZIP + the same steps (also reachable from any phone
  browser at http://<hub-ip>:9235/extension).

### 3. THE ONE-CLICK mDNS FIREWALL FIX

If `advprint.local` still resolves only on the hub PC:

- `POST /tool` action `fix-mdns-firewall` (Windows) runs ONE elevated
  netsh (a single UAC prompt, the same shape as `fw-allow`) that
  deletes + re-adds the **"AdvPrint Pro mDNS" UDP 5353 inbound** rule,
  resets the 30 s check cache, re-checks and audits the change,
- the LAN tab Domain card shows a **Fix firewall (UAC)** button
  whenever `hub_mdns_fw` is false - a portable install, a cleanup tool
  or a deleted rule no longer requires re-running the Setup exe,
- the card note now also says **Android browsers do not resolve .local
  names at all** - on Android use the ip:port link or the QR (the
  Android OS add-printer path DOES speak mDNS), next to the
  AP-isolation hint.

### 4. Kept from 3.5.24 (unchanged)

The resolver drain fix (every packet answered), the RFC 6762 answer
polish (QU unicast / no echoed questions / per-interface joins), the
default domain advprint.local with the one-time migration, the
QR/caption match and the `hub_mdns_fw` diagnosis.

## Carried unchanged

The 3.5.24 DOMAIN MODE RELIABILITY (the name resolves on OTHER devices
- the drain fix; default advprint.local; the QR/caption match), the
3.5.23 DOMAIN MODE (custom unique domain, claim probe, passive watch),
the ONE-UI console fixes (instant history filter, offline-card
hardening, subtitle under title, Docs in every tab, never-stale
quick-start), FAST PRINT, the IPP job status fix, the version-free
guide with ipp:// paste texts, HIDE PRINTERS, the v3.5.11 SECURITY HARDENING
(config.json 0600, chunked-body cap, token handling, the audit trail and the
held_reason response field), the v3.5.7 SILENT WINDOWS guarantee (CREATE_NO_WINDOW
on every helper), the v3.5.8 REAL WINDOW BUTTONS console, the v3.5.9 UNBREAKABLE
DEB BUILD (SCANNER-PROOF staging, `_read_visible` verification) and every older
story.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.25.exe` over 3.5.24 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key), then Console > Extension > **Download extension
ZIP**. If the domain still does not resolve from other devices, press
**Fix firewall (UAC)** on the LAN tab.
