AdvPrint Pro v3.5.40 - THE STALLED-QUEUE + RAW-VIEWER RELEASE
=============================================================
by Bit Dream IT - Innovative Healthcare Solutions

THE OWNER'S RUN THIS RELEASE ANSWERS
------------------------------------
"AW diagnosis ... ZDesigner ZD230-203dpi ZPL ... RAW accepted yes ...
Jobs in queue 4 ... but no label print through the printer, also
needed view option of this raw so it more clear what this raw data
this printer has received"

3.5.39's diagnosis caught the REFUSED job (winspool error 5 at
StartDocPrinter). This run showed the NEXT failure mode: RAW accepted,
no paused / offline / error flag, and 4 spooled jobs SITTING in the
queue. Rows #55/#56 said PRINTED because WritePrinter succeeded - the
spooler accepted the bytes - but the queue never drained them to
USB005. Zebra Browser Print kept printing because it drives the device
directly over USB, not through the queue.

WHAT SHIPPED
------------
1. THE DIAGNOSIS READS THE QUEUE
   - EnumJobs (JOB_INFO_1): every queued job's Windows id, document,
     spooler status bits, pages printed/total - the stall is visible
     ("jobs stuck (0 pages printed) 4 of 4").
   - EnumPorts: every port on the PC, so the STALE USB00x port a
     re-plug left behind is right there on the panel.
   - The hint ladder gained the stalled-queue verdict ahead of the
     generic refusal text: retick the port, purge, resend.

2. THE STUCK-JOB ACTIONS (the panel's new buttons)
   - Purge stuck jobs = SetPrinter level 0 command 3: deletes every
     job stuck in the WINDOWS queue. The hub's history rows stay -
     Reprint keeps working.
   - Resume queue = command 2: unpauses a paused queue.
   - POST /diag/printer/action {"name": ..., "action": "purge"|"resume"}
     is the API twin; each press re-runs the diagnosis.

3. THE RAW VIEWER (the "view option of this raw")
   - Every RAW history row with its file on disk gets an eye button
     -> /jobs/<id>/file?text=1.
   - The RAW DATA page renders the EXACT byte stream the hub handed
     the Windows spooler: at-a-glance chips (language, ^XA label
     count, ^PQ quantity, ^PW/^LL media size, ~SD darkness, ^XZ
     terminator, encoding, bytes), the full text with every ^XX/~XX
     command highlighted (control bytes dotted), a HEX view (offsets +
     ascii, first 64 KB) and the .prn download.
   - Read-only by design: the page never prints (Reprint stays the one
     deliberate way to feed paper).

4. GUIDE 8.1b (/docs/raw-denied)
   - "The queue ACCEPTED the job but nothing drains": the stale USB
     port walkthrough first, the stuck head job + Purge, bidirectional
     support, the print-directly bypass test, the RAW view and the
     ZD230 example.

QUICK FIX LIST FOR THE STUCK QUEUE
----------------------------------
1. RAW diag (Printers tab > the printer card) - it now says WHY:
   "the queue ACCEPTED the RAW job (N spooled) but it is NOT draining
   to port X" = stale USB port.
2. Unplug + re-plug the USB cable; note the port that lights up in
   Device Manager (Windows may have created USB006 while the queue
   still points at USB005).
3. Printer properties > Ports tab > tick the CURRENT port > Apply.
4. Press "Purge stuck jobs" in the RAW diag panel (or open "See what's
   printing" and cancel the stuck jobs), then send ONE fresh label.
5. Still stuck: untick "Enable bidirectional support" (Ports tab), try
   "Print directly to the printer" (Advanced tab), restart the Print
   Spooler service + power-cycle the printer.
6. Use the RAW view (the eye button on the history row) to see the
   exact bytes - if the ZPL looks right and the queue drains, the
   printer itself is next (power-cycle, media, driver reinstall).

Install: AdvPrint-Pro-Setup-3.5.40.exe (or replace the hub's
advprint.py and restart). AdvPrint-Pro.crx / the extension zip stay
compatible - same extension ID, no reload needed.
