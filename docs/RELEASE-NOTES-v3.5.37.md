# AdvPrint Pro v3.5.37 - THE URL-PRINT RELEASE

**ONE URL PRINTS THE LABEL · RECEIPT PDF + ZPL LABEL AT THE SAME TIME ·
ZEBRA BROWSER PRINT STOPS FIGHTING OVER PORT 9100 · THE LARAVEL KIT**

Base: v3.5.36 (THE RAW-SPOOL FIX). The owner: "hor my any areare
specific url to hit and print through zpl please jsujjext rule and js
script laravel url and controller code how managed any where just click
buton to print zpl through AdvPrintjpl on rule url pattern creating
also, priview page work ,it needed my extra option any web button hit
and generate zpl to print specific one or multiple lavel print, some so
when lab receipt print using specific pdf same time zpl to another
print lavel same time. how i managege those situations .zebra browser
print driver not run same time 9100 prort used same time it create a
probelm also also solvethis probelm".

Starting state: with v3.5.36 the labels really print again (the owner's
own history shows #28, #29, #30, #31 Sample label → ZDesigner
ZD230-203dpi ZPL → **PRINTED**). v3.5.37 builds the URL layer on top of
that working base.

## 1. GET /print/zpl — THE ONE-URL PRINT

A plain browser link, a QR code, a `window.open` or a Laravel
`redirect()` now prints a ZPL label instantly — no headers needed, the
token rides the query string (every GET endpoint already accepted it,
browsers cannot send headers):

```
GET /print/zpl?text=<urlencoded ^XA...^XZ>&token=<hub token>
GET /print/zpl?url=<a .zpl / plain-text URL>&token=<hub token>
```

- Aliases: `/print/label`, `/api/print/zpl`, `/api/print/label`.
- `?url=` downloads the label from the Laravel app (long labels stay
  out of the URL) with the SAME SSRF guard as `pdf_url` — public
  http(s) only, EVERY redirect hop re-guarded, 256 KB cap.
- `&printer=` is validated against the installed list — an unknown name
  answers `400` with the exact installed names, never a silent DEAD row.
- `&title=` / `&copies=1..50` / `&priority=1..9` / `&queue=true` (FIFO
  instead of instant) / `&dedupe=false` supported.
- Default = queue mode OFF: the label prints IMMEDIATELY in its own
  thread, exactly like the page bridge; the response is the familiar
  `{ok, job_id, status:"printing", kind:"raw", lang:"zpl", ...}`.
- Audited: every URL print lands in the audit trail with the size and
  the copies.

## 2. POST /print/combo — RECEIPT PDF + ZPL LABEL AT THE SAME TIME

The lab receipt goes to the laser while the sample label goes to the
Zebra — ONE request, both jobs print IMMEDIATELY in their OWN threads
(queue mode off by default, `queue:true` sends both through the FIFO):

```json
{"receipt": {"pdf_base64": "...", "printer": "HP Laser 103 107 108",
              "title": "Lab receipt"},
 "label":   {"text": "^XA...^XZ",
             "printer": "ZDesigner ZD230-203dpi ZPL",
             "title": "Sample label"}}
```

- JSON, multipart (`Http::attach('pdf', $bytes)` + `label_text` /
  `label_printer` fields) and flat aliases (`zpl`, `label_text`) all
  accepted; `receipt.pdf_url` lets the hub download the receipt itself
  (same guard as `pdf_url`).
- BOTH halves are validated BEFORE one job fires — a missing or broken
  half answers 400 with the exact fix, never a half-printed combo.
- The response carries BOTH job ids (`receipt.job_id`, `label.job_id`)
  and the audit trail keeps one row tying the pair together.
- Aliases: `/api/print/combo`. Auth exactly like `POST /print`.

## 3. THE ZEBRA 9100 FIX

Zebra Browser Print (Zebra's own driver companion) also listens on
localhost:9100 — before this release whichever app started second lost
the bind, and the owner saw "zebra browser print driver not run same
time, 9100 port used same time". The hub's own RAW/ZPL label printing
NEVER used that listener (labels go through the Windows spooler), so
instead of fighting:

- The JetDirect listener now walks **9100 → 9101 → 9102**
  (`raw_printer_fallback`, default ON) and takes the first FREE port;
  the boot log names the cause:
  `port 9100 is used by another program on this PC (Zebra Browser Print
  listens on 9100 too) - the JetDirect printer port moved to 9101; ...
  Zebra Browser Print and AdvPrint Pro now run side by side`.
- `/health` reports the ACTUAL port (`raw_printer_port`) next to the
  configured one (new `raw_port_configured`); the dashboard RAW chip and
  the LAN card show a readable "moved from 9100 - Zebra Browser Print
  uses it" note.
- `firewall_allow` (the one-click UAC firewall helper) opens 9101/9102
  as well, so the moved JetDirect port still answers from the LAN.
- `raw_printer_port: 0` in config.json switches the listener off
  entirely for hubs that never want the JetDirect surface.
- VERIFIED LIVE: with 9100 occupied, a fresh hub boots with
  `raw_active: true`, `raw_printer_port: 9101`,
  `raw_addrs: ['[::]:9101', '21.0.9.52:9101']`.

## 4. THE LARAVEL KIT (ships in the tree under `laravel/`)

- `config/advprint.php` — hub URL + token + printers via `.env`.
- `routes/advprint.php` — the URL-pattern routes: `POST lab/print/label`
  (one or MANY tubes), `POST lab/print/receipt-and-label` (the combo),
  `GET lab/print/label/{tube}/redirect` (one-click), `GET
  lab/print/label/{tube}.zpl` (the `.zpl` file for `?url=`), `GET
  lab/print/printers`.
- `app/Http/Controllers/AdvPrintController.php` — every flow above,
  token stays on the server (`X-AdvPrint-Token` header).
- `app/Services/AdvPrintZpl.php` — ONE label builder for the
  sample-collection tubes (name / age+gender / Code-128 barcode / tube
  code, `^PW399 ^LL203` @ 203 dpi) with `^` `~` `\` injection escaping.
- `resources/js/advprint.js` — the browser helper: `printZpl`,
  `printLabels` (one hub job per tube), `printCombo`,
  `oneClick` (link = print), `status`, `printers`.
- `demo/labels.blade.php` — working demo buttons (one label / many
  labels / receipt+label / one-URL link).
- Full recipes: `docs/LARAVEL-ZPL-PRINTING.md`; API reference:
  `docs/API.md` (new sections for both endpoints).

## 5. THE LARAVEL ZPL KIT ZIP

`AdvPrint-Laravel-ZPL-Kit.zip` (also in the release) contains exactly
the `laravel/` folder + the guide, ready to drop into the lab app.

## Verification (this release was smoke-tested before packing)

- `GET /print/zpl?text=...` (no token → 401; with token → job created,
  instant) — live-tested.
- `GET /print/zpl?url=...` — the hub downloaded a served `.zpl` file and
  printed it (job #6, 100 B); loopback URLs correctly refused by the
  SSRF guard with the `pdf_url_allowed_hosts` hint — live-tested.
- `POST /print/combo` JSON + multipart → both job ids returned
  (`receipt.kind:"a4"`, `label.kind:"raw"`); missing label half →
  `400 "combo label half is missing - send label.text (^XA...^XZ) or
  label.raw_base64"`; non-PDF receipt → `400 "combo receipt is not a
  PDF"` — live-tested.
- Zebra 9100 fallback — live-tested (second hub moved to 9101 with the
  readable log + health fields).
- `python -m py_compile` clean on BOTH `advprint.py` twins; console
  re-embedded; twins byte-identical.

## Carried from v3.5.36

Everything: THE RAW-SPOOL FIX (real DOCINFO1 prototype +
RawSpoolSetupError setup-phase retry), the dead-history reason column,
the center status fix (active-hub probe, options page follows the
active hub), LAN cross-PC access, fleet/center mode, ONE UI console,
IPP 631 + RAW 9100 + fast print, rules engine + /rules/test.

- Extension version: **3.5.37** (version-surface bump only — the fix is
  hub-side; the hub serves the matching zip/CRX).
- Files changed: `tool/unix/hub/advprint.py`,
  `tool/windows/portable/hub/advprint.py` (twins),
  `tool/*/hub/console.html`, `tool/*/hub/gui_app.py`,
  `run_hub.bat`, `run_hub.sh`, `FIX-FIREWALL.bat`, `installer/setup.nsi`,
  `extension/*` (7 version surfaces), `VERSION.txt`, `START-HERE.txt`,
  `README.md`, `CHANGELOG.md`, `docs/API.md`, `docs/LARAVEL-ZPL-PRINTING.md`
  (new), `laravel/*` (new), `scripts/bump_3537.py` (new).
