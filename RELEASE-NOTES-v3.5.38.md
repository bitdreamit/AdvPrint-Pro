# AdvPrint Pro v3.5.38 — THE TYPE-ROUTE RELEASE (release notes)

**Date:** 2026-12-17 · **Base:** v3.5.37 (THE URL-PRINT RELEASE) — nothing dropped, everything carried.

**The owner's words:** "in printer settinting defaut printer print ok / but simple every printer
kind/type if diffrent type seted defaut for this printer it managed auto print this seted type easy /
suppost Hp printer is defaut it print all / same time ZDprinnter suppos on and set zpl or text …
await window.advprint.printLabel(type/kind=zpl/txt it must print using printer that is type zpl
if no zpl/text exist it try defefaut simpe change in Developer api and printer default type it be
by default all type input select diffrent type for this printer to solve … type/kind = selecct zpl
then select printer, agign type/kind = select option pdf, this type selected extention type override
default printer easly so easy maanged no needed to send specific printer with name mandatory".

---

## 1. What you asked for, in one line

Give every printer a default **TYPE** once (HP = all, Zebra = zpl, XP-58 = text), and from then on
every job finds its printer **by type** — no printer name mandatory in any call. If no printer of
that type exists (or it is disabled/hidden) the **default printer** takes the job.

## 2. What shipped

### 2.1 Per-printer default type + TYPE ROUTES (console)

- Console **PRINTERS** tab: every printer card gets a **Type** select —
  `All / default` · `ZPL label` · `Text / ESC-POS` · `PDF` · `Image` · `Web page`.
  Default `All` = prints everything, exactly the behaviour before this release.
- Changing the select **promotes** that printer to the top of its type (first match wins) and
  removes its rows of other types — the card and the table can never disagree.
- The new **TYPE ROUTES** card under the grid is the ordered view of the same data:
  add / remove / move up / move down / **Save routes**. Several rows of one type = a
  **fallback chain** (first installed + visible printer wins).
- Card line shows the assignment: "system printer · **type: zpl**".

### 2.2 One source of truth: `type_routes` in config.json

```json
"type_routes": [
  {"kind": "zpl",  "printer": "ZDesigner ZD230-203dpi ZPL"},
  {"kind": "text", "printer": "XP-58"},
  {"kind": "pdf",  "printer": "HP Laser 103 107 108"}
]
```

Validated in `POST /config` (kind aliases cleaned, printer names trimmed, deduped, max 32).
The printer-card select and the routes card write the SAME list.

### 2.3 The type router (hub)

A job **without an explicit printer** walks the rows of its type in order:

1. first row of that type whose printer is **installed** and **visible** (hidden / uninstalled
   printers are skipped — the manual enable/disable case) →
2. the next row of that type (fallback chain) →
3. the **default printer** (the classic chain: selected / IP printer / OS default — unchanged).

With **no routes configured nothing changes at all** — an empty list is exactly the old behaviour.

Job type derivation (when the caller does not send `printer_type`):

| Payload | Type |
|---|---|
| `text` + `lang:"zpl"` (or `GET /print/zpl`) | **zpl** |
| `text` + `lang:"escpos"` | **text** |
| plain thermal text | **text** |
| PDF / A4 | **pdf** |
| image | **image** |
| html / page_url | **web** |

Applied in `POST /print`, `GET /print/zpl` (no `?printer=` → the zpl route) and
`POST /testprint` (thermal → text-type printer, a4 → pdf-type printer).

### 2.4 Developer API — `printLabel()` + `printer_type`

```js
// the Zebra (type zpl) — no printer name:
await window.advprint.printLabel({ kind: "zpl", text: "^XA...^XZ", title: "Tube 1" });
// the XP-58 (type text):
await window.advprint.printLabel({ kind: "text", text: "TOTAL 35.50" });
// raw ESC-POS stream:
await window.advprint.printLabel({ kind: "escpos", text: "|center|HELLO" });
// a .zpl URL:
await window.advprint.printLabel({ kind: "zpl", url: "https://site/label/123.zpl" });
```

Aliases: `label`/`zebra`→`zpl`, `txt`/`receipt`/`thermal`→`text`, `a4`→`pdf`, `img`→`image`,
`page`/`html`/`url`→`web`. `POST /print` accepts the same `printer_type` (aliases
`printer_kind`, `type`). The answer now reports **`printer`** (the chosen destination) and
**`routed_by`** — `explicit` | `route` | `default` — so you always see WHICH hardware got the job.

### 2.5 POST /testprint FIX (drive-by)

The console printer-card **Test Page** button POSTs `/testprint`, but only the GET variant ever
existed — every press died with "unknown endpoint" on 3.5.37. The POST twin now renders the same
test page, honours the explicit printer and type-routes when none is given.

### 2.6 Docs

- `docs/DEVELOPER-API.md` — new **2.5** (`printLabel` reference) and **3.7** (TYPE ROUTES guide
  with curl examples); `printer_type` in the option table; `printer` + `routed_by` in the
  response notes.
- `docs/LARAVEL-ZPL-PRINTING.md` — new **section 8**: the "Page content + ZPL label page" rule
  pitfall (a PURE URL rule streams ZPL as `lang=escpos` receipt junk on a Zebra — a content rule
  with URL type *ZPL label page* forces `lang=zpl` byte-for-byte) and the
  inline-vs-attachment `Content-Disposition` warning for the Laravel response.

## 3. API additions at a glance

| Endpoint | Change |
|---|---|
| `POST /printers/set-type` | **new** — `{"name": "...", "type": "all|zpl|text|pdf|image|web"}` |
| `GET /printers` | every printer carries `type` |
| `GET /config` / `POST /config` | `type_routes` (ordered list) |
| `POST /print` | `printer_type` (aliases `printer_kind`, `type`); answer adds `printer`, `routed_by` |
| `GET /print/zpl` | no `?printer=` → the zpl route |
| `POST /testprint` | **new** (the GET twin existed); type-routes when no printer given |
| `window.advprint.printLabel` | **new** — type-routed one-call print |

## 4. Verified on the live pipeline

- `POST /config {"type_routes": …}` → saved, returned by `GET /config`.
- `POST /printers/set-type` → promotion order verified (top of its type), `all` clears.
- `POST /print {raw_base64, lang:zpl, printer_type:zpl}` (no printer) →
  `printer: "ZDesigner ZD230-203dpi ZPL"`, `routed_by: "route"`.
- Plain `text` job (no type hint) → routed to the pdf-type printer, `routed_by: "route"`.
- `GET /print/zpl?text=…` (no `?printer=`) → zpl-route printer, job row shows the printer.
- Resolver unit checks: uninstalled typed printer skipped → next row; hidden typed printer
  skipped → default; explicit printer always wins; empty OS printer list never blocks routing.
- Console render check (headless browser): printer cards show the Type select with the right
  value, the TYPE ROUTES card lists the ordered rows, changing the select fires
  `POST /printers/set-type` and the toast confirms.

## 5. Upgrade

1. Replace `advprint.py` on the HUB PC (both twins updated:
   `tool/windows/portable/hub/advprint.py` and `tool/unix/hub/advprint.py`).
2. Reload the extension once (chrome://extensions → reload) — manifest now 3.5.38, the bridge
   gains `printLabel`.
3. No config migration needed: no `type_routes` key = old behaviour, everything else carried.
