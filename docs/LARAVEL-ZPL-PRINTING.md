# Laravel + AdvPrint Pro — the ZPL printing recipe book (v3.5.37)

Print ZPL labels from ANY page of your Laravel lab app through the
CENTER AdvPrint hub — one click, one URL, one controller — and print the
lab receipt PDF + the sample label AT THE SAME TIME on two printers.
This guide matches the code that ships in the tree under `laravel/`.

```
Any page / button / QR ──► advprint.js (or a Laravel route)
                              │
                              ▼
        CENTER hub http://enterpchub:9235  (python advprint.py serve)
                              │
        ┌─────────────────────┴─────────────────────┐
        ▼                                           ▼
  ZDesigner ZD230-203dpi ZPL                 HP Laser 103 107 108
  (ZPL label, instant)                       (PDF receipt, instant)
```

## Contents

1. [One-time wiring](#1-one-time-wiring)
2. [Recipe A — ONE URL prints ONE label](#2-recipe-a--one-url-prints-one-label)
3. [Recipe B — a button prints one / many labels](#3-recipe-b--a-button-prints-one--many-labels)
4. [Recipe C — server controller prints (no CORS, no token in page)](#4-recipe-c--server-controller-prints-no-cors-no-token-in-page)
5. [Recipe D — receipt PDF + ZPL label at the SAME time](#5-recipe-d--receipt-pdf--zpl-label-at-the-same-time)
6. [Recipe E — URL-pattern rules](#6-recipe-e--url-pattern-rules)
7. [Zebra Browser Print and port 9100](#7-zebra-browser-print-and-port-9100)
8. [The rule pitfall — "Page content" + "ZPL label page" (v3.5.38)](#8-the-rule-pitfall--page-content--zpl-label-page-v3538)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. One-time wiring

**Hub side (the enterpchub PC):**

- Run v3.5.37+ (`python advprint.py serve`, LAN sharing ON,
  `FIX-FIREWALL.bat` once).
- Read the token ON that PC: `curl http://127.0.0.1:9235/api/local-token`
  (or the console > Token chip).

**Laravel side:**

- Copy the kit: `laravel/config/advprint.php` → `config/`,
  `laravel/app/Http/Controllers/AdvPrintController.php` → `app/Http/Controllers/`,
  `laravel/app/Services/AdvPrintZpl.php` → `app/Services/`,
  `laravel/routes/advprint.php` → `routes/` + `require __DIR__ . '/advprint.php';`
  in `routes/web.php`,
  `laravel/resources/js/advprint.js` → `public/js/`.
- `.env`:

  ```env
  ADVPRINT_HUB_URL=http://enterpchub:9235
  ADVPRINT_HUB_TOKEN=<hub token>
  ADVPRINT_PRINTER_LABEL="ZDesigner ZD230-203dpi ZPL"
  ADVPRINT_PRINTER_RECEIPT="HP Laser 103 107 108"
  ADVPRINT_BROWSER_MODE=direct
  ```

- For the browser-direct mode, allow your site origin on the hub
  (console > Settings > Allowed origins — empty list = allow all).

---

## 2. Recipe A — ONE URL prints ONE label

v3.5.37 gives the hub a plain GET that prints instantly:

```
# the ZPL rides the URL:
http://<hub>:9235/print/zpl?text=<urlencoded ^XA...^XZ>&token=<token>

# or the hub DOWNLOADS the label from your app:
http://<hub>:9235/print/zpl?url=http%3A%2F%2Frmcp.glbchamber.com%2Flab%2Fprint%2Flabel%2F2612141003-2H.zpl&token=<token>
```

Your kit ships the two URL-pattern routes that feed this:

- `GET /lab/print/label/{tube}/redirect` — 302s the browser to the hub
  URL with the token in the query. ANY `<a href>`, button, QR code or
  `redirect()` hit = one label printed.
- `GET /lab/print/label/{tube}.zpl?name=...&age=...&code=...` — serves
  the raw `.zpl` text (text/plain) so the hub can pull it via `?url=`.
  This keeps long labels out of URLs; the download is SSRF-guarded
  (public http(s) only, redirects re-checked; add private hosts to
  `pdf_url_allowed_hosts` in the hub config.json if your labels live on
  an internal address).

Options: `&title=Sample+label` · `&copies=1` · `&printer=...` (unknown
name answers 400 with the installed list) · `&queue=true` (FIFO instead
of instant) · `&dedupe=false` · `&priority=5`.

Answer: `{ok, job_id, status:"printing", kind:"raw", lang:"zpl", ...}`.

```php
// from a controller - print WITHOUT the browser at all:
return redirect()->away(
    config('advprint.hub_url') . '/print/zpl?' . http_build_query([
        'url'     => route('lab.label.file', ['tube' => '2612141003-2H']),
        'title'   => 'Sample label',
        'printer' => config('advprint.printer_label'),
        'token'   => config('advprint.token'),
    ]));
```

---

## 3. Recipe B — a button prints one / many labels

Include the helper on any page:

```blade
<meta name="advprint-hub"   content="{{ config('advprint.hub_url') }}">
<meta name="advprint-token" content="{{ config('advprint.token') }}">
<script src="{{ asset('js/advprint.js') }}"></script>
```

Build the label with the `AdvPrintZpl` layout (name, age+gender, Code-128
barcode, tube code on a `^PW399 ^LL203` 203-dpi label — the same layout
the preview page prints):

```html
<script>
  function tubeZpl(t) {
    return ['^XA', '^PW399', '^LL203', '^LS0', '^CF0,26',
            '^FO30,30^FD' + t.name + '^FS',
            '^CF0,20', '^FO320,30^FD' + t.age + '^FS',
            '^FO30,58^BCN,70,N,N,N', '^FD' + t.barcode + '^FS',
            '^CF0,30', '^FO80,132^FD' + t.code + '^FS', '^XZ'].join('\r\n') + '\r\n';
  }
</script>
```

Print:

```js
// ONE label, instant:
AdvPrint.printZpl(tubeZpl(tube), {title: 'Sample label'});

// MANY labels - one hub job PER tube (every tube reprints alone,
// the history shows every tube, all print at once):
AdvPrint.printLabels(tubes.map(function (t) {
  return {zpl: tubeZpl(t), title: 'Sample label'};
}));

// ONE spool job with several labels instead:
AdvPrint.printZpl(tubes.map(tubeZpl).join(''), {title: 'Sample labels x' + tubes.length});
```

The `laravel/demo/labels.blade.php` page has all of these wired to real
buttons — drop it in and click.

---

## 4. Recipe C — server controller prints (no CORS, no token in page)

`POST /lab/print/label` (ships in `routes/advprint.php`):

```json
{"tubes": [{"name": "Rakib Hasan", "age": "45y Y M",
            "barcode": "2612141003-2H", "code": "2H"},
           {"name": "Rakib Hasan", "age": "45y Y M",
            "barcode": "2612141003-R", "code": "R"}],
 "printer": "ZDesigner ZD230-203dpi ZPL",
 "copies": 1}
```

The controller posts each label to the hub `/print` API with
`lang=zpl, queue=false` and the `X-AdvPrint-Token` header — the token
never leaves the server. Answer: `{ok, submitted, total, jobs:[...]}`.

Call it from anywhere (Blade, Vue, jQuery, another controller):

```js
fetch('/lab/print/label', {
  method: 'POST',
  headers: {'Content-Type': 'application/json', 'X-CSRF-TOKEN': csrf},
  body: JSON.stringify({tubes: selectedTubes})
});
```

---

## 5. Recipe D — receipt PDF + ZPL label at the SAME time

ONE request to `POST /print/combo`, two printers, same moment — both
jobs print immediately in their own threads:

**Browser (advprint.js):**

```js
AdvPrint.printCombo(pdfBlobOrUrl, zpl, {label_title: 'Sample label'});
//  -> {ok:true, receipt:{job_id:30}, label:{job_id:31}}
```

**Server (multipart, no base64):**

```php
Http::withHeaders(['X-AdvPrint-Token' => config('advprint.token')])
    ->attach('pdf', $receiptBytes, 'receipt.pdf')
    ->post(config('advprint.hub_url') . '/print/combo', [
        'printer'       => 'HP Laser 103 107 108',        // receipt goes here
        'label_printer' => 'ZDesigner ZD230-203dpi ZPL',  // label goes here
        'label_text'    => AdvPrintZpl::tube($tube),
        'title'         => 'Lab receipt',
    ]);
```

**Server (JSON):**

```json
{"receipt": {"pdf_base64": "JVBERi0...", "printer": "HP Laser 103 107 108"},
 "label":   {"text": "^XA...^XZ", "printer": "ZDesigner ZD230-203dpi ZPL"}}
```

`receipt.pdf_url` also works (the hub downloads the receipt itself — use
a Laravel **signed URL** for login-protected reports). Both halves are
validated BEFORE one job fires: a bad half answers 400 with the exact
fix, never a half-printed combo. `?queue=true` sends both through the
FIFO instead. The audit trail keeps ONE row tying the pair together, and
the answer carries both job ids for the page's "printed" log.

---

## 6. Recipe E — URL-pattern rules

The extension's auto-print rules (console > Rules, mirrored to
`rules_mirror`) match URL patterns and pick the printer for a matched
page. Combined with Recipe A you get "any URL in this pattern prints":

| Pattern (type) | Fires for | Printer |
|---|---|---|
| `glob: http://rmcp.glbchamber.com/lab/print-tube/*` | every tube page | ZDesigner ZD230 |
| `regex: ^https?://rmcp\.glbchamber\.com/lab/report/\d+$` | single report pages | HP Laser 103 |
| `contains: /print-tube/` | any tube URL on the site | ZDesigner ZD230 |

Test before you trust:

```
http://<hub>:9235/rules/test?url=https%3A%2F%2Frmcp.glbchamber.com%2Flab%2Fprint-tube%2F123
```

`{"ok":true,"matched":true,"rule":{"name":...,"printer":...}}` — the
matched rule + printer, or `"matched":false` with the default.

---

## 7. Zebra Browser Print and port 9100

Zebra Browser Print (Zebra's own driver companion) also listens on
localhost:9100 — before v3.5.37 whichever app started second lost the
bind and the user saw "zebra browser print driver not run same time,
9100 port used same time". Since v3.5.37:

- The hub's JetDirect listener auto-moves to **9101 → 9102** when 9100
  is taken (`raw_printer_fallback`, default ON). Both apps run side by
  side; the boot log says `moved to 9101; Zebra Browser Print and
  AdvPrint Pro now run side by side`.
- `/health` reports the ACTUAL port (`raw_printer_port`) next to the
  configured one (`raw_port_configured`); the dashboard + LAN card show
  a "moved from 9100" note.
- The hub's OWN label printing NEVER used 9100 — RAW/ZPL goes through
  the Windows spooler — so you may also set `"raw_printer_port": 0` in
  config.json and switch the JetDirect surface off entirely.
- Nothing in this Laravel kit touches port 9100: printing rides the hub
  HTTP API on 9235, and the printers are Windows spooler printers.

---

## 8. The rule pitfall — "Page content" + "ZPL label page" (v3.5.38)

Two details decide whether a URL rule prints a REAL label or receipt
junk on the Zebra. Both were verified on the live pipeline:

**Pitfall 1 — a PURE URL rule streams ZPL as ESC-POS.** A rule with
only a URL pattern and "What to print: Raw text/ZPL/ESC-POS stream"
sends the page body with `lang:"escpos"` (the receipt builder), so the
Zebra prints the ^XA text as garbage instead of a label. THE FIX: fill
**Page content** (any string that occurs on the label page, e.g. `ZPL`)
and set **URL TYPE = ZPL label page** — a content rule with kind `zpl`
forces `lang:"zpl"`, and the page body reaches the printer
**byte-for-byte** (`SENT raw N B · ^XA…^XZ` in the activity log).

**Pitfall 2 — the Laravel response must be `inline`, not `attachment`.**

```php
// WRONG - Chrome downloads the file instead of rendering it, so the
// page-content rule never sees any text and the rule cannot fire:
return response($zpl, 200)
    ->header('Content-Disposition', 'attachment; filename="tube-1.zpl"');

// RIGHT - the browser renders the raw ZPL as plain text in a tab:
return response($zpl, 200)
    ->header('Content-Type', 'text/plain; charset=utf-8')
    ->header('Content-Disposition', 'inline');
```

Body = the raw ZPL only (`^XA…^XZ`, no BOM, no HTML wrapper, ASCII
label fields so latin-1 encoding is safe).

**With v3.5.38 you can drop the printer name entirely:** give the
Zebra the default type `zpl` (PRINTERS tab > Type select, or
`POST /printers/set-type`) and a rule with NO printer routes every zpl
job to the Zebra automatically — other zpl printers may follow as a
fallback chain, and when no zpl printer exists the job falls back to
the default printer. `window.advprint.printLabel({kind:'zpl', …})` in
page code does the same with one call (Developer API 2.5 / 3.7).

---

## 9. Troubleshooting

| Symptom | Fix |
|---|---|
| `invalid or missing token` | wrong token; read it ON the hub PC (`/api/local-token`) or console > Token chip. Server calls must send `X-AdvPrint-Token`. |
| `printer '...' is not installed on the hub PC` | exact name check — `GET /printers` lists the exact names (case matters). |
| `pdf_url host ... resolves to a private/local address - blocked` | the `?url=` guard refuses internal hosts; add the host to `pdf_url_allowed_hosts` in the hub config.json, or serve the label from the public site. |
| Browser fetch blocked (CORS) | hub console > Settings > Allowed origins: add your site (or empty the list); server-side Recipe C needs no CORS at all. |
| Job in history shows DEAD | the reason column says why (offline, name mismatch...). Reprint with the ↻ button or `POST /jobs/{id}/reprint`. |
| Both combo jobs queued but nothing prints | queue mode was ON (`?queue=true`); check Console > Queue is not paused; printer names correct. |
| Zebra Browser Print cannot start | you are on an OLD hub build — upgrade to v3.5.37 (auto-move) or set `raw_printer_port: 0`. |
