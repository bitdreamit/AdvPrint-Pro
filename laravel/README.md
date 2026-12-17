# AdvPrint Pro - the Laravel ZPL printing kit

Print ZPL labels (and lab receipts) from ANY page of your Laravel app
through the CENTER AdvPrint hub - one click, one URL, one controller.
Everything here talks to the hub's own HTTP API (v3.5.37+), so Zebra
Browser Print, silent printing and the extension keep working unchanged.

```
Any page / button / QR ──► AdvPrint.js (or a Laravel route)
                              │
                              ▼
        CENTER hub http://enterpchub:9235  (python advprint.py serve)
                              │
        ┌─────────────────────┴─────────────────────┐
        ▼                                           ▼
  ZDesigner ZD230-203dpi ZPL                 HP Laser 103 107 108
  (ZPL label, instant)                       (PDF receipt, instant)
```

## 0. One-time wiring (10 minutes)

1. Copy the kit into your app:

   ```
   laravel/config/advprint.php                    -> config/advprint.php
   laravel/app/Http/Controllers/AdvPrintController.php -> app/Http/Controllers/
   laravel/app/Services/AdvPrintZpl.php           -> app/Services/
   laravel/routes/advprint.php                    -> routes/advprint.php
   laravel/resources/js/advprint.js               -> public/js/advprint.js
   laravel/demo/labels.blade.php                  -> resources/views/ (demo)
   ```

2. Add to `routes/web.php` (top of file):

   ```php
   require __DIR__ . '/advprint.php';
   ```

3. Add to `.env`:

   ```env
   ADVPRINT_HUB_URL=http://enterpchub:9235
   ADVPRINT_HUB_TOKEN=<hub token - console > Token chip>
   ADVPRINT_PRINTER_LABEL="ZDesigner ZD230-203dpi ZPL"
   ADVPRINT_PRINTER_RECEIPT="HP Laser 103 107 108"
   ```

   (The token is also readable ON the hub PC:
   `curl http://127.0.0.1:9235/api/local-token`.)

4. Allow your site to print from the BROWSER (only for the direct JS
   mode): hub console > Settings > Allowed origins - add
   `http://rmcp.glbchamber.com` (empty list = allow all origins).

## 1. THE ONE-URL FLOW - "a specific URL to hit and print"

The hub answers a plain GET that prints a label - usable from an `<a>`,
a button, a QR code, `window.open` or `redirect()`:

```
# label text straight in the URL:
http://<hub>:9235/print/zpl?text=%5EXA...%5EXZ&printer=ZDesigner+ZD230-203dpi+ZPL&token=<token>

# or the hub DOWNLOADS the label from your Laravel app:
http://<hub>:9235/print/zpl?url=http%3A%2F%2Frmcp.glbchamber.com%2Flab%2Fprint%2Flabel%2F2612141003-2H.zpl&token=<token>
```

Options: `&title=Sample+label` `&copies=1` `&queue=true` (FIFO instead of
instant) `&dedupe=false` `&priority=5`. The answer is the same JSON the
page bridge gets: `{ok, job_id, status:"printing", ...}`.

Your app already has the two URL-pattern routes for this:

- `GET /lab/print/label/{tube}/redirect` - 302s the browser to the hub
  with the token in the query (one-click link flow).
- `GET /lab/print/label/{tube}.zpl?name=...&age=...&code=...` - serves
  the raw `.zpl` text so the hub can pull it via `?url=`.

### Rule / URL patterns

The extension's auto-print rules and `/rules/test` match on URL
patterns - so a rule like `glob: http://rmcp.glbchamber.com/lab/print-tube/*`
fires for every tube URL, while the hub URL above covers the actual
printing. Test any pattern with:

```
http://<hub>:9235/rules/test?url=http%3A%2F%2Frmcp.glbchamber.com%2Flab%2Fprint-tube%2F123
```

## 2. Button -> print (browser JS, instant)

```blade
<meta name="advprint-hub"   content="{{ config('advprint.hub_url') }}">
<meta name="advprint-token" content="{{ config('advprint.token') }}">
<script src="{{ asset('js/advprint.js') }}"></script>

<button onclick="AdvPrint.printZpl(zpl, {title:'Sample label'})">Print</button>
```

- `AdvPrint.printZpl(zpl, opts)` - ONE label, printed immediately.
- `AdvPrint.printLabels(items)` - MANY labels, one hub job per tube
  (each tube reprints alone, the history shows every tube).
- `AdvPrint.oneClick(url)` - turn any link into a hidden-iframe print.

Build labels with the `AdvPrintZpl` service (same layout as the preview
page: name, age+gender, Code-128 barcode, tube code; `^PW399 ^LL203`).

## 3. Server controller -> print (no CORS, no token in the page)

```php
Route::post('lab/print/label', [AdvPrintController::class, 'label']);

// anywhere in your code:
POST /lab/print/label  {tubes:[{name,age,barcode,code},...]}
```

The controller posts each label to the hub `/print` API with
`lang=zpl, queue=false` and the `X-AdvPrint-Token` header - the token
never leaves the server.

## 4. Receipt PDF + ZPL label AT THE SAME TIME

ONE request to the hub's `/print/combo`, two printers, same moment:

```js
AdvPrint.printCombo(pdfBlobOrUrl, zpl, {label_title: 'Sample label'})
//  -> {ok:true, receipt:{job_id:30,...}, label:{job_id:31,...}}
```

or multipart from the server:

```php
Http::withHeaders(['X-AdvPrint-Token' => config('advprint.token')])
    ->attach('pdf', $receiptBytes, 'receipt.pdf')
    ->post($hub . '/print/combo', [
        'printer'       => 'HP Laser 103 107 108',   // receipt
        'label_printer' => 'ZDesigner ZD230-203dpi ZPL', // label
        'label_text'    => $zpl,
        'title'         => 'Lab receipt',
    ]);
```

JSON body form: `{"receipt":{"pdf_base64":"...","printer":"..."},
"label":{"text":"^XA...^XZ","printer":"..."}}`. Both halves are
validated before anything prints - a bad half answers 400 with the exact
fix, never a half-printed combo. `?queue=true` sends both through the
FIFO instead of printing instantly.

## 5. Zebra Browser Print and port 9100 (v3.5.37)

Zebra Browser Print (Zebra's own driver companion) also listens on
localhost:9100 - before v3.5.37 whichever app started second lost the
port. Since v3.5.37:

- The hub's JetDirect listener auto-moves to **9101 / 9102** when 9100
  is taken (`raw_printer_fallback`, default ON). Zebra Browser Print and
  AdvPrint Pro run side by side.
- `/health` reports the ACTUAL port (`raw_printer_port`) next to the
  configured one (`raw_port_configured`); the console dashboard + LAN
  card show a "moved from 9100" note.
- The hub's OWN label printing never used 9100 - RAW/ZPL goes through
  the Windows spooler - so you can also set `raw_printer_port: 0` in
  config.json to switch the JetDirect listener off entirely.
- Nothing in this Laravel kit uses port 9100: printing rides the hub
  HTTP API on 9235.

## 6. Where the print state shows up

- `GET /jobs` / the hub history - every job with PRINTED / DEAD + reason.
- `POST /jobs/{id}/reprint` - reprint any stored label.
- The extension History panel - the operator sees the same rows.

## 7. Checklist

- [ ] `.env` has the hub URL + token; `php artisan config:clear`.
- [ ] Hub console shows your printers (`GET /lab/print/printers`).
- [ ] One-click link prints a label (section 1).
- [ ] Buttons print one / many labels (section 2/3).
- [ ] Receipt + label print together (section 4).
- [ ] Zebra Browser Print starts while the hub runs (section 5).
