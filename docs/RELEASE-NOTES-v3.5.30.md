# AdvPrint Pro v3.5.30 - THE STEADY STATUS

**THE HONEST PILL + THE LAN PEERS REST + THE DATA FOLDER MOVE + THE
PRINTTO BACKEND**

Base: v3.5.29 (THE SIMPLE CONNECT). The owner: "the extention show
offline when the hub is printing fine, wrong token must say wrong
token not offline, give the peers a simple rest and move the data
folder out of the tool folder".

## Why 3.5.29 lied about "offline" - and what v3.5.30 does

In 3.5.29 the POPUP owned the status: one failed request while the
popup was open flipped the pill to "Hub offline - jobs are saved and
will retry" even while the hub was printing fine, and a wrong token
could look like an offline hub. v3.5.30 moves ALL hub state into the
background (the popup + options only RENDER it) and makes every state
honest:

### 1. THE STEADY STATUS ENGINE (the extension - the main fix)

- `FAILS_BEFORE_OFFLINE = 3` - offline is declared only after **3
  failed /health probes IN A ROW**; a 30 s state alarm keeps probing
  even with every popup closed.
- A short fail streak answers with the **LAST GOOD snapshot**
  (`flapping: true`) instead of the scary offline pill.
- A wrong token (401 anywhere) reports **`auth` - Wrong token - and is
  NEVER reported as offline** (the hub is clearly RUNNING).
- **One successful print flips the status straight back to online** -
  no waiting for the next probes.
- The hub is named with its address: **AI-Lab (192.168.1.100:9235)**.
- An unapproved/unreachable LAN PC still says exactly which side is
  wrong ("the LAN PC is not reachable (...) - the Self PC hub is
  fine; turn Share Send OFF to print on this PC").

### 2. THE LAN PEERS REST (the hub + the console)

- `GET /api/peers` - the same live peer probe as `/peers` under the
  stable `/api/*` name.
- `POST /api/peers` - `{"url": "http://ip:9235", "token": "optional",
  "name": "optional"}` adds a FIXED peer (deduped by URL; the live
  /health probe fills name + version; never blocks the save).
- `POST /api/peers/remove` - `{"url": "http://ip:9235"}` removes it
  (URL compared normalized).
- The console **Peer PCs card** is a REAL manager now: manual add
  (URL + optional token), live list with versions, one-click Remove.
- A **`#peer=<url>` hash** (from the /connect page's "Add as a LAN
  print peer" button opened on the other PC) lands in the LAN tab
  with a one-click **Add LAN print peer** bar.
- Every management route still requires `X-AdvPrint-Token`; `/health`
  stays an open probe so reachability checks always get JSON.

### 3. THE DATA FOLDER MOVE (the hub)

- The canonical data folder is now **%LOCALAPPDATA%\AdvPrintPro**
  (Windows) / **~/.advprint-pro** (Linux/macOS) - via
  `_data_dir_default()`, override with `ADVPRINT_DATA` (the service
  installer and the portable tool keep their env override).
- `_migrate_legacy()` copies the old `~/.advprint` folder ONCE
  (marker-gated; only when the new folder does not exist yet; a
  folder set by hand via the env is never touched) - tokens,
  pairings, printers, history.db and logs survive the upgrade and the
  old folder stays as a backup.

### 4. THE PRINTTO BACKEND (the hub)

- A PC **without SumatraPDF** still prints: `_win_printto()` calls
  `ShellExecuteW(0, "printto", file, '"printer"', None, SW_HIDE)` -
  the Windows shell routes the document to the registered PDF handler
  silently, to the CHOSEN printer. The old friendly install hint
  returns only when the shell cannot do it either.
- SumatraPDF stays the first-choice backend (pages / duplex / paper
  flags); CUPS `lp` unchanged on Linux/macOS.

### 5. Kept from 3.5.29 (unchanged)

THE SIMPLE CONNECT (POST `/connect/pair` + GET `/connect/status`,
THE CONNECTIONS CARD first on Fleet on every role, the popup's mode pick +
real handshake, the extension's own options view), THE SETUP PANEL +
FLEET PREMIUM & SECURE (3.5.28), THE FLEET (3.5.27), THE ONE PRINTER
IP (3.5.26), the ZIP delivery and every older feature.

### Carried release themes (the release history rides along)

Every older guarantee stays in force and stays documented:
SILENT WINDOWS (no CMD window flashes, v3.5.7), REAL WINDOW BUTTONS
+ BRAND + TAB MEMORY (v3.5.8), the UNBREAKABLE DEB BUILD (v3.5.9),
ONE POWER SWITCH + auto-ON (v3.5.10), the security hardening + the
audit trail work (v3.5.11/3.5.12), SCANNER-PROOF printing and the
`_read_visible` lock (v3.5.13+, with the `held_reason` job gate) -
plus THE SIMPLE CONNECT (3.5.29), THE SETUP PANEL +
per-hub memory + FLEET PREMIUM & SECURE (3.5.28), THE FLEET (3.5.27),
THE ONE PRINTER IP (3.5.26), the ZIP delivery (3.5.25) and the
STEADY STATUS themes of this release.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.30.exe` over 3.5.29 (config / printers /
history / peers kept - the data folder is copied automatically),
chrome://extensions -> Reload (extension ID unchanged, same signing
key). The popup now shows the honest status at once; the console LAN
tab manages fixed peers without config.json.
