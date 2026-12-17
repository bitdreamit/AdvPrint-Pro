# AdvPrint Pro — Hub HTTP API

Base URL: `http://127.0.0.1:9235` (default)
Auth: header `X-AdvPrint-Token: <token>` (fresh installs: a private random token - read it with `python advprint.py token`; legacy `X-PrintHub-Token` header accepted), or `?token=` query on GET navigation, or `"token"` JSON field.
All responses are JSON with an `"ok"` field. The API is CORS-open; `Access-Control-Allow-Private-Network` is answered only to origins on the `allowed_origins` list (v2.9.1).

**v3.5.30 - THE STEADY STATUS + THE LAN PEERS REST:** new
GET `/api/peers` (the same live peer probe as `/peers` under the
stable `/api/*` name - `{ok, peers:[{url, name, version, ok}...]}`),
POST `/api/peers` (`{"url": "http://ip:9235", "token": "optional",
"name": "optional"}` - adds a FIXED peer deduped by URL, the live
/health probe fills name + version, never blocks the save) and POST
`/api/peers/remove` (`{"url": "http://ip:9235"}` - the URL is compared
normalized). All three require the `X-AdvPrint-Token` header like
every management route. The EXTENSION gains THE STEADY STATUS ENGINE:
the background owns the hub state (offline only after 3 failed /health
probes in a row, 30 s re-probe alarm, wrong token = `auth` and never
offline, one successful print = instantly online, `hub_label` names
the hub `Name (ip:port)`). The DATA FOLDER moved to
%LOCALAPPDATA%\AdvPrintPro / ~/.advprint-pro (`_migrate_legacy()`
copies the old folder once) and Windows printing falls back to
ShellExecuteW "printto" when SumatraPDF is not installed.

**v3.5.29 - THE SIMPLE CONNECT:** new POST `/connect/pair`
(`{ext_id, name, version}` + the hub token via the
`X-AdvPrint-Token` header or the body - answers
`{ok, approved:true, hub_name, hub_version, hub_url, role,
default_printer, printers_count, central}` and registers the
extension in the node registry; 401 with a plain-words fix when the
token is wrong) and GET `/connect/status` (the same answer, for the
popup's fast refresh); `/fleet/nodes` answers on EVERY role now (the
central-only gate is gone - a standalone hub lists the extensions +
PCs paired with IT). The EXTENSION gains: the popup's mode radio
picks itself from the typed address, `hubConnect` performs the real
pair handshake and answers `hub_name` / `hub_version` /
`default_printer` (+ the exact error), and the options page shows
the extension's OWN panel (its per-hub printer choice via
`advPrinterMem` + its `extHistory` slice) when it prints through
another PC's hub.

**v3.5.28 - FLEET PREMIUM + SECURE:** new `fleet_approve` /
`fleet_node_limit` / `fleet_history_days` / `fleet_join_nonce` config
keys (POST `/config`, validated); POST `/fleet/approve`
(`{node_id, approve}` - management-gated), POST `/fleet/rotate-join`
(mints a fresh join nonce - old links die), GET `/fleet/audit`
(fleet audit trail, management-gated); `/fleet/register` +
`/fleet/heartbeat` now answer `approved` + `note`, refuse 403 beyond
`fleet_node_limit` and 429 (+`retry_after`) on beats faster than 5 s;
`/fleet/nodes` carries `pending` + `premium` + per-node
`approved`/`state`; `/fleet/join` 403s when the configured nonce is
missing from the link; `/health` adds `fleet_approve`,
`fleet_node_limit`, `fleet_history_days`, `fleet_join_nonce_on`,
`fleet_pending`. The EXTENSION (chrome.runtime messages) gains
`hubConnect` {mode:"center"|"local", url?, token?}, `activeHub` and
`extHistory` {limit}; `hubStatus` adds `active_url`,
`active_is_center`, `hub_mode`.

**v3.5.27 - THE FLEET:** new `fleet_role` / `fleet_central_url` /
`fleet_token` / `fleet_node_name` / `fleet_keep_local` /
`fleet_share_history` config keys (POST `/config`); GET
`/fleet/join?token=` (join page), GET `/fleet/nodes`, GET
`/fleet/history`, POST `/fleet/register` + `/fleet/heartbeat`
(token-checked, LAN-open), POST `/fleet/remove` (management-gated);
`/jobs?fleet=1` proxies the center's merged history on a node;
`/health` adds `fleet_role`, `fleet_status`, `fleet_join_url`,
`fleet_nodes`, `fleet_share_paused`; the central /jobs answer merges
the ingested fleet rows (id `F<n>`, `node_name` badge).

**v3.5.26 - THE ONE PRINTER IP:** new `hub_ip` config key (POST
`/config`, validated against this PC's own IPv4 addresses, empty =
auto) pins the address every printer URL carries; `/health` and the
boot JSON add `printer_ip`, `hub_ip_cfg` and `gateway_ip`; the IPP
`printer-uri-supported` list leads with the EXACT URI the client
asked for; mDNS announce/answer carry every hub IPv4 as an A record.

**v3.5.25 - EXTENSION DELIVERY FIX:** the hub serves the unpacked
extension as a ZIP at the open endpoint
`GET /extension/advprint-pro-extension.zip` (Content-Type
`application/zip`, `Content-Disposition: attachment`) - Chrome deletes
a downloaded `.crx`, so humans install via ZIP + *Load unpacked*;
`/extension/info` adds `zip_url`. New `POST /tool` action
`fix-mdns-firewall` (Windows): one elevated netsh re-adds the
"AdvPrint Pro mDNS" UDP 5353 inbound rule and resets the check cache.

**v3.5.24 - DOMAIN MODE RELIABILITY:** `/health` adds `hub_mdns_fw`
(the "AdvPrint Pro mDNS" UDP 5353 firewall-rule state on Windows -
`false` means other devices cannot resolve the domain while `ip:port`
still works). The default `hub_domain` is `advprint.local` (a one-time
`.domain-migrated-3524` migration renames a stored `printer.local`);
the mDNS responder answers EVERY query now (QU-bit questions get
unicast replies, multicast replies carry no echoed questions) and
re-binds per interface on an IP change. Everything else is unchanged.


**v3.5.23 - DOMAIN MODE + THE ipp:// DOC FIX:** the hub answers on
`domain:port` (config `hub_domain`, default `printer.local`) next to
`ip:port` at the same time - one mDNS A/AAAA record, re-announced on
every IP change, claim-probe + conflict auto-rename included. /health
gains `hub_domain` (the live name), `hub_domain_cfg`,
`hub_domain_conflict` and `ipp_urls.domain_ipp` / `domain_http`. Every
doc surface that taught pasting a printer URL now shows the `ipp://`
scheme (the http:// form stays as a labelled browser-test link). The
print API (/print, /ipp/print, the IPP endpoints) is unchanged.

**v3.5.22 - ONE-UI CONSOLE FIXES:** console-only release - the
Job History filter answers instantly (even offline), the poll
survives one flaky answer via last-known mirrors, every tab's
subtitle sits under the title, all 17 tab headers carry a Docs
button that opens the guide at that tab's own section, and the
docs modal is generation-guarded + cache-busted. The print API
(/print, /ipp/print, the IPP endpoints) is unchanged.

**v3.5.21 - FAST PRINT:** shared IPP prints go out instantly -
low-paper / low-toner warnings no longer hold jobs, a held job
waits at most `hold_grace_seconds` (default 45, config / POST
/config; 0 = old strict wait) and then prints anyway through the
OS spooler, the queue reads the cached status map (never a live
scan) and `retry_base_seconds` defaults to 10. The IPP endpoints
(/ipp/print, /ipp/print/&lt;printer&gt;) and their operations are
unchanged.

**v3.5.20 - THE IPP JOB STATUS FIX:** shared IPP prints now report
their finish to the sender device - every job group carries
job-printer-uri (RFC 8011 4.3.2 REQUIRED) + time-at-creation /
time-at-processing / time-at-completed in printer-up-time units,
forwarded maps to COMPLETED, and Print-Job / Print-URI /
Send-Document answer with the job's real state. The IPP endpoints
(/ipp/print, /ipp/print/&lt;printer&gt;) and their operations are
unchanged.

**v3.5.19 - THE MODERN VERSION-FREE GUIDE:** `/docs` is the owner's
modern design and a fresh document with NO version info (no version
badge, no release-notes section - `/docs/release-notes` now answers
the friendly no-such-section page). The setup finish page carries the
install-complete flow: 1. Run AdvPrint Pro, 2. Open the full guide at
`http://127.0.0.1:9235/docs` (both ticked by default). All endpoints
(`/printers?all=1`, `/printers/hide`, `/printers/show`,
`/printers/hide-preset`, `/docs/<slug>`, `/content/<slug>`) are
unchanged.

**v3.5.18 - THE GUIDE INSIDE THE PRODUCT:** `/docs` is rewritten
A-to-Z (non-technical, every tab + every setting, real UI
screenshots) and rebuilt with every release; the console Docs
modal loads this live page in an iframe; the installer finish-page
and Start-menu old-guide links are removed. The grey Hidden
printers card renders change-only (no more per-poll blink) and the
locked `?view=1` preview is a single compact bar (details in the
`<title>`, long title ellipsized with a tooltip). All v3.5.17
endpoints (`/printers?all=1`, `/printers/hide`, `/printers/show`,
`/printers/hide-preset`) are unchanged.

**v3.5.17 - HIDE PRINTERS (printer-section disable option):**
`GET /printers` no longer lists hidden printers - it feeds the
console destination picker, the extension popup and the child-PC
picker, so hidden printers disappear everywhere at once. The
Printers tab reads the same endpoint with `?all=1` (items carry
`hidden: true|false`, plus `hidden_printers` and `hidden_max`).
New endpoints: `POST /printers/hide` `{"name": "..."}`,
`POST /printers/show` `{"name": "..."}` and `POST
/printers/hide-preset` `{}` (hides the PDF / XPS / OneNote / Fax
virtuals installed right now). A hidden printer keeps NO
per-printer IPP queue URL, gets NO mDNS/Bonjour announce and its
queue name stops resolving - but STILL prints by exact name
(rules, API jobs, peer forwards; the peer probe asks `?all=1` so
old-version peers fall back gracefully). Names live in
config.json as `printers_hidden` (list, deduped, capped at 64;
POST /config accepts it with the same hygiene). CLI:
`printer-hide NAME` / `printer-show NAME`; `printers` marks
hidden ones. Audited as `printers.hidden` / `printers.hide_preset`
/ `printers.shown`.

**v3.5.16 - CLEAN REBUILD (IP-lock features removed):** built from
the clean v3.5.13 source. The v3.5.14/v3.5.15 IP endpoints and keys
do NOT exist here - `POST /share/ip/retry`, the `/health share_ip`
object, `share_ip_lock` / `share_last_ip` / `share_ip_history` /
`share_use_mdns` config keys and the extension LAN auto-heal are all
absent (POST /config answers `400` for them like any unknown key).
The hub never touches the Windows IP/DNS settings; the new
user-initiated `install/FIX-MY-NETWORK-DHCP.bat` (run by the owner,
never by the hub) resets adapters to DHCP after a bad static-IP
setting. See docs/RELEASE-NOTES-v3.5.16.md.

**v3.0.0 security rules** (independent-audit hardening, introduced in v2.9.1):
- Requests whose `Host` header is not this hub's own name/loopback/LAN IP get `421`.
- `POST /ipp/print` refuses browser `Origin` requests (`403`) - native IPP clients only.
- POST bodies larger than 1 MB are refused (`401`) before reading unless the request carries the token (header or `?token=`). Keep sending the QR-link token on `/send` uploads - that still works.
- `page_url` and every `pdf_url` redirect hop run the private-address guard (`400` on file:// / internal hosts).
- `?limit=` on `/jobs` and `/audit` is clamped (1-200 / 1-1000).

**v3.2.6 UI SECURITY GATE - the console is local-only:**
- Every UI / settings / management endpoint answers **only on the hub
  PC itself** (loopback OR one of the machine's own IPs): `/ui`,
  `/dashboard`, `/docs`, `/`, `/config` (POST), `/token/*`,
  `/autostart`, `/queue/*` control, `/history/clear`,
  `/jobs/release_all`, `/tool`, `/restart`, `/printers/set-default`,
  `/extension/policy/*`, `/firewall/*`, `/livetest`, `/qr`, `/stats`,
  `/audit`, `/export/*`, `/debug`, `/diagnostics`, `/peers`,
  `/dropzone`, `/lan/selftest`. A non-local caller gets a branded
  `403` (HTML page for browsers, JSON for API clients) that points at
  the print URLs; the attempt is audited (`ui.locked`).
- The **print surface stays open** to every address the Allowed-IPs
  list admits (default `*`): `POST /print`, `GET+POST /send`,
  `GET+POST /ipp/*` (+ the 631 mirror, RAW 9100), `GET /jobs`,
  `POST /jobs/<id>/cancel`, `POST /jobs/<id>/print-now`,
  `POST /jobs/bulk-reprint`, `GET /printers`, `GET /health`,
  `GET /extension/*`, `GET /connect`, `GET /testprint`,
  `POST /client/report`, `POST /debug/report`.
- The two gates stack: Allowed-IPs (v3.2.3) decides who may talk to
  the hub AT ALL; the v3.2.6 gate then restricts non-local callers to
  the print surface. The hub PC itself always passes both.

---

## POST /ipp/print — IPP network printer endpoint *(v2.9.0, no token)*

The hub is a real IPP printer. Binary IPP/1.1 bodies only (this is what
Windows / phone print services send - do not call it by hand unless you
speak IPP):

- `Get-Printer-Attributes (0x000B)` → printer-state, make-and-model
  `AdvPrint Pro <version> (virtual)`, document formats
  `application/pdf`, `image/jpeg`, `application/octet-stream`.
- `Print-Job (0x0002)` → routes the document by content:
  `%PDF` → the normal PDF pipeline (queue, History, audit, reprint);
  JPEG → single-page PDF (DCTDecode); PostScript / PCL / ESC/POS / ZPL
  → RAW passthrough to the selected printer. Answers `successful-ok`
  with `job-id` / `job-state`, or
  `client-error-document-format-not-supported`.
- `Validate-Job (0x0004)` → `successful-ok`.
- Anything else → `server-error-operation-not-supported (0x040F)`;
  unparseable body → `client-error-bad-request (0x0400)`.

The printer URL for the "Add a printer" dialogs is
`http://<lan-ip>:9235/ipp/print` (shown on the dashboard LAN card with
a QR: `GET /qr?kind=ipp`). IPP needs no token - it is a printer
protocol - but it only accepts print data, is bounded by the same size
limit as uploads, every job is audited with the source IP, and it can
be turned off with `"ipp_printer": false` (config.json or
`POST /config`). Browsers opening the URL with GET get a how-to page.

### RAW JetDirect printer port - TCP 9100 *(v2.9.0, no token)*

While LAN sharing is ON, the hub also listens on TCP 9100 (config
`raw_printer_port`, 0 = off) and speaks plain JetDirect: open a socket,
stream the bytes, close. Windows "Add a printer using TCP/IP address"
(device type *Generic Network Card*) and label/receipt apps use this.
Payload routing is the same as IPP. The listener binds the PC's LAN IP
(never 0.0.0.0), follows `share_lan`, rebinds on DHCP changes and stops
when LAN sharing is turned off.

### Print destination - default / selected / IP printer *(v2.9.0)*

The hub routes every job (local API, extension, send portal, IPP, RAW)
to the configured destination - ANY printer:

| key | meaning |
| --- | --- |
| `dest_mode` | `"default"` = OS default printer &middot; `"selected"` = the printer named in `printer` &middot; `"ip"` = forward to the upstream IP printer &middot; `""` = legacy auto (selected when `printer` is set, else default) |
| `ip_printer_host` | upstream network printer IP / hostname |
| `ip_printer_port` | 0 = protocol default (RAW 9100 / IPP 631) |
| `ip_printer_proto` | `"raw"` (JetDirect: stream the bytes) or `"ipp"` (IPP 1.1 Print-Job to `/ipp/print`, `application/pdf`, `copies` supported) |

- A per-job `printer` name (body/query of `/print`, extension,
  printer groups) always wins and is always local.
- The queue honours the destination: with `dest_mode:"ip"` the hold
  check probes the IP printer's TCP reachability (the job is HELD with
  "IP printer x.x.x.x:9100 is unreachable" while it is down), the
  virtual-PDF-printer save path is skipped, and the instant
  (queue-off) path routes the same way.
- `POST /ip-printer/test` *(token)* - body `{"host": "192.168.1.50",
  "port": 0, "proto": "raw"}` (port/proto optional - falls back to the
  saved config) &rarr; `{"ok": true, "state": "ready", "ms": 12,
  "target": "192.168.1.50:9100 (raw)"}`. Test BEFORE saving - the
  dashboard "Print destination" card has the same button.
- `/health` adds `dest_mode`, `selected_printer`, `dest_display`,
  `ip_printer` and the derived **`ip_printer_mode`** flag (LAN sharing
  ON + IPP/RAW listener = this PC is addable as a network printer by
  any PC or phone, and every job prints to the chosen destination).

---

## GET /health *(no token)*

```json
{
  "ok": true,
  "app": "AdvPrint Pro",
  "version": "1.0.0",
  "os": "windows",
  "default_printer": "HP LaserJet Pro",
  "sumatra_found": true,
  "browser_found": true,
  "paused": false,
  "pending": 0,
  "jobs_today": 12,
  "token_set": true
}
```

---

## GET /printers

```json
{ "ok": true,
  "printers": [ {"name": "HP LaserJet Pro", "is_default": true},
                {"name": "XP-80C Thermal", "is_default": false} ],
  "default": "HP LaserJet Pro" }
```

---

## POST /printers/set-default (v3.2.5)

**Actually sets the OS default printer** (the v3.2.4-and-older "Set
Default" button only saved the hub config key - Windows kept its own
default and the "let Windows manage my default printer" feature flipped
it back). Body: `{"printer": "<name>"}` (`default_printer` also
accepted).

Windows: disables the auto-manage feature first
(`HKCU\...\Windows\LegacyDefaultPrinterMode = 1`, per-user, no UAC),
then `WScript.Network.SetDefaultPrinter`, then reads the default back
and only reports success when it verifies. Unix: `lpoptions -d <name>`.
The hub destination key (`printer`) stays in sync; every call is
audit-logged (`printers.set_default`).

```json
// 200 - verified
{ "ok": true, "default": "HP LaserJet Pro", "printer": "HP LaserJet Pro",
  "detail": "Windows default printer is now 'HP LaserJet Pro' (auto-manage disabled: LegacyDefaultPrinterMode=1)" }
// 200 - honest failure (unknown printer, OS refused)
{ "ok": false, "default": "…", "error": "lpoptions: Unknown destination X" }
```

---

## POST /autostart (v3.2.5 - the REAL state)

`{"enabled": true|false}` writes/removes the logon autostart entry
(Windows: `shell:startup\AdvPrint Pro.lnk` - the same shortcut the tray
icon and Task Manager → Startup apps show; Linux: XDG
`~/.config/autostart/advprint-pro.desktop`). Response:
`{"ok":true,"enabled":<real state>,"path":"…"}`. The health snapshot is
rebuilt immediately, so `/health` → `"autostart": true|false` always
mirrors the real file state (this is what the console Settings switch
now reads and writes).

---

## POST /print

One of the payload sources is required. Common optional fields: `title`, `printer` (empty = default), `copies` (1–50), `source` (free tag shown in history), `destination` (`"printer"` default or `"file"` to save as PDF without printing).

| Source field | Meaning | Notes |
|---|---|---|
| `raw_base64` | pre-built ESC/POS/ZPL/PCL bytes | becomes a `raw` job (winspool RAW / `lp -o raw`) |
| `text` + `lang: escpos\|zpl` | raw receipt/label printing | `zpl` = verbatim `^XA…^XZ` (latin-1); `escpos` = marker builder |
| `pdf_base64` | Raw PDF bytes, base64 | Must start with `%PDF-` |
| `pdf_url` | Download a PDF | Max 25 MB, must be a real PDF, private-address guard |
| `image_base64` | JPEG bytes, base64 | Wrapped to PDF (`paper: a4|thermal`, `landscape`) |
| `html` | HTML string | Rendered by headless Chrome/Edge (max 2 concurrent) |
| `page_url` | URL of a page | Rendered by headless Chrome/Edge, private-address guard |
| `text` | Plain text | `paper:"thermal"` → 80 mm roll; `paper:"a4"` → A4. Markers: `#big `, `|center| ` |

**Every print option** (works in JSON, on the query string, and in
`window.advprint.print()` — the full annotated reference with worked
examples lives in [`DEVELOPER-API.md`](DEVELOPER-API.md)):

| Option | Values | Default |
|---|---|---|
| `priority` | 1 (urgent) … 9 (low) — the FIFO prints 1 first | 5 |
| `pages` | `"1-3,5"` · `odd` · `even` | all |
| `per_sheet` | 1 2 4 6 9 16 (n-up, CUPS) | 1 |
| `quality` | `draft` `normal` `high` · `"600"` · `"600dpi"` | driver |
| `dpi` | 72–2400 (wins over `quality`) | — |
| `scale_pct` / `margin_mm` | 25–400 % / mm (html+text renders) | — |
| `duplex` | `simplex` `duplex` `duplexlong` `duplexshort` | driver |
| `paper_size` / `orientation` / `tray` | A4… / landscape / CUPS tray | driver |
| `profile` | named hub print profile (paper/tray/duplex/copies/printer) | — |
| `queue` | `false` = instant print in its own thread (parallel; offline printer → auto-queued) | `true` |
| `run_at` | ISO datetime or `+Ns/+Nm/+Nh/+Nd` | now |
| `dedupe` | `false` allows identical repeats inside the window | `true` (5 min) |
| `reason` / `watermark` / `watermark_text` | audit reason / PDF stamp + text (max 24, default `REPRINT`) | — |

```bash
curl -X POST http://127.0.0.1:9235/print \
  -H "X-AdvPrint-Token: $TOKEN" -H "Content-Type: application/json" \
  -d '{"pdf_base64":"JVBERi0...","title":"Invoice 42","printer":"HP LaserJet Pro","copies":2}'
```

Response: `{"ok": true, "job_id": 17, "kind": "a4", "copies": 2, "destination": "printer", "message": "queued to printer"}`

### Raw binary PDF — no base64 (fastest path)

POST the PDF bytes **directly** with `Content-Type: application/pdf` — no base64 encode, no JSON, no +33% size overhead. Parameters ride the **query string** (`title`, `printer`, `copies`, `destination`, `paper`, `token` also accepted as query param).

```bash
curl -X POST "http://127.0.0.1:9235/print?title=Lab%20report&copies=1" \
  -H "X-AdvPrint-Token: $TOKEN" \
  -H "Content-Type: application/pdf" \
  --data-binary @report.pdf
```

**Laravel (mPDF, zero encoding):**

```php
Http::withHeaders(['X-AdvPrint-Token' => '$TOKEN'])
    ->withBody($pdf->output(), 'application/pdf')
    ->post('http://127.0.0.1:9235/print?title=' . urlencode('Lab report 197253'));
```

**Laravel multipart (`Http::attach`)** — file field `pdf`/`file`, text fields become parameters:

```php
Http::withHeaders(['X-AdvPrint-Token' => '$TOKEN'])
    ->attach('pdf', $pdf->output(), 'report.pdf')
    ->post('http://127.0.0.1:9235/print', ['title' => 'Lab report 197253']);
```

**No bytes at all — `pdf_url`:** the hub downloads the PDF itself (max 25 MB). For login-protected Laravel routes use a signed URL: `URL::temporarySignedRoute('reports.pdf', now()->addMinutes(5), [...])`.

Raw limits: max 25 MB, body must start with `%PDF-`; anything else → `400`.

### Destination "file" — save as PDF, no paper

Add `"destination": "file"` (or set `printer` to the extension alias `"__file__"`) and the hub **saves the rendered PDF into a folder instead of printing** — no dialog, no paper, no queue. Default folder: `~/Downloads/AdvPrint` (override with `ADVPRINT_FILE_DIR`).

```bash
curl -X POST http://127.0.0.1:9235/print \
  -H "X-AdvPrint-Token: $TOKEN" -H "Content-Type: application/json" \
  -d '{"text":"Daily summary","paper":"a4","title":"summary","destination":"file"}'
```

Response: `{"ok": true, "job_id": 18, "kind": "a4", "destination": "file", "status": "saved", "file": "/home/me/Downloads/AdvPrint/summary-20240101-120000.pdf", "url_path": "/jobs/18/file", "message": "saved as PDF file - no paper used"}`

The job appears in history with status `saved`; download it any time via `GET /jobs/18/file`, or print it later with `POST /jobs/18/reprint` (goes to the OS default printer).

Errors: `400` bad payload · `401` bad token · `500` render failure (html/page).

## GET /print/zpl — print a label by hitting ONE URL *(v3.5.37)*

A plain browser link / QR code / `redirect()` that prints a ZPL label
instantly — no headers needed, the token rides the query string (every
GET endpoint accepts `?token=`). Aliases: `/print/label`,
`/api/print/zpl`, `/api/print/label`.

```
GET /print/zpl?text=<urlencoded ^XA...^XZ>&token=<hub token>
GET /print/zpl?url=<a .zpl / plain-text URL>&token=<hub token>
```

| Param | Meaning | Default |
|---|---|---|
| `text` / `zpl` | the ZPL itself (urlencoded, max 256 KB) | — |
| `url` | a `http(s)` URL the hub downloads (SAME SSRF guard as `pdf_url`, redirects re-guarded on every hop, max 256 KB) | — |
| `printer` | exact installed printer name (unknown name → `400` with the installed list) | OS default |
| `title` | history title | `ZPL label` |
| `copies` | 1–50 | 1 |
| `priority` | 1–9 | 5 |
| `queue` | `true` = FIFO; anything else = **instant** (own thread, queue mode off) | instant |
| `dedupe` | `false` allows identical repeats inside the 5-min window | `true` |

```bash
curl "http://127.0.0.1:9235/print/zpl?text=%5EXA%5EPW399%5ELL203%5EXZ&title=Sample+label&token=$TOKEN"
```

Response: `{"ok": true, "job_id": 30, "kind": "raw", "lang": "zpl", "copies": 1, "destination": "printer", "printer": "(default printer)", "duplicate": false, "queue_mode": false, "instant": true, "auto_queued": false, "status": "printing", "message": "printing immediately (queue mode off)"}`

Errors: `400` no text/url, empty payload, unknown printer, bad/guarded URL · `401` bad token · `413` payload too large · `502` the label URL could not be downloaded.

The complete Laravel recipes (routes, controller, JS, `.zpl` file URLs,
rule patterns) live in [`LARAVEL-ZPL-PRINTING.md`](LARAVEL-ZPL-PRINTING.md)
and in the shipped `laravel/` kit.

## POST /print/combo — receipt PDF + ZPL label at the same time *(v3.5.37)*

ONE request, TWO printers, the SAME moment: the lab receipt PDF goes to
the laser while the sample label goes to the Zebra. Both jobs print
IMMEDIATELY in their own threads (queue mode off by default; `queue:
true` sends both through the FIFO). Aliases: `/api/print/combo`.
Auth exactly like `POST /print` (the `X-AdvPrint-Token` header).

```json
{
  "receipt": {"pdf_base64": "JVBERi0...", "printer": "HP Laser 103 107 108",
               "title": "Lab receipt", "copies": 1},
  "label":   {"text": "^XA\n^PW399\n...^XZ",
              "printer": "ZDesigner ZD230-203dpi ZPL",
              "title": "Sample label", "copies": 1}
}
```

| Field | Meaning |
|---|---|
| `receipt.pdf_base64` / `receipt.pdf_url` / a multipart `pdf` file | the PDF (must start with `%PDF-`, max 25 MB) |
| `receipt.printer` / `receipt.title` / `receipt.copies` / `receipt.priority` / `receipt.kind` (`a4`\|`thermal`) | receipt job options (top-level fallbacks: `printer`, `title`, `copies`, `kind`) |
| `label.text` / `label.raw_base64` (flat aliases: `label_text`, `zpl`) | the ZPL (latin-1, verbatim `^XA…^XZ`) |
| `label.printer` / `label.title` / `label.copies` / `label.priority` | label job options (flat aliases: `label_printer`, `label_title`, `label_copies`) |
| `queue` | `true` = FIFO both; anything else = instant both |

**Multipart** (Laravel `Http::attach('pdf', $bytes)`): file field `pdf`
+ the text fields `label_text` / `label_printer` / `label_title` /
`label_copies` / `printer` / `title`.

Both halves are validated BEFORE one job fires — a missing or broken
half answers `400` with the exact fix, never a half-printed combo.

Response:

```json
{"ok": true, "combo": true,
 "receipt": {"ok": true, "job_id": 30, "kind": "a4", "copies": 1,
              "printer": "HP Laser 103 107 108", "duplicate": false},
 "label":   {"ok": true, "job_id": 31, "kind": "raw", "lang": "zpl",
              "copies": 1, "printer": "ZDesigner ZD230-203dpi ZPL",
              "duplicate": false},
 "queue_mode": false, "instant": true, "status": "printing",
 "message": "receipt + label submitted - both printers run at the same time"}
```

Errors: `400` a half missing / not a PDF / unknown printer · `401` bad token · `413` PDF too large.

---

## Queue control

| Endpoint | Effect |
|---|---|
| `GET /queue` | `{"ok":true,"paused":false,"pending":2,"current":{...job...}}` |
| `POST /queue/pause` | Worker stops taking jobs (already-running job finishes) |
| `POST /queue/resume` | Worker continues; queued jobs print in FIFO order |
| `POST /queue/clear` | **v3.2.6** Cancels every live job (queued/held/scheduled/printing) AND removes all terminal rows - the queue and history come back empty. With `{"finished": true}` it deletes finished rows only (alias of `/history/clear`). **Local-only** (see the security gate) |

The queue is **DB-driven** (SQLite): pending jobs survive hub restarts, and jobs stuck in `printing` after a crash are re-queued at startup.

---

## Jobs & history

| Endpoint | Meaning |
|---|---|
| `GET /jobs?limit=100` | Last N jobs (newest first). Statuses: `queued printing printed saved failed canceled` |
| `GET /jobs/{id}/file` | Download the original PDF of a job. **v3.5.13:** `?view=1` opens a LOCKED HTML preview that never prints (window.print overridden, Ctrl+P / Cmd+P intercepted, PDF embedded - external PDF handlers are never invoked); `?raw=1` serves the original PDF inline without the lock; no parameter = attachment download |
| `POST /jobs/{id}/reprint` | Queue an exact copy of the job |
| `POST /jobs/{id}/cancel` | Cancel a queued job; if it is printing, the print process is killed |
| `GET /dropzone` | **v2.8.0** DropZone status (enabled, folder, waiting/done counts) |
| `POST /dropzone/open` | **v2.8.0** Open the DropZone folder on the hub PC (loopback only) |
| `GET /send` | **v2.8.0** The send portal page (upload a PDF from any device; token required) |
| `POST /send` | **v2.8.0** Upload + print a PDF (`multipart -F file=@x.pdf`, `application/pdf` body, or JSON `pdf_base64`) |
| `GET /qr` | **v2.8.1** QR code as SVG (`kind=send` = phone upload URL, `kind=invite` = PC invite link, `kind=ipp` = v2.9 printer URL; token required) |
| `GET /connect` | **v2.8.1** One-click invite landing page (`?t=<hub-token>&n=<PC-name>`; validates its own token) |
| `POST /peer-connect` | **v2.8.1** Auto-add a LAN peer from an invite (loopback + Origin-validated form POST; no token by design) |
| `GET /lan/selftest` | **v2.8.2** Server-side LAN check: the hub connects to its own LAN URL and reports PASS/FAIL with the reason (token required) |
| `POST /firewall/allow` | **v2.8.2** One-click Windows firewall rule for the hub port (loopback-only; triggers one UAC prompt) |
| `GET /lan/selftest` | **v2.8.2** Server-side LAN check: the hub connects to its own LAN URL and reports PASS/FAIL with the reason (token required) |
| `POST /firewall/allow` | **v2.8.2** One-click Windows firewall rule for the hub port (loopback-only; triggers one UAC prompt) |
| `POST /config` (share_lan) | **v2.8.2** now applies LIVE - the response carries `"lan":{"rebound":true,"lan_error":null}` once the LAN listener is already serving |
| `POST /config` (share_lan) | **v2.8.2** now applies LIVE - the response carries `"lan":{"rebound":true,"lan_error":null}` once the LAN listener is already serving |
| `POST /restart` | **v2.8.0** Restart the hub cleanly (it relaunches itself; queued jobs are kept) |
| `POST /jobs/bulk-reprint` | **v2.7.0** Reprint many jobs in one call |
| `POST /history/clear` | **v2.7.0** Delete every FINISHED job from the history (waiting jobs untouched). **Local-only** (see the security gate) |

### POST /send (v2.8.0) - print WITHOUT the extension
```bash
curl -X POST -H "X-AdvPrint-Token: $TOKEN" -F "file=@report.pdf" \
     "http://127.0.0.1:9235/send?title=Lab report"
# or raw body:
curl -X POST -H "X-AdvPrint-Token: $TOKEN" -H "Content-Type: application/pdf" \
     --data-binary @report.pdf "http://127.0.0.1:9235/send"
```
Accepts multipart (`file`/`pdf` field), a raw `application/pdf` body or JSON
`{"pdf_base64": "..."}`. Only real PDFs are accepted (25 MB cap). The job is
queued on the hub's printers exactly like any other job - `source: "send"`.

### GET /dropzone + POST /dropzone/open (v2.8.0)
`GET` returns `{"ok":true,"enabled":true,"dir":"...","waiting":0,"done":2,
"delete":false,"custom_dir":"","is_default":true}`. Change the settings with
`POST /config {"drop_enabled":true,"drop_dir":"C:\\Drop","drop_delete":false}`.
Every PDF that lands in the watched folder is printed and moved to `done\`
(or deleted when `drop_delete` is true) - this is the "MS Word style"
print path for apps without the extension.

### POST /restart (v2.8.0)
The hub relaunches ITSELF as a new process (the new process waits for the
old listener to release the port). Queued jobs, settings and history are
kept. The tray menu (Restart hub), AdvPrint Tool [14] and the dashboard
button all use this endpoint.

### GET /qr (v2.8.1) - QR code as SVG
```bash
curl -H "X-AdvPrint-Token: $TOKEN" \
     "http://127.0.0.1:9235/qr?kind=send" -o send-qr.svg
```
`kind=ipp` (v2.9.0) encodes the IPP printer URL
`http://<lan-ip>:9235/ipp/print` for the other PC's "Add a printer" dialog.
`kind=send` (default) encodes `http://<lan-ip>:9235/send?token=...` so any
phone on the Wi-Fi can scan it and upload a PDF through the Send portal;
`kind=invite` encodes `http://<lan-ip>:9235/connect?t=...&n=<hostname>` for
the one-click PC invite. The QR is generated by a pure-stdlib encoder
embedded in the hub (verified bit-exact against an independent
implementation) - no internet access is ever made. Answer is
`image/svg+xml` with `Cache-Control: no-store`.

### GET /connect + POST /peer-connect (v2.8.1) - one-click LAN invite
The hub PC's dashboard LAN card offers **Copy invite link**
(`http://<ip>:9235/connect?t=<hub-token>&n=<PC-name>`). Opened on the
OTHER PC, `/connect` serves a confirmation page; its button form-POSTs
to the OTHER PC's own hub at `http://127.0.0.1:9235/peer-connect` with
`url`, `token`, `name`, `confirm=1`. The receiving hub saves the peer
into `config.json` (`peer_hubs`, dedupe by URL), health-probes it and
replies with a success page.

Guards on `/peer-connect` (it works WITHOUT the receiving hub's token by
design): loopback requests only; a browser `Origin` header, when present,
must equal the peer URL being added (blocks drive-by CSRF); the peer URL
must be a private-LAN http(s) address; GET never mutates anything. Audit:
`peer.invite` / `peer.connected` / `peer.connect.denied`.

### POST /jobs/bulk-reprint (v2.7.0)

Body: either `{"ids":[12,13,14]}` (History tab "Reprint selected") or
`{"scope":"not_printed","limit":500}` (every `failed` / `dead` /
`canceled` job — "Reprint all non-printed"). Optional `reason`,
`watermark`, `watermark_text`, `printer` ride along exactly like the
single-job reprint. Per-job problems never abort the batch:

```json
{"ok":true,"queued":2,"skipped":1,
 "results":[{"id":12,"ok":true,"job_id":41},
            {"id":13,"ok":false,"error":"original file no longer stored"}]}
```

### POST /history/clear (v2.7.0)

Deletes every FINISHED job (`printed / failed / dead / canceled /
forwarded / saved`). Waiting jobs (`queued / printing / held /
scheduled`) are NEVER touched — clearing the history can not cancel a
real print. Audited as `history.cleared`.

```json
{"ok":true,"deleted":37,"message":"37 finished job(s) removed from the history"}
```

---

## GET /testprint?kind=a4|thermal

Queue a built-in test page/receipt. No body needed.

---

## CLI equivalents

```
python hub/advprint.py serve          # start (default command)
python hub/advprint.py testprint a4   # test page
python hub/advprint.py printers       # list printers
python hub/advprint.py history 20     # last 20 jobs
python hub/advprint.py reprint 17     # reprint job 17
python hub/advprint.py queue          # paused? pending? current?
python hub/advprint.py doctor         # environment self-check
```

## Browser fallback form

Strict CSP environments can POST `application/x-www-form-urlencoded` with a single field `payload` containing the JSON — same endpoints, same responses.

---

## v2.4.0 — debug, instant print, held jobs

### GET /debug?token=...
Full diagnostics — answers "why is it not printing?" in one JSON:
`version`, `uptime_s`, `worker_alive`, `paused`, `hold_offline`,
`instant_auto_queue`, `token` (masked), `printers[]` (name+status),
`default_printer`, `sumatra_found`, `sumatra_path`,
`sumatra_searched[]` (every path checked, when not found), `db`
(by_status, queue_size, success_rate, printed_7d, failed_7d),
`recent_jobs[]`, `problems[]` (level/check/message/fix),
`client_reports[]` (browser-side errors, when debug is on).

### GET /dashboard?token=...
The LIVE debug & test tool (HTML, open in a browser): send a real test
print to any printer, watch every status change live, final verdict
REAL PRINTER HIT / saved / held / failed (+fix). Release held jobs,
pause/resume, settings toggles.

### GET /audit?token=...[&limit=100]
Audit trail (SQLite, survives restarts). Events: `print.submitted`
(actor/site/ip/doc_hash), `print.held`, `print.requeued`, `print.saved`,
`auth.failed` (attempt counter), `config.changed`, `queue.paused`,
`queue.resumed`.

### GET /config?token=... · POST /config
Live settings, persisted to `<data dir>/config.json`.
POST body (header auth as usual): `{"debug":true, "hold_offline":true,
"instant_auto_queue":true, "sumatra_path":"C:\\...\\SumatraPDF.exe",
"file_dir":"D:\\pdfs", "printer":"", "token_header_only":true}`.
Response: `{"ok":true,"changed":["debug"]}`. Every change is audit-logged.

### POST /client/report
Browser-side error reports (extension sends them when Debug is on).
Body: `{"level":"error","message":"...","url":"https://..."}`.
Shown in `/debug` → `client_reports[]` and the dashboard.

### Instant / direct print
`POST /print` accepts `instant:true` or `mode:"instant"` — the job jumps
the queue (priority dispatch). If no printer is ready it auto-falls back
to the normal queue (`instant_auto_queue`), response then contains
`"auto_queued": true`. The job is never lost.

### Held jobs (hold_offline)
Jobs for an offline printer are parked as `held` with `held_reason`
(a watcher releases them when the printer is ready). Force-print:
`POST /jobs/{id}/release` (single) · `POST /jobs/release_all` (all).
`GET /jobs/{id}` returns one job (used by the live watcher).

### Virtual PDF printers
Printing to "Microsoft Print to PDF" is auto-routed to a direct PDF save
(status `saved`, `file` = full path) — no renderer, no Save-As dialog,
works with no physical printer installed.

## v3.4.7 — configurable hub port, strict LAN share, rule testing

### The hub port is configurable
`port` is a normal config key now (default **9235**). Change it in the
ONE UI → Settings → HUB PORT, with `python advprint.py port 9300`, or by
editing `config.json`. Validation: 1024–65535, and 631 / 5353 / 9100 are
refused (the hub's own IPP mirror, mDNS and RAW listener). The env
`ADVPRINT_PORT` still wins over config.json. The listener rebinds on the
next restart; `POST /config {"port": ...}` answers with `"restart": true`
and a note. If the port is busy at boot, hub.log prints every way to move
the hub to a free one.

### GET /lan/hits — strict LAN share hit list
Recorded while `lan_strict` is ON (config key, default false): every
distinct client IP that touches the hub, allowed or refused.
`{"ok":true,"strict":true,"allowed":["10.26.94.100"],"hits":[
 {"ip":"10.26.94.206","count":42,"first":"...","last":"...","allowed":true},
 {"ip":"10.26.94.77","count":3,"first":"...","last":"...","allowed":false}]}`
Newest first, capped at 128 addresses. Loopback is recorded as allowed.

### POST /lan/allow — one-click allow / remove
Body: `{"ip":"10.26.94.77"}` (or `{"ip":"10.26.94.0/24"}`,
`{"ip":"10.26.*"}`) appends to `allowed_ips` — if the list was `["*"]` it
is REPLACED, which locks the hub down to real entries (the response says
so). Body `{"ip":"...","remove":true}` takes the entry off again.
`127.0.0.1` is always allowed and refused as an argument.

### POST /lan/hits/clear
Forgets every recorded hit. `{"ok":true,"hits":[]}`.

### POST /rules/test + GET /rules/test?url=... — which rule would fire?
Evaluates `rules_mirror` with the SAME semantics as the browser extension
(glob / regex / contains, top to bottom, first match wins, `on`/`enabled`
respected, optional title/kind filters). Body:
`{"url":"https://www.htncr.org/lab/sample/203182","kind":"zpl"}`
(`kind` and `title` optional). Answer when a rule matches:
`{"ok":true,"matched":true,"total_rules":3,"rule":{"name":"Sample label
ZPL","pattern":"htncr\\.org/lab/sample/\\d+$","type":"regex","printer":
"Zebra GK420d","action":"raw","copies":1,"paper":""},"printer":"Zebra
GK420d","note":"rule matched - ..."}`; when none matches:
`{"ok":true,"matched":false,"printer":"OS default printer","note":
"no rule matched - ..."}`. Nothing is printed by this endpoint.
`rules_mirror` entries now keep their `type` field
(`"glob" | "regex" | "contains"`; default `glob`).
See `docs/PRINT-RULES-RECIPES.md` for the full URL recipes guide.

### GET /api/local-token (v3.5.31)

Read THIS PC's own hub token without opening config.json - loopback
only. On the hub PC:

    curl http://127.0.0.1:9235/api/local-token

Answers:

    {"ok": true, "token": "...", "token_fp": "1a2b3c4d",
     "config_file": "C:\\Users\\me\\AppData\\Local\\AdvPrintPro\\config.json",
     "dashboard": "http://127.0.0.1:9235/dashboard?token=...",
     "version": "3.5.37"}

- `token` - the CURRENT hub token (the one the extension's Options
  page needs).
- `token_fp` - `sha256(token)`, first 8 hex - the ONE identity shown
  by `/health`, every 401 hint, the second-instance boot guard,
  `token` / `doctor` and the extension. The same 8 chars on both
  sides = the same token.
- Any request NOT from 127.0.0.1 answers `403` with
  `loopback only - run this on the hub PC` - the token never leaves
  the hub PC through this endpoint.
- No hub token is required for this call (the call IS the token
  reader); it is loopback-restricted instead.

### /health - `token_fp` + `hub_fw` (v3.5.31 / v3.5.32)

`GET /health` (no token needed) additionally carries:

- `token_fp` - the fingerprint above, so any surface can verify it
  talks to the hub it thinks it talks to.
- `config_file` - the ONE config.json this hub reads.
- `hub_fw` - v3.5.32 THE LAN FIX: the Windows inbound TCP rule state
  for the hub port (`true` = other devices can connect, `false` =
  Windows Firewall BLOCKS them - the console LAN tab shows the
  one-click UAC fix, `FIX-FIREWALL.bat` re-adds the rule offline;
  `null` off-Windows).
- `hub_mdns_fw` - the mDNS UDP 5353 rule state (name resolution).
