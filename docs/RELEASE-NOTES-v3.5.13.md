# Release notes - AdvPrint Pro v3.5.13
## HISTORY VIEW LOCK + HISTORY REFRESH
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's asks

> "Fix History view button to view this history it print auto it need
> lock . this history already has option reprint . base 3.5.12 update
> 3.5.13 history refresh button also add"

Two features on the v3.5.12 base, bumped to 3.5.13 everywhere.

### 1. History View LOCK (view-only preview, never auto-prints)

The History tab "View" button opens `/jobs/<id>/file?view=1`. Before
v3.5.13 that served the stored PDF with `Content-Disposition: inline`
- and a PDF can carry an embedded OpenAction print command that
external PDF viewers fire the moment the file opens, so a preview
could turn into an automatic print. The history already has a
REPRINT button (per row, bulk "Reprint selected", "Reprint all
non-printed", extension panel), so viewing must never print.

v3.5.13 fixes it at the SERVER layer (`_send_view_lock_html`):

- `?view=1` serves a LOCKED HTML viewer page (`text/html`) instead of
  the raw PDF - the browser never hands the file to an external PDF
  handler, and Chrome's PDF plug-in ignores PDF-embedded JavaScript,
  so the auto-print path is structurally impossible.
- The page embeds the PDF via the new `?raw=1` mode (same endpoint,
  same token, full-width preview pane).
- `window.print()` is overridden; Ctrl+P / Cmd+P is intercepted
  (capture phase, `preventDefault`); `beforeprint` is flagged. Every
  print attempt answers with the readable message:
  **"view is locked - this preview never prints. Use the Reprint
  button in the History tab."**
- The banner shows the job #, title, printer, status and time plus a
  "VIEW LOCKED" badge and the Reprint hint.
- Security hygiene: `Content-Security-Policy` (self + inline only,
  `frame-ancestors 'self'`), `Cache-Control: no-store`, job fields
  HTML-escaped, token kept in the documented `/jobs/{id}/file`
  query-token navigation exception, `Referrer-Policy: no-referrer`
  still global (v3.5.11).
- `?raw=1` serves the original PDF inline WITHOUT the lock (the
  viewer's `<embed>` uses it; a user who deliberately wants the
  classic browser PDF view can call it). The default (no parameter)
  stays an attachment download. Raw `.prn` spool files keep the old
  behavior (download-only, never viewable).

### 2. History REFRESH button

Console > History gains a Refresh button next to "Clear dates":

- with a From/To date filter active it re-runs the server-side
  `/jobs?date_from=&date_to=` query;
- otherwise it rides the normal poll (re-reads `/jobs`, re-renders
  the table, KPIs and selection counters) and toasts "History
  refreshed";
- no more waiting for the 3 s auto-refresh or reloading the page to
  see a job another device just printed.

### Version data in ALL files (the full bump surface)

VERSION.txt - manifest.json (version + update_url) - popup.html
(comment + ver span) - api.js _apVerFallback - i18n.js (header +
en + bn brandLine) - options.html bar - setup.nsi (7 spots incl.
VIProductVersion 3.5.13.0) - hub advprint.py VERSION +
VERSION_NAME ("v3.5.13 (HISTORY VIEW LOCK + HISTORY REFRESH ...)") -
console.html + embedded CONSOLE_HTML boot fallbacks x3 + hub stat
card - CHANGELOG.md - README.md - START-HERE.txt - docs/API.md -
docs/RELEASE-NOTES-v3.5.13.md (this file).

### Kept from v3.5.12 (untouched)

- hookPrintAllow(tabId) per-tab rate limit for page-triggered silent
  printing (max 3 jobs / 10 s, owner-tunable via Console > Power
  Switches, readable "rate limited" error);
- automatic extension updates ON by default (manifest update_url ->
  /extension/updates.xml + 6-hourly in-extension check with a
  click-to-update notification);
- the whole v3.5.11 security hardening and the v3.5.10 one-power-
  switch model.

### Tests

- NEW tests/test_v3513.py locks the version coherence, the locked
  viewer (server + console), the raw mode and the refresh button;
- tests/test_v3512.py de-pinned (dynamic version, release-notes file
  pinned to v3.5.12 as immutable history) - same pattern as
  test_v3511;
- NEW scripts/smoke_v3513.py boots the real hub and verifies the
  lock page, the raw mode, the default download and /ui.

### Carried guarantees (locked by the older release test files)

Every earlier guarantee stays in place and stays named:

- **CRX SIGNATURE VERIFIED** - build-all.py packs the CRX3 with the
  stable key, Chrome-verifies every embedded copy (ID
  likldbkamojokkfdlcjibiljpgbbnohc) and hard-fails on drift;
- **LAN ADMIN CONSOLE** (v3.5.6): `ui_admin_mode=lan` factory default,
  the extra `admin_ips` allow-list, every remote console session lands
  in the audit trail;
- **ipp:// printer URLs** for OS/Android manual add;
- **ONE POWER SWITCH** (POPUP + CONSOLE + OPTIONS = the same switch);
- **v3.5.12 hookPrintAllow(tabId)** page-triggered silent print rate
  limit (max 3 jobs / 10 s per tab, owner-tunable, readable
  "rate limited" error) + automatic extension updates ON by default
  (manifest `update_url` -> /extension/updates.xml);
- **v3.5.11 SECURITY HARDENING** - the full v3.5.10 source-audit fix
  set (chunked pre-auth gate, config 0600 / dir 0700,
  Referrer-Policy: no-referrer, mkstemp raw spool, userActivation,
  JOB_UPDATE_COLUMNS allow-list), `held_reason` as a real response
  field;
- **v3.5.9 UNBREAKABLE DEB BUILD** (SCANNER-PROOF STAGING,
  `_read_visible` visibility re-checks);
- **v3.5.8 REAL WINDOW BUTTONS + BRAND + TAB MEMORY**;
- **v3.5.7 SILENT WINDOWS guarantee** (CREATE_NO_WINDOW on every
  helper the hub launches - no CMD window flashes).
