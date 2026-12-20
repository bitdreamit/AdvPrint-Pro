AdvPrint Pro v3.5.41 - THE BROWSER-PRINT CHANNEL RELEASE
=========================================================
by Bit Dream IT - Innovative Healthcare Solutions

THE OWNER'S RUN THIS RELEASE ANSWERS
------------------------------------
RAW DATA view works (job #71 shows the exact 301-byte ZPL), but rows
#70/#71 now die with a NEW failure mode:

    #70 2026-12-19 18:32:18 Sample label ZDesigner ZD230-203dpi ZPL RAW
        DEAD "StartDocPrinter failed (winspool error 122 - the driver
        rejected the RAW job before any byte was sent)"
    #71 2026-12-19 18:32:20 ... same ...

... while "browser printer zebra own print well printer" - Zebra's OWN
Browser Print tool prints the very same labels. The owner shipped us
the official BrowserPrint.js-3.1.250 SDK.

WHY error 122
-------------
winspool error 122 = ERROR_INSUFFICIENT_BUFFER at the DOCUMENT OPEN -
with the ZDesigner driver this is the language monitor refusing the
document open after the spooler restarts / purges / USB churn this PC
already went through (the same machine that saw error 5 and the
stalled queue before). Not one byte reaches the device. The durable
fixes stay the ones in guide 8.1/8.1b (clean driver reinstall,
Generic / Text Only queue on the same port); v3.5.41 adds the channel
that ALREADY WORKS on this PC as an in-product safety net.

WHAT SHIPPED
------------
1. THE BROWSER-PRINT CLIENT (the hub speaks Zebra's own protocol)
   - The official SDK (BrowserPrint-3.1.250.min.js) drives a local
     Windows service on 127.0.0.1:9100: GET /available (the device
     list), GET /default?type=printer, GET /config (the service
     version), POST /write {device:{name, uid, connection, deviceType,
     version, provider, manufacturer}, data:"..."}.
   - browserprint_probe(): cached 5 s, 2 s timeout, best effort,
     never raises. browserprint_find_device(): exact queue name ->
     normalized -> containment ("(Copy 1)") -> manufacturer /
     service-default shortcuts (the last two fire ONLY when the queue
     name itself is Zebra-ish - an XP-58 receipt can never land on a
     Zebra). browserprint_send(): pure-ASCII payload (every ZPL label)
     rides the JSON write; any byte >127 rides the multipart blob
     write byte-exact.
2. THE AUTO-FALLBACK IN print_raw()
   - browserprint_channel = auto (DEFAULT): spooler first, EXACTLY the
     old path; a SETUP-phase refusal (errors 5 / 122 / any
     RawSpoolSetupError) re-sends the SAME bytes through Browser Print
     and the row prints.
   - prefer: the service first for Zebra-looking queues.
   - off: never touch the service (3.5.40 behaviour).
   - Cannot double-print: the fallback fires only when the spooler
     refused the job BEFORE one byte was sent. If the channel fails
     too, the row says BOTH reasons.
3. THE PROOF ON THE ROW
   - jobs.channel = "browser-print" (schema migration adds the column,
     never touches data); the ONE-UI history row shows a
     "via Browser Print" note; the RAW DATA viewer grows a channel
     chip + the matching hint; the audit trail logs
     print.browserprint (device, match kind, bytes, the trigger).
4. THE DIAG GROWS THE CHANNEL
   - GET /diag/browserprint (+ /api/...): service running? version?
     devices? which device would match a queue name (?name=,
     ?refresh=1).
   - POST /diag/browserprint/test: the small ZPL test label through
     the service NOW ({name, text?}) - audited diag.browserprint.
   - /health carries browserprint + browserprint_channel.
   - The RAW diagnosis panel shows "Zebra Browser Print: RUNNING" +
     the RAW fallback channel mode + a "Send test via Browser Print"
     button; the zebra hint says the fallback is armed.
   - StartDocPrinter errors decode the winspool code: 122 =
     ERROR_INSUFFICIENT_BUFFER (the language-monitor refusal, with the
     fix hints), 5 = ERROR_ACCESS_DENIED, plus 87/1801/1802.
5. DOCS
   - Guide 8.1c "The Zebra Browser Print channel" at /docs/raw-denied
     (the ladder, the safe matching, where you see the carry, the test
     button, the #70/#71 example); section 3.9 grows the
     browserprint_channel power-switch; 9d points at 8.1c; the 9e URL
     map gains /diag/browserprint + POST /diag/browserprint/test.
   - docs/DEVELOPER-API.md gains 3.11 THE BROWSER-PRINT CHANNEL.
   - Version strings everywhere read 3.5.41 (hub, console, extension
     manifest 3.5.41, setup.nsi, deb control).

COEXISTENCE (unchanged contract)
--------------------------------
The hub's own RAW listener still walks 9100 -> 9101 -> 9102, so Zebra
Browser Print and AdvPrint Pro keep running side by side on the same
PC; the fallback drives Zebra's service over HTTP, it never binds
9100 itself.

CARRIED
-------
Everything from v3.5.40 (the queue-reading diagnosis, the purge /
resume actions, the RAW DATA viewer) and every older feature,
untouched.
