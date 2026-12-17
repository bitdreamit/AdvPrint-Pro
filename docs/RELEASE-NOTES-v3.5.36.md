# Release Notes - AdvPrint Pro v3.5.36 - THE RAW-SPOOL FIX
by Bit Dream IT - Innovative Healthcare Solutions

The owner: "#23 2026-12-17 16:36:23 Sample label ZDesigner ZD230-203dpi
ZPL RAW DEAD argument 3: TypeError: expected LP_c_void_p instance
instead of pointer to DOCINFO1" - the reason column the v3.5.35
release put on every DEAD row exposed the REAL root cause.

## The one-line summary

EVERY Windows RAW (ZPL / ESC/POS) job was rejected by ctypes BEFORE
one byte reached the printer: the hub declared `StartDocPrinterW`
with a generic void-pointer argument, so passing the DOCINFO1 pointer
failed AT CALL TIME with `argument 3: TypeError: expected LP_c_void_p
instance instead of pointer to DOCINFO1`. The hub had already
answered `ok:true / status:"printing"` (that only means the job was
ACCEPTED - the worker prints after the response), so the labels never
came out and the history showed DEAD with exactly that ctypes text.
v3.5.36 fixes the prototype; RAW labels now really reach the spooler.

## What was wrong (root cause)

In `raw_print_windows` (the Windows RAW sender):

    StartDocPrinterW.argtypes = [c_void_p, DWORD,
                                 POINTER(c_void_p)]   # LP_c_void_p
    ...
    StartDocPrinterW(h, 1, ctypes.byref(di))          # di is DOCINFO1

ctypes will not accept a `byref(DOCINFO1)` for an `LP_c_void_p`
argtype - it raises `ctypes.ArgumentError: argument 3: TypeError:
expected LP_c_void_p instance instead of pointer to DOCINFO1`. That
exception is not a `RawSpoolSetupError`, so for a RAW job the v2.9.1
rule classified it as a MID-STREAM failure: no auto-retry, straight
to the dead-letter list. Timeline of one job: hub answers ok:true,
page logs "Printed ... in 995ms" (that log fires when the ACCEPT
arrives, not when the label is in the tray), the worker then fails at
the first spooler call, the row turns DEAD.

A second latent bug rode along: the DOCINFO1 fields stored raw
addresses obtained from TEMPORARY `c_wchar_p` objects
(`ctypes.cast(ctypes.c_wchar_p(title), ctypes.c_void_p).value`) - the
temporary buffers could be freed before `StartDocPrinterW` read them
(a use-after-free).

## What changed

- THE PROTOTYPE: `StartDocPrinterW.argtypes = [c_void_p, DWORD,
  POINTER(DOCINFO1)]` and DOCINFO1 now declares real LPCWSTR members
  (`c_wchar_p`) assigned as Python strings - the struct owns its
  buffers for the whole spooler call, and `byref(di)` matches arg 3.
- `StartDocPrinterW.restype = wintypes.DWORD` (the spooler job id).
- THE BELT-AND-BRACES GUARD: if a winspool call is ever rejected by
  ctypes in the SETUP phase (any future prototype mismatch), it
  raises `RawSpoolSetupError` - retryable with the normal backoff,
  never a silent DEAD row.
- UNCHANGED CONTRACT (from v3.5.35): setup-phase failures (printer
  not reachable / StartDocPrinter / StartPagePrinter) auto-retry with
  the exponential backoff (10 s / 20 s); mid-stream failures (bytes
  already flowing) keep the no-auto-retry dead-letter rule; a
  WritePrinter short write still fails loudly.

## Verified

- A simulated winspool (real ctypes conversion semantics) accepts the
  fixed call: the DOCINFO1 pointer passes, the doc title / datatype
  reach the spooler, every byte is handed to WritePrinter, the
  printer is closed; `StartDocPrinterW = 0` -> RawSpoolSetupError
  (retry); `WritePrinter = 0` and short writes -> RuntimeError
  (dead-letter, unchanged rule).
- The live hub retries a setup-phase failure and PRINTS the label on
  the retry (job ends PRINTED, attempts = 1); a mid-stream failure
  still dead-letters on purpose.
- The broken pattern was reproduced first and raises EXACTLY the
  owner's error text - then the fix was verified against it.
- Hub twins byte-identical; embedded extension ZIP + signed CRX carry
  3.5.36 with the stable extension ID
  likldbkamojokkfdlcjibiljpgbbnohc.

## Upgrade

HUB PC (the center / the PC that prints): replace `advprint.py` with
the 3.5.36 one and start it again (`python advprint.py serve` or the
usual shortcut). The OLD dead rows stay dead (they never printed) -
click Reprint on any label you still need; new RAW jobs print and
show PRINTED. The extension picks up 3.5.36 automatically (hub-served
zip / CRX); no extension-side change is required.
