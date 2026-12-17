# Release Notes - AdvPrint Pro v3.5.35 - THE DEAD-HISTORY FIX
by Bit Dream IT - Innovative Healthcare Solutions

The owner: "#21 Sample label-reprint / #20 Sample label / #19 Sample
label (ZDesigner ZD230-203dpi ZPL, RAW) - DEAD - Reprint - in history
it show Dead" - while the very same workflow logs "[AdvPrint] result:
ok:true ... status:"printing" ... message: printing immediately (queue
mode off)" and "[Print] Printed 2612151001-2H | product ... in 995ms".

## The one-line summary

A RAW (ZPL) label job that the Windows print spooler refused during
the SETUP phase never handed ONE byte to the printer - but the hub
still treated it like a mid-stream failure and dead-lettered it on
the FIRST attempt, with no retry and no reason on the row. v3.5.35
retries those failures automatically (nothing was ever sent, so a
retry can never duplicate a label), shows the REAL reason under the
status on every dead / failed / held row, and verifies every byte
the spooler accepts.

## What was wrong (root causes, all three found)

1. **RAW jobs dead-lettered on the first setup hiccup.** The v2.9.1
   audit rule ("RAW jobs do NOT auto-retry") exists to protect
   medical labels from DUPLICATES - correct for MID-STREAM failures
   (the label may be half-printed). But `no_auto_retry` matched the
   whole `kind == "raw"` class, so it ALSO caught setup-phase
   failures: `OpenPrinterW` ("printer '...' not found (winspool
   error N)"), `StartDocPrinter` and `StartPagePrinter`. One busy
   spooler / driver moment (a ZD230 re-enumerating on USB, the
   spooler restarting, the driver's status channel holding the
   queue) produced three DEAD rows in half a minute and the label
   workflow stopped until somebody clicked Reprint.
2. **The reason never reached the history row.** The failed attempt
   stored a precise error (`printer '...' not reachable (winspool
   error N)`) in `jobs.error`, but the ONE-UI history table rendered
   only `held_reason` and the classic console history the same - so
   the user saw a bare "DEAD" chip with a Reprint button and no WHY.
3. **A short WritePrinter reported success.** The raw send checked
   only the BOOLean result of `WritePrinter`; if the spooler
   accepted fewer bytes than it was given, the hub happily marked
   the label PRINTED while the device got a truncated stream.

## What changed

- NEW `RawSpoolSetupError` (RuntimeError subclass) raised by
  `raw_print_windows` for the three SETUP-phase calls, each with a
  readable message carrying the exact winspool error code.
- `_retry_or_dead` now lets RAW jobs with a `RawSpoolSetupError`
  through to the NORMAL exponential backoff
  (`retry_base_seconds`: 10 s then 20 s, `max_retries` attempts)
  instead of dead-lettering instantly. Mid-stream WritePrinter
  failures and "did not respond" / "timed out" errors keep the
  no-auto-retry dead-letter rule (one Reprint click reprints on
  purpose). All callers benefit: the queue worker AND
  `POST /jobs/{id}/print-now`.
- THE REASON ON EVERY ROW: the ONE-UI history table shows the stored
  error text right under the status chip (dead / failed / held /
  retrying rows, capped at 90 chars with the full text as tooltip);
  the classic console history shows it next to the status (capped at
  160 chars). The extension popup already showed the stored text.
- THE SHORT-WRITE GUARD: `WritePrinter` is now checked against the
  number of bytes it was asked to write; a short write fails with
  "WritePrinter accepted only N of M bytes (label may be
  incomplete)".
- Version surfaces moved to 3.5.35 across the hub twins, the GUI, the
  ONE-UI console, the installers, the starters and the extension
  (manifest, popup, options, api fallback, background pair version,
  i18n brand lines); the embedded EXT_ZIP_B64 and the signed CRX are
  rebuilt from this tree so the hub serves the matching extension.

## How the fix behaves for the reported case

- Spooler busy at 16:29:11 -> job queued, "retry 1/2 in 10s: printer
  'ZDesigner ZD230-203dpi ZPL' not reachable (winspool error N ...)"
  visible under the QUEUED chip -> at 16:29:21 the retry prints ->
  the row shows PRINTED. No dead row, no manual Reprint, no lost
  label.
- If the printer stays unreachable for every attempt, the job still
  ends in the dead-letter list - now with the exact winspool error
  printed under the DEAD chip, so the WHY is on the row instead of
  only in hub.log.
- A real mid-stream failure (paper jam while the bytes flow) keeps
  the safe no-auto-retry behavior - no duplicate labels - and the
  row now explains itself.

## Upgrade notes

- HUB-SIDE FIX: replace `advprint.py` on the hub PC and start it
  again (the queue recovers jobs left mid-flight automatically).
- The extension only picked up the version bump - child PCs can keep
  3.5.34, but updating via the hub's /extension ZIP keeps every PC
  on one version.
- No config change, no DB migration; existing DEAD rows keep their
  stored error and the Reprint button.
