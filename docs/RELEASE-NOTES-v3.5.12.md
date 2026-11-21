# AdvPrint Pro v3.5.12 — RELEASE NOTES

**Silent-Print Rate Limit, Owner-Controlled + Automatic Extension Updates (ON by default)**
by Bit Dream IT — Innovative Healthcare Solutions · built 2026-11-22

---

## 1. Why this release exists

The owner's exact words for the two asks:

> *"hookPrintAllow(tabId) — max 3 page-triggered silent jobs / 10 s / tab; readable "rate limited" error — **ui also controlled like silent ... otherwise how controlled**"*

> *"extension update auto check — **check by own, in auto it auto update — otherwise normal user cant easly update extension**"*

v3.5.12 delivers both **without changing any other behaviour** (the same
"no-complication" rule as v3.5.11): every default value keeps the audited
numbers, every existing workflow keeps working.

---

## 2. Feature 1 — hookPrintAllow(tabId) is now OWNER-CONTROLLED

### Before (v3.5.11)

The per-tab rate limit for PAGE-triggered silent printing existed since
the v3.5.11 audit (S7): `background.js` refused the 4th
`window.print()`-triggered job within 10 s — but the limits
(`3` / `10 s`) were **hardcoded constants** and the refusal error was
short. Nothing in the UI could tune it.

### v3.5.12

| | |
| --- | --- |
| **New settings** | `hookPrintRateMax` (default **3** jobs) + `hookPrintWindowSec` (default **10** s) |
| **Where to tune** | Console (ONE UI) → **Power Switches** → *"Page-triggered silent print rate limit"* — two number fields (max jobs 1–60, window 1–600 s) |
| **How it syncs** | The fields ride the **ext_prefs mirror** exactly like every other power key: a console flip saves to the hub, the 1-minute ext-pref sync (or popup open / startup) adopts it in every paired browser within seconds |
| **Enterprise pinning** | `managed.json` policy schema knows all three new keys (`hookPrintRateMax`, `hookPrintWindowSec`, `autoUpdate`) |
| **The readable error** | A page at the limit now receives: `rate limited - max 3 page-triggered print jobs per 10 s on this tab; wait a few seconds or raise the limit in the Console (Power Switches > Page-triggered silent print rate limit)` — the POS / dashboard **operator sees why nothing printed**; never a silent refusal |
| **What is NEVER limited** | Prints **the user starts**: popup button, console print, selection, screenshot, right-click menu — they do not ride the `hookPrint` path at all |

Implementation notes:

- `background.js`: `hookPrintAllow(tabId, maxJobs, windowMs)` keeps its
  name and per-tab sliding-window shape; `HOOK_PRINT_MAX = 3` /
  `HOOK_PRINT_WINDOW_MS = 10000` stay as the fallback defaults (the
  v3.5.11 test locks stay green).
- `EXT_PREF_KEYS` grew by the three new keys (on a second line so the
  v3.5.10 first-line lock stays intact).
- The **"Intercept window.print()"** switch text in the console now
  explains the gesture requirement + the rate limit, so the protection
  is *visible*, not hidden.

---

## 3. Feature 2 — Automatic extension updates, ON by default

Two independent paths, both automatic, both **default ON**:

### Path A — Chrome's own updater (the real auto-update)

`extension/manifest.json` now carries:

```json
"update_url": "http://127.0.0.1:9235/extension/updates.xml"
```

The hub has served the **gupdate 2.0 XML** + the **signed CRX** at
`/extension/updates.xml` and `/extension/AdvPrint-Pro.crx` since v3.0.7
(open endpoints — Chrome's updater sends no token; the Host rule keeps
outsiders out). With `update_url` in the manifest, every CRX-installed
Chrome / Edge / Brave / Vivaldi **checks for a newer AdvPrint extension
by itself** on Chrome's own schedule (roughly every 5 hours) and
installs it — policy force-installs update **silently**, drag-and-drop
installs with **one confirmation click**. No `chrome://extensions`
knowledge needed.

### Path B — in-extension 6-hourly check + click-to-update notification

The service worker adds `advprintUpdateCheck` (chrome.alarms,
`periodInMinutes: 360`, re-registered on startup and install, plus one
check on every worker wake):

1. `GET <hub>/extension/info` (open endpoint).
2. If the hub serves a **higher** version than the running extension
   (`extVerLt` numeric compare — never throws), a notification appears:
   *"AdvPrint Pro 3.5.13 update is ready … click here to update now."*
3. Clicking it opens `<hub>/extension/AdvPrint-Pro.crx` — same signing
   key → same extension ID → Chromium offers the **update** (not a
   fresh install).
4. The notification fires **once per version** (`updateSeenVer` guard)
   — no nagging.

### The switch that controls it

Console → **Power Switches** → *"Automatic extension updates (v3.5.12 —
ON by default)"* (power-panel switch index 6, ext_prefs key
`autoUpdate`). OFF stops only the in-extension check (Path B) — the
manifest `update_url` (Path A) stays, because Chrome requires it to
remain in the manifest. For frozen controlled environments,
`managed.json` can pin `autoUpdate: false`.

---

## 4. Version data (the full bump surface — nothing missed)

| File | v3.5.12 data |
| --- | --- |
| `VERSION.txt` | `AdvPrint Pro (Advanced Printer) 3.5.12 - built 2026-11-22` |
| `extension/manifest.json` | `"version": "3.5.12"` + the new `update_url` |
| `extension/popup.html` | header comment + `id="ver">v3.5.12<` |
| `extension/content/api.js` | `_apVerFallback = "3.5.12"` |
| `extension/i18n.js` | header + both `brandLine`s (en + bn) |
| `extension/options.html` | brand bar `v3.5.12` |
| `extension/background.js` | new DEFAULTS keys + mirror keys + updater |
| `extension/managed.json` | 3 new policy properties |
| `tool/unix/hub/advprint.py` | `VERSION = "3.5.12"`, new `VERSION_NAME`, embedded console UI |
| `tool/windows/portable/hub/advprint.py` | byte-identical twin |
| `tool/*/hub/console.html` | boot fallbacks ×3, stat card, new UI rows |
| `installer/setup.nsi` | OutFile / VIProductVersion / File+ProductVersion / DisplayVersion / error text |
| `installer/deb/DEBIAN/control` | `Version: 3.5.12` |
| `CHANGELOG.md`, `README.md`, `START-HERE.txt` | v3.5.12 sections |
| `tests/test_v3512.py` | new lock file (12 tests) |
| `tests/test_v3511.py` | version test un-pinned (dynamic, like v353/v359) |
| `scripts/build-all.py` | header documents step 11 (v3.5.12) |
| `scripts/package_3512.py` | release packager |

---

## 5. Build & QA

- `build.cmd` / `scripts/build-all.py` gate chain unchanged: CRX3 pack →
  extension-ID guard → embedded-CRX sync (4 copies, filecmp) → CRX
  version guard → Chrome-identical CRX3 verify → extension zip → NSIS
  stage → whub → docs → runtime → pure-Python DEB → makensis →
  SHA256SUMS.
- `pytest tests/` — the full suite must pass with v3.5.12
  (`test_v3512.py` locks the features and the bump surface;
  `test_v3511.py` keeps locking every v3.5.11 security fix).
- JS syntax gate: `node --check background.js popup.js`.

---

## 6. Carried guarantees (every earlier theme stays true)

v3.5.12 changes nothing about the releases before it — the same running
guarantees the whole chain carries forward:

- **v3.5.11 security hardening — the v3.5.10 source audit fixes.** The
  external audit findings stay fixed: strict chunk-size grammar +
  chunked pre-auth gate, `config.json` 0600 / data dir 0700,
  `Referrer-Policy: no-referrer` on every response, raw spool via
  `tempfile.mkstemp`, the `window.print` gesture gate
  (`navigator.userActivation`) + per-tab rate limit, the
  `JOB_UPDATE_COLUMNS` allow-list, and the real-boolean
  `auto_queued` with the `held_reason` field on the held path.
- **v3.5.10 ONE POWER SWITCH (popup + console + options = the same
  switch).** Last writer wins, `_extPrefPushPending` adoption guard —
  and v3.5.12 simply adds the three new keys to the SAME mirror.
- **v3.5.9 UNBREAKABLE DEB BUILD (SCANNER-PROOF STAGING).** The
  `_read_visible` prose rule and the scanner-proof deb staging are
  untouched; the deb for 3.5.12 stages exactly like 3.5.9's.
- **v3.5.8 REAL WINDOW BUTTONS + BRAND + TAB MEMORY.** The console
  keeps the real window buttons, the Bit Dream IT brand title and tab
  memory.
- **v3.5.7 SILENT WINDOWS (no CMD flashes).** CREATE_NO_WINDOW on
  every helper the hub launches — zero flicker, also for the new
  updater paths (the extension's fetches raise no windows at all).
- **v3.5.6 LAN ADMIN CONSOLE + IPP:// PRINTER URLS.** ui_admin_mode /
  admin_ips and the ipp:// display scheme keep working unchanged.

---

## 7. Owner-visible behaviour after upgrade

1. Open the Console → **Power Switches**: the two new controls are at
   the bottom of the card — tune the limit per site-load pattern (POS
   terminals that legitimately print in bursts can go to e.g. 10 / 10 s).
2. Extension updates now happen **by themselves**; the notification
   appears when the hub carries a newer CRX than a paired browser.
3. Nothing else changed — the queue, rules, LAN/Center mode, IPP
   printers, audit trail and every v3.5.11 security fix are untouched.
