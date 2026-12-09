# RELEASE NOTES - AdvPrint Pro v3.5.33 (THE COMPLETE BASE)

**Date:** 2026-12-09 · **By:** Bit Dream IT - Innovative Healthcare
Solutions · **Base:** the WORKING v3.5.25 release tree, complete,
with every later-version feature (3.5.26 -> 3.5.32) stacked on top

## The problem this release fixes

The owner: "copy
https://github.com/bitdreamit/AdvPrint-Pro/archive/refs/tags/v3.5.25.zip
work fine other later all version probem. now 3.5.32 instailation
failed base 3.5.25 then add later all version seture in latest
3.5.33".

Two things were wrong with the v3.5.32 source zip:

1. **It shipped without the CRX signing key.** The tree inside the
   3.5.32 zip was missing exactly ONE file:
   `extension-signing/advprint-printer.pem` - the stable CRX signing
   key the build pipeline REQUIRES (`REQUIRED_TREE_FILES` preflight).
   The build stopped with "your source tree is MISSING 1 file(s)" and
   `[X] Build FAILED`, so no `AdvPrint-Pro-Setup-3.5.33.exe` class
   installer could be produced - that is the whole "3.5.32
   installation failed" story. Nothing inside the hub engine was
   broken; the tree simply could not build a runnable product any
   more. (Root cause of the loss: `.gitignore` carried `*.pem` and
   `extension-signing/`, so any git-style export silently dropped the
   key folder.)

2. **Confidence in the base was gone.** After 3.5.31 (an incomplete
   rebuild) the owner no longer trusted the later trees and asked to
   go back to the release that "work fine" - v3.5.25 - and stack every
   later feature on top of it.

## What shipped in v3.5.33

### 1. THE SIGNING KEY IS BACK IN THE RELEASE ZIP

- `extension-signing/advprint-printer.pem` ships in
  `AdvPrint-Pro-3.5.33-src.zip` again - byte-identical
  (sha256 `ede43271263d...`) to the key every release since 3.5.25
  signed the CRX with, so the extension ID stays
  `likldbkamojokkfdlcjibiljpgbbnohc` and every already-loaded
  extension copy keeps working through Chrome's updater.
- The `.gitignore` lines (`*.pem`, `extension-signing/`) are REMOVED
  from the tree so no future export can silently drop the key again.
- `scripts/build-all.py` packs the CRX from `extension/` with this
  key, Chrome-verifies it and hard-fails on any extension-ID change -
  the `REQUIRED_TREE_FILES` preflight now passes and
  `AdvPrint-Pro-Setup-3.5.33.exe` builds.

### 2. THE COMPLETE BASE - 3.5.25 WORKING TREE + EVERY LATER FEATURE

The tree carries every file of the 430-file v3.5.25 release (pem,
extension content scripts `api/hook/relay.js`, `i18n.js`,
`managed.json`, installers, docs, tests) with NOTHING dropped, plus
every feature shipped after it:

- ONE UI console - 17 tabs, job history, printers, rules, LAN, fleet.
- LAN sharing + the mDNS `advprint.local` domain (ip:port AND
  domain:port at the same time, unique-name conflict handling).
- IPP 631 + RAW 9100 + fast print (warn-and-go status map, hold
  grace).
- Fleet peers: `GET/POST /api/peers` + `POST /api/peers/remove` +
  the console Peer PCs card + the `#peer=` hand-off bar.
- ONE CONFIG FILE (canonical scan + adopt) + TOKEN FINGERPRINT
  `sha256[:8]` in `/health`, every 401 hint, the second-instance
  boot guard, `token` / `doctor`.
- `GET /api/local-token` (loopback only) + /connect OPTION A first
  (extension-only connect + copy-token button).
- The printto backend (a PC without SumatraPDF still prints via
  ShellExecuteW) + the `%LOCALAPPDATA%\AdvPrintPro` data-folder move
  with the one-time `_migrate_legacy()` copy.
- `run_hub.bat` / `run_hub.sh` starters + `FIX-FIREWALL.bat` at the
  tree root.

### 3. THE LAN FIX STAYS factory-ON - other devices can open /send and /ui

(the earlier owner report: "other phone or pc cant access
http://192.168.1.100:9235/send?token=... or /ui?token=... any of this
hub only own pc it work big probeml")

- **LAN sharing is factory-ON** (`share_lan: true`): the LAN listener
  starts right after the loopback one and binds EVERY interface
  (IPv4 + IPv6), so `http://<hub-ip>:9235/send?token=...` and
  `/ui?token=...` answer from any phone / PC on the network (the
  token is always required - sharing the port never disables auth).
- **Old configs are upgraded once**: releases before 3.5.32 shipped
  `share_lan: false` and every config save persisted it, so the
  first boot of a 3.5.32+ hub turns LAN sharing ON (marker-gated;
  the console LAN tab switch still turns it off and that stays off).
- **The hub tells you what blocks other devices**: `/health` carries
  `hub_fw` (the inbound TCP 9235 rule state), the console LAN card
  shows a readable blocked note with a one-click "Allow hub port in
  firewall (UAC)" button, the boot log prints the LAN URLs other
  devices use plus a FIREWALL warning while the rule is missing,
  `python advprint.py doctor` reports LAN sharing + the firewall
  rule, and `FIX-FIREWALL.bat` adds the TCP 9235 + UDP 5353 inbound
  rules in one double-click (UAC -> YES).
- If a device STILL cannot connect after `FIX-FIREWALL.bat`: the
  network has AP/client isolation on (router setting), or the device
  is on a different subnet - the boot log LAN URL is the truth.

## Verified in this release

- Both hub twins (`tool/windows/portable/hub/` and
  `tool/unix/hub/`) are byte-identical after the version bump.
- `python -m py_compile` passes on every hub file; `node --check`
  passes on every extension JS; `manifest.json` parses and its
  `version` is 3.5.33.
- The smoke test boots the hub on an isolated port + data dir and
  verifies `/health`, the LAN bind (a second listener on the LAN
  address), token-protected `/send` + `/ui` answered exactly like a
  LAN device would call them, and the token fingerprint surface.
- `MANIFEST-3.5.33.txt` lists every file of the tree - after
  extracting the source zip, compare your local tree against it.
