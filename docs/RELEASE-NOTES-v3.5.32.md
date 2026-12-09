# RELEASE NOTES - AdvPrint Pro v3.5.32 (THE REAL HUB BACK II)

**Date:** 2026-12-08 · **By:** Bit Dream IT - Innovative Healthcare
Solutions · **Base:** the complete v3.5.30 source zip, updated to
3.5.32 (the owner: "your 3.5.31 full bug and incomple - build it from
the 3.5.30 source zip then update it 3.5.32")

## The problem this release fixes

Two things were wrong with the v3.5.31 source zip:

1. **It was incomplete.** It did not carry
   `extension-signing/advprint-printer.pem` - the CRX signing key the
   build pipeline REQUIRES (`REQUIRED_TREE_FILES`). The build stopped
   with "your source tree is MISSING 1 file(s)" and `[X] Build
   FAILED`, so no Setup EXE could be produced - and without the new
   installer the hub could not be (re)deployed. That is the real
   reason the hub "not run any more" after moving to the 3.5.31 tree:
   nothing was broken inside the hub engine; the tree simply could not
   build a runnable product any more.
2. **It had silently lost v3.5.30 features.** The 3.5.31 hub was
   rebuilt on an older base and dropped, without notice: the DATA
   FOLDER MOVE (the canonical `%LOCALAPPDATA%\AdvPrintPro` /
   `~/.advprint-pro` data folder + the one-time migration copy), the
   PRINTTO BACKEND (silent printing without SumatraPDF), the LAN PEERS
   REST (`/api/peers`) and the console Peer PCs manager card.

## What shipped in v3.5.32

### 0. THE LAN FIX - other phones / PCs can open the hub again
(same-day update; the owner: "now also probelm other phone or pc
canton access http://192.168.1.100:9235/send?token=... or
/ui?token=... any of this hub only own pc it work big probeml")

Root cause, two layers:

1. **LAN sharing was factory-OFF and every save persisted it.**
   The hub's main listener binds 127.0.0.1 and a SECOND listener
   serves the LAN address only while `share_lan` is true. Releases
   before 3.5.32 shipped `share_lan: false`, and because every
   config save writes every CONFIG_KEYS value, that false sat
   explicitly in every existing config.json - the LAN listener
   never started and other devices got "connection refused" (the
   hub PC itself kept working, exactly the report).
2. **Windows Firewall must allow inbound TCP 9235** even when the
   LAN listener runs (the classic silent blocker - the hub PC
   keeps working while every other device times out).

What ships in this update:

- **`share_lan` factory default is TRUE** and a one-time
  `.lan-open-migrated-3532` migration turns LAN sharing ON for
  configs saved by older releases (the console LAN tab switch
  still turns it OFF and that stays off).
- **`/health` carries `hub_fw`** (the inbound TCP rule state, like
  the existing `hub_mdns_fw`).
- **The console LAN sharing card** shows a readable "Windows
  Firewall is BLOCKING the hub port" note + a one-click
  "Allow hub port in firewall (UAC)" button (POST /tool
  `fw-allow`, the same single-UAC shape as the existing mDNS fix)
  while the rule is missing.
- **The boot log** prints the exact URLs other devices use
  (`http://<lan-ip>:9235/ui` + `/send`) and a FIREWALL warning
  while the rule is missing.
- **`doctor`** grows LAN sharing + firewall rule rows.
- **`FIX-FIREWALL.bat`** (tree root; the Setup exe installs it
  next to the hub) adds the TCP 9235 + UDP 5353 inbound rules in
  one double-click - the offline fix when the console itself is
  unreachable.

### 1. THE FULL SOURCE ZIP AGAIN (466+ files)

- `extension-signing/advprint-printer.pem` is back in the tree -
  build-all's preflight check passes and the CRX3 stage keeps
  extension ID `likldbkamojokkfdlcjibiljpgbbnohc`.
- All 15 extension files ship, including the content scripts
  (`content/api.js`, `content/hook.js`, `content/relay.js`),
  `i18n.js`, `managed.json` and the 4 icons.
- `scripts/build-all.py` (CRX3 -> extension zip -> NSIS -> DEB ->
  Setup EXE -> SHA256SUMS) and `installer/setup.nsi` are versioned
  3.5.32; `VERSION.txt` says 3.5.32.

### 2. EVERY 3.5.30 FEATURE RETURNS (in `tool/*/hub/advprint.py`, twins byte-identical)

- **THE DATA FOLDER MOVE:** the canonical data folder is
  `%LOCALAPPDATA%\AdvPrintPro` on Windows and `~/.advprint-pro` on
  Unix (`ADVPRINT_DATA` / `PRINTHUB_DATA` still win). The one-time
  `_migrate_legacy()` copies the old `~/.advprint` folder so tokens,
  pairings, printers and history survive - exactly as 3.5.30 did.
- **THE PRINTTO BACKEND:** Windows silent printing WITHOUT SumatraPDF
  - `ShellExecuteW(0, "printto", ...)` hands the document to the OS
  PDF handler; the SumatraPDF install hint returns only when the shell
  cannot print either.
- **THE LAN PEERS REST:** `GET /api/peers`, `POST /api/peers`
  (add fixed peer, deduped by URL, live /health probe fills name +
  version) and `POST /api/peers/remove` - plus the console Peer PCs
  card manager (add + live list + one-click Remove) and the
  `#peer=<url>` hand-off bar.

### 3. CARRIED FROM 3.5.31 (all the token-trust fixes)

- **ONE CONFIG FILE:** the canonical config merge scan (marker
  `.config-merged-3531`) adopts a NEWER copy's token + port once;
  `doctor` lists every candidate with its fingerprint.
- **TOKEN FINGERPRINT** `sha256(token)[:8]` in `/health`
  (`token_fp` + `config_file`), in every 401 hint (sent fp vs hub fp),
  in the second-instance boot guard, in `token` and `doctor`.
- **`GET /api/local-token`** (loopback only) - one curl reads this
  hub's own token + fingerprint + a ready dashboard link.
- **/connect OPTION A FIRST** - extension-only connect (no hub
  install on the visiting PC) with the copy-token button; the peer-hub
  install stays as Option B.

### 4. THE EMBEDDED KIT, RE-EMBEDDED AT 3.5.32

- `scripts/embed_console.py` re-embedded the ONE UI console (with the
  restored Peer PCs card) and the extension ZIP (manifest.json 3.5.32
  at the zip root) into BOTH `advprint.py` copies; the unix/windows
  twins are byte-identical again.

## How to build from this source zip

```
python scripts\build-all.py          (Windows; see docs\BUILD-WINDOWS.md)
```

Stages: CRX3 -> extension zip -> NSIS Setup EXE (bundles the 21 MB
Python runtime) -> DEB -> SHA256SUMS. The hub itself runs zero-dep
from source: `run_hub.bat` (Windows) or `run_hub.sh` (Unix) - or
`python tool\windows\portable\hub\advprint.py serve`.

## Verification performed on this release

- `py_compile` on both hub copies + `gui_app.py` + `build-all.py`.
- The hub was STARTED FROM SOURCE and answered: `/health` (with
  `token_fp` + `config_file`), `GET/POST /api/peers` +
  `/api/peers/remove` round-trip, `GET /api/local-token` (loopback),
  the `/connect?t=...` invite page (OPTION A first), the `/ui`
  dashboard (Peer PCs card present), `doctor` and `version` CLI, and
  the second-instance boot guard with the fingerprint comparison.
- `node --check` on every extension JS file; JSON validity for
  `manifest.json` + `managed.json`; the embedded extension zip serves
  `manifest.json` 3.5.32 at the zip root.
