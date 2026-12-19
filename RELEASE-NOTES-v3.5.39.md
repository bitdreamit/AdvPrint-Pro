# Release notes - AdvPrint Pro v3.5.39 (THE RAW DIAGNOSIS RELEASE)

Date: 2026-12-19 · Base: the complete v3.5.38 type-route release

The owner: "in real printer when connect it not print but zdbrowser
printer print" (history #35-#43: Sample label -> ZDesigner
ZD230-203dpi ZPL, RAW, all DEAD "StartDocPrinter failed (winspool
error 5 - the driver rejected the RAW job before any byte was sent)"
while A4 kept printing) and "Docs - the full guide (with screenshots)
http://127.0.0.1:9235/docs is many backdated manay think are missing
in there update doc with base 3.5.38".

## What shipped

### 1. THE RAW DIAGNOSIS - a refused label job now explains itself

`StartDocPrinter failed (winspool error 5)` = the DRIVER/QUEUE refused
to open the RAW document BEFORE one byte was spooled (access denied at
job open). Rendered A4/PDF printing is untouched - exactly what
Windows protected print mode produces when it swaps the vendor driver
for the Microsoft IPP Class Driver, and what a driver swap after a USB
reconnect looks like. The hub now MEASURES it instead of guessing:

- `winspool_printer_diag()` reads the Windows spooler directly
  (GetPrinterW level 2, GetPrinterDriverW level 6,
  EnumPrintProcessorDatatypesW; every probe best-effort - the
  diagnosis can never break the send it was called from) and answers
  the facts: driver name + version + date, port, print processor, the
  datatypes the queue accepts (RAW present?), the queue attributes
  (local / shared / network / work-offline / pending-deletion), the
  spooler status bits, the queued job count and the Windows user the
  hub runs as.
- EVERY setup-phase error text (OpenPrinter / StartDocPrinter /
  StartPagePrinter) now carries a one-line diagnosis + the first
  targeted hint - the DEAD row itself says WHY, e.g.
  `driver=Microsoft IPP Class Driver port=USB003 proc=winprint
  RAWok=NO ... | the queue sits on the Microsoft IPP Class Driver -
  the vendor driver was REPLACED (Windows protected print mode?):
  turn it off and reinstall the ZDesigner driver - /docs/raw-denied`.

### 2. THE RAW DIAG BUTTON - one click, one panel

Every printer card in the console PRINTERS tab gets a **RAW diag**
button backed by the new token-gated `GET /diag/printer?name=...`
(+ `/api/diag/printer`). The panel shows the facts table, the fix
highlighted in amber and a link to guide section 8.1 - the owner SEES
the diagnosis before a single retry.

### 3. THE DOCS GUIDE CAUGHT UP ("many backdated, many things missing")

The hub-served full guide (with its 20 embedded screenshots) gains:

- **Section 8.1 "The RAW label job is DEAD - winspool error 5"** at
  `/docs/raw-denied` (also in the sidebar TOC, the search index and
  the friendly 404 list): what the diag line means, Windows protected
  print mode (the exact Settings path to turn it off + reinstall the
  vendor driver), the driver-lost-after-USB-reconnect case, Work
  Offline, the spooler restart, the **Generic / Text Only** fallback
  queue step-by-step, and WHY Zebra Browser Print still prints while
  the queue refuses RAW.
- `printer_type` in the 4.2 print-options table.
- `POST /printers/set-type` + `/diag/printer` rows in the 9e URL map.
- The **RAW diag** button in 3.3's printer-card button list.
- The `printLabel({kind:"txt", ...})` ESC-POS example in 9a.
- The "the queue must sit on the vendor driver" rule in 9c.

The standalone `docs/AdvPrint-Pro-Full-Guide.html` + `.pdf` (46 pages)
are re-exported from the same text (`scripts/export_docs_3539.py`);
`docs/DEVELOPER-API.md` gains section 3.8 `GET /diag/printer`.

## Carried from v3.5.38

Everything: per-printer default types + the ordered TYPE ROUTES table
(`POST /printers/set-type`), the type router (no printer name
mandatory, `routed_by` in the answer), `printLabel()`, the
`GET /print/zpl` URL layer, `POST /print/combo`, the Zebra 9100
co-existence walk (9100 -> 9101 -> 9102) and the Laravel kit.

## Verify in 60 seconds

1. Update the hub, open the console -> Printers -> the Zebra card ->
   **RAW diag**.
2. `driver=Microsoft IPP Class Driver`? Settings -> Bluetooth &
   devices -> Printers & scanners -> Printer preferences -> Windows
   protected print mode -> **Turn Off** -> Yes -> reinstall the
   ZDesigner driver -> RAW diag shows the ZDesigner driver + RAW ok.
3. In a hurry: Add printer -> LOCAL -> the SAME USB port -> driver
   **Generic / Text Only** -> name it `Zebra RAW` -> set THIS entry's
   Type to ZPL label (or point the TYPE ROUTES row at it).
4. Reprint the DEAD rows - the labels come out.
