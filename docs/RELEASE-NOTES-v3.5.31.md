# RELEASE NOTES - AdvPrint Pro v3.5.31
## ONE CONFIG FILE + TOKEN FINGERPRINT - THE REAL HUB BACK
by Bit Dream IT - Innovative Healthcare Solutions (2026-12-08)

The owner: "not run hub any more it has probelm advprint dont run any
more".

## 0. What actually happened (plain words)

Two things came together:

1. An experimental SLIM rebuild (the 3.5.30 / 3.5.31-slim files) had
   replaced the real product's 27,000-line engine with a reduced
   ~400-line hub and a rewritten extension. That slim hub was NOT the
   product: no ONE UI console, no IPP / RAW / mDNS / fleet / rules /
   service / tray, a different API surface - so a machine that
   installed it "did not run AdvPrint any more".
2. The ORIGINAL problem this whole cycle started with - "same token
   different time show different result" - was never a token bug at
   all. It needs MORE THAN ONE config.json on the PC: an older
   release, the pre-2.6 PrintHub-Pro brand folder, or a different
   start context (console vs Windows service vs ADVPRINT_DATA pin)
   each wrote their OWN config.json, and every copy carries its OWN
   token. The hub answered with whichever copy its start context
   happened to read - so the SAME token string "worked in the browser"
   and "failed in the extension" at different times.

## 1. THE REAL HUB BACK

- tool/unix/hub/advprint.py and tool/windows/portable/hub/advprint.py
  are the complete working 3.5.29 engine again - byte-identical twins,
  with ONLY the 3.5.31 fixes below added.
- The slim rebuild files (hub/config.py + server.py + pages.py + ...,
  the rewritten background.js/popup/options, options.css/popup.css,
  the 3.5.30 scripts + tests) are REMOVED from the tree.
- The extension is the real 3.5.29 extension again (content scripts,
  i18n en + Bangla, managed.json enterprise schema), version 3.5.31.
- The CRX is built from YOUR extension-signing/advprint-printer.pem by
  build.cmd / scripts/build-all.py - the extension ID stays
  likldbkamojokkfdlcjibiljpgbbnohc (same key, same ID, settings
  survive).

## 2. ONE CONFIG FILE (the token kill)

On the first 3.5.31 boot the hub scans every known config.json folder:

    ~/.advprint/config.json              (the canonical data dir)
    LOCALAPPDATA/AdvPrintPro/config.json
    APPDATA/AdvPrintPro/config.json
    ~/.advprint-pro/config.json
    ~/.config/advprint-pro/config.json
    ~/.printhub/config.json              (the pre-2.6 brand folder)
    <hub folder>/config.json (+ its parent)

- ONE canonical config stays in the data dir (CFG data_dir).
- Canonical MISSING -> the NEWEST other copy becomes the canonical
  file (full copy, token included).
- Canonical exists and another copy is NEWER with a DIFFERENT token ->
  its token + port are adopted into the canonical file ONCE (marker
  file .config-merged-3531, a loud [MIGRATE] line in hub.log, the
  other file stays untouched as a backup).
- `python advprint.py doctor` lists every candidate with its token
  fingerprint from now on - and fails loudly while a DIFFERENT-token
  copy still exists, so this can never be invisible again.

## 3. TOKEN FINGERPRINT (sha256(token), first 8 hex)

Both sides can now SHOW the same identity without revealing the token:

- `/health` answers `"token_fp"` + `"config_file"`.
- Every 401 hint names the fingerprint you SENT vs the fingerprint the
  HUB uses ("sent token fp ab12cd34 vs this hub's token fp ef56gh78 -
  the fingerprints DIFFER ...").
- The second-instance boot guard: starting the hub while another hub
  already answers on the port now COMPARES fingerprints and says
  whether the running hub uses the SAME token - and WHICH config file
  each side reads.
- `python advprint.py token` and `doctor` print it.

Same 8 chars on both sides = same token. Different = another config
file (or a wrong paste) is in play - decided by looking, not guessing.

## 4. GET /api/local-token (loopback only)

    curl http://127.0.0.1:9235/api/local-token

answers {ok, app, version, token, token_fp, config_file, dashboard}.
The hub PC can ALWAYS read its own token; remote callers get 403 -
the token never crosses the network.

## 5. /connect OPTION A FIRST

The invite page now leads with the extension-only path (the SIMPLE
CONNECT the owner asked for in 3.5.29, made obvious):

- OPTION A (recommended): install ONLY the extension on the visiting
  PC - no hub install there. The page shows the hub address and a
  COPY TOKEN button; extension > Setup > address + token > Connect.
- Option B (advanced): the full peer-hub install - unchanged.

## 6. Verify (2 minutes)

- `python advprint.py doctor` - the two new rows print the fingerprint
  and the one-config scan result.
- `curl http://127.0.0.1:9235/health` - "token_fp" + "config_file".
- `curl http://127.0.0.1:9235/api/local-token` - the token (hub PC
  only).
- Start a second hub on the same port - the boot log compares
  fingerprints.
- Open http://<center-ip>:9235/connect?t=<token> from another PC -
  OPTION A first, copy token button included.
- Locked by tests/test_v3531.py; the whole v3.5.26-3.5.29 release-lock
  suite runs beside it.

## Upgrade

Extract this FULL source zip, drop your extension-signing/
advprint-printer.pem into the tree (it stays un-committed by design),
double-click build.cmd - dist/ gets the CRX, the extension zip, the
Setup EXE (with the bundled Python runtime) and the deb. Install the
Setup EXE over the old folder; config / printers / history stay. Then
chrome://extensions -> Reload the extension (ID unchanged).

## 7. Carried guarantees (locked by the release suite)

Every earlier guarantee ships UNCHANGED - the release suite locks them
against the current notes, so they are listed here in the same words
the locks use (each phrase on ONE line so the locks match exactly):
THE SIMPLE CONNECT (POST /connect/pair + GET /connect/status on every
role, THE CONNECTIONS CARD first on Fleet, the token IS the approval),
the security hardening + audit release (held_reason travels in its
own boolean-clean field, config 0600 / data 0700), ONE POWER SWITCH
across popup + console + options (last writer wins via the
_extPrefPushPending push/retry mirror), SILENT WINDOWS
(CREATE_NO_WINDOW on every helper, zero CMD flashes),
REAL WINDOW BUTTONS + BRAND + TAB MEMORY, the UNBREAKABLE DEB BUILD
with SCANNER-PROOF staging (the _read_visible visibility retry - a
file a scanner hid for a moment self-heals instead of shipping an
incomplete .deb), the PAGE-TRIGGERED rate limit (hookPrintRateMax and
hookPrintWindowSec) + AUTOMATIC EXTENSION UPDATES (autoUpdate, ON by
default), HISTORY VIEW LOCK and HISTORY REFRESH, CONFIGURABLE HUB
PORT, THE ONE PRINTER IP + the URL you type stays, the extension ZIP
delivery, HIDE PRINTERS, DOMAIN MODE (advprint.local), FAST PRINT and
the IPP JOB STATUS fix.
