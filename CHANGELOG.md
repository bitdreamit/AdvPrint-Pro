# Changelog - AdvPrint Pro (Advanced Printer)
by Bit Dream IT - Innovative Healthcare Solutions

## v3.5.41 - THE BROWSER-PRINT CHANNEL RELEASE (2026-12-19)

The owner: the RAW DATA view works (job #71 shows the exact 301-byte
ZPL), but rows #70/#71 die with a NEW failure mode - "StartDocPrinter
failed (winspool error 122)" (ERROR_INSUFFICIENT_BUFFER at the
document open - the ZDesigner language-monitor refusal) - while
"browser printer zebra own print well printer". The owner shipped the
official BrowserPrint.js-3.1.250 SDK. This release makes the hub speak
that protocol itself, so a wedged spooler can no longer swallow a
label.

- THE BROWSER-PRINT CLIENT: the hub talks to Zebra's own local service
  (127.0.0.1:9100 - GET /available, GET /default, GET /config,
  POST /write {device, data}; non-ASCII payloads ride the multipart
  blob write byte-exact), with a 5 s cached, best-effort probe.
- THE AUTO-FALLBACK: browserprint_channel = auto (default - spooler
  first, refused SETUP-phase jobs re-sent through Browser Print) |
  prefer (service first for Zebra queues) | off. Cannot double-print:
  the fallback fires only when nothing reached the device.
- THE PROOF ON THE ROW: jobs.channel = "browser-print", the ONE-UI
  row shows a 'via Browser Print' note, the RAW DATA viewer grows a
  channel chip + hint, the audit logs print.browserprint.
- THE DIAG GROWS THE CHANNEL: /diag/browserprint (facts + device
  match), POST /diag/browserprint/test (the small ZPL test label
  through the service), /health browserprint + browserprint_channel,
  RAW diag panel shows the service + 'Send test via Browser Print',
  StartDocPrinter errors decode the winspool code (122 =
  ERROR_INSUFFICIENT_BUFFER, 5 = ERROR_ACCESS_DENIED).
- GUIDE 8.1c "The Zebra Browser Print channel" + the 9e URL map rows +
  docs/DEVELOPER-API.md 3.11.

## v3.5.40 - THE STALLED-QUEUE + RAW-VIEWER RELEASE (2026-12-19)

The owner (AW diagnosis on the ZD230): "RAW accepted yes ... Jobs in
queue 4 ... but no label print through the printer, also needed view
option of this raw so it more clear what this raw data this printer
has received". The 3.5.39 diagnosis caught the REFUSED job; this run
exposed the NEXT failure mode: the queue accepts the RAW job, the hub
reports PRINTED, and the spooled jobs never drain to the (stale) USB
port - while Zebra Browser Print keeps printing over its own USB path.

- THE DIAGNOSIS READS THE QUEUE: EnumJobs (per-job id / doc / status /
  pages) + EnumPorts (the port list) join the panel; a stalled-queue
  verdict ("accepted but NOT draining - retick the port, purge, resend")
  leads the hints, ahead of the generic refusal text.
- THE STUCK-JOB ACTIONS: POST /diag/printer/action - purge (SetPrinter
  command 3, Windows queue only, hub history untouched) / resume
  (command 2); the panel grows both buttons and re-runs the diagnosis.
- THE RAW VIEWER: RAW rows get an eye button -> /jobs/<id>/file?text=1
  - glance chips (^XA count, ^PQ qty, ^PW/^LL, ~SD, ^XZ), highlighted
  ZPL text, hex view, .prn download; the page never prints.
- GUIDE 8.1b: "The queue ACCEPTED the job but nothing drains" - the
  stale USB port walkthrough, stuck head job + Purge, bidirectional
  support, print-directly bypass, the RAW view.

## v3.5.39 - THE RAW DIAGNOSIS RELEASE (2026-12-19)

The owner: "in real printer when connect it not print but
zdbrowser printer print" (history #35-#43: Sample label ->
ZDesigner ZD230-203dpi ZPL, RAW, all DEAD "StartDocPrinter
failed (winspool error 5 - the driver rejected the RAW job
before any byte was sent)" while A4 kept printing) and
"Docs - the full guide (with screenshots) http://127.0.0.1:9235/docs
is many backdated manay think are missing in there update doc
with base 3.5.38".

- WHY error 5: StartDocPrinter is the DRIVER/QUEUE refusing to
  open the RAW document BEFORE one byte is spooled (access
  denied at job open). Rendered A4/PDF printing is untouched.
  This is exactly what Windows protected print mode produces
  when it swaps the vendor driver for the Microsoft IPP Class
  Driver - and what a driver swap after a USB reconnect looks
  like. The hub now MEASURES it instead of guessing.
- THE RAW DIAGNOSIS: winspool_printer_diag() reads the Windows
  spooler directly (GetPrinterW level 2, GetPrinterDriverW
  level 6, EnumPrintProcessorDatatypesW; every probe
  best-effort - the diagnosis can never break the send) and
  answers the facts: driver name + version + date, port, print
  processor, the datatypes the queue accepts (RAW present?),
  the queue attributes (local / shared / network /
  work-offline / pending-deletion), the spooler status bits,
  the queued job count and the Windows user the hub runs as.
- EVERY SETUP-PHASE ERROR TEXT NOW CARRIES THE DIAGNOSIS:
  raw_print_windows appends a one-line summary + the first
  targeted hint to the OpenPrinter / StartDocPrinter /
  StartPagePrinter failure messages - the DEAD row itself says
  WHY ("driver=Microsoft IPP Class Driver port=USB003
  proc=winprint RAWok=NO ... | the queue sits on the Microsoft
  IPP Class Driver - the vendor driver was REPLACED (Windows
  protected print mode?): turn it off and reinstall the
  ZDesigner driver - /docs/raw-denied").
- THE RAW DIAG BUTTON: every printer card gets a RAW diag
  button -> the new GET /diag/printer?name=... (+ /api/diag/
  printer, token-gated like /printers) -> a readable panel with
  the facts table, the fix highlighted in amber and a link to
  guide section 8.1.
- THE DOCS GUIDE CAUGHT UP (the owner's "many backdated"):
  new section 8.1 "The RAW label job is DEAD - winspool error
  5" at /docs/raw-denied (also in the TOC + the friendly 404
  list) with the FULL walkthrough - what the diag line means,
  Windows protected print mode (the exact Settings path to
  turn it off + reinstall the vendor driver), the driver-lost-
  after-USB-reconnect case, Work Offline, the spooler restart,
  the Generic / Text Only fallback queue step-by-step, and WHY
  Zebra Browser Print still prints while the queue refuses RAW.
  The guide also gains printer_type in the 4.2 options table,
  the printLabel kind:"txt" example in 9a, the /printers/
  set-type + /diag/printer rows in the 9e URL map, the RAW diag
  button in 3.3's button list and the "queue must sit on the
  vendor driver" note in 9c.
- docs/DEVELOPER-API.md gains 3.8 GET /diag/printer.

## v3.5.38 - THE TYPE-ROUTE RELEASE (2026-12-17)

The owner: "in printer settinting defaut printer print ok / but
simple every printer kind/type if diffrent type seted defaut for
this printer it managed auto print this seted type easy / suppost
Hp printer is defaut it print all / same time ZDprinnter suppos on
and set zpl or text ... await window.advprint.printLabel(type/kind=
zpl/txt it must print using printer that is type zpl if no
zpl/text exist it try defefaut simpe change in Developer api and
printer default type it be by default all type input select
diffrent type for this printer to solve ... type/kind = selecct
zpl then select printer, agign type/kind = select option pdf, this
type selected extention type override default printer easly so
easy maanged no needed to send specific printer with name
mandatory".

- PER-PRINTER DEFAULT TYPE + TYPE ROUTES, ONE source of truth:
  config.json "type_routes" - an ORDERED
  [{"kind": "zpl", "printer": "ZDesigner..."}] list. Every printer
  card in the console PRINTERS tab gets a Type select (All /
  default, ZPL label, Text / ESC-POS, PDF, Image, Web page -
  default All = print everything like before) that PROMOTES that
  printer to the top of its type's rows (POST /printers/set-type
  {name, type} is the API twin); GET /printers answers every
  printer with its "type". The TYPE ROUTES card edits the rows
  directly (add / remove / up / down / Save, POST /config
  {type_routes}, validated + capped at 32, first match wins,
  several rows of one type = a fallback chain).
- THE TYPE ROUTER (resolve_printer_for_kind + job_route_kind): a
  job WITHOUT an explicit printer walks the route rows of its
  type IN ORDER and prints on the FIRST printer that is INSTALLED
  and VISIBLE - a hidden or uninstalled typed printer (the
  owner's manual enable/disable case) falls to the next row of
  that type, then to the default printer ("if no zpl/text exist
  it try default"). Derived types: raw+lang=zpl -> zpl,
  raw+lang=escpos -> text, thermal -> text, a4 -> pdf,
  page -> web, image -> image. Applied in POST /print (no
  printer field), in GET /print/zpl (no ?printer= -> the zpl
  route) and in POST /testprint (thermal -> text type, a4 ->
  pdf type). With NO routes configured NOTHING changes - the
  classic Selected / IP / OS-default chain stands.
- THE DEVELOPER API: window.advprint.printLabel({kind:
  "zpl"|"text"|"escpos"|"pdf"|"image"|"web", text | url |
  pdfBase64 | pdfUrl | imageBase64 | html | pageUrl | rawBase64,
  title, copies, priority, printer?}) - ONE call sends
  "printer_type" to the hub so the TYPE ROUTER picks the printer
  (no printer name mandatory any more; kind aliases label/zebra/
  txt/receipt/a4/img/page accepted; kind:'zpl' streams text
  verbatim with a ^-command guard, kind:'escpos' sends a raw
  ESC-POS stream, kind:'url' downloads first); POST /print
  accepts the same printer_type (aliases printer_kind / type) and
  the /print answer reports "printer" + "routed_by" (explicit |
  route | default) + echoes "printer_type".
- POST /testprint FIX: the console printer-card Test Page button
  POSTs /testprint but ONLY the GET variant existed - every press
  died with "unknown endpoint" on 3.5.37. The POST twin renders
  the same test page, honours the explicit printer and type-routes
  when none is given.
- Console: the TYPE ROUTES editor card (Add / Save routes, row
  up/down/Remove, dirty-guard against the 3 s poll), the printer
  card Type select with toast + rollback on error, and the card
  line shows "type: zpl" next to the driver name. Version
  fallbacks bumped.
- Docs: docs/DEVELOPER-API.md 2.5 printLabel reference + 3.7 TYPE
  ROUTES guide (+ printer_type in the option table, routed_by in
  the response notes); docs/LARAVEL-ZPL-PRINTING.md section 8 -
  the "Page content + ZPL label page" rule pitfall (a PURE URL
  rule streams ZPL as lang=escpos receipt junk on a Zebra) and
  the inline-vs-attachment Content-Disposition warning.
- BUILD KIT FIX: installer/setup.nsi now carries 3.5.38 (OutFile,
  VIProductVersion / FileVersion / ProductVersion, the
  "DisplayVersion" uninstall-registry value and the setup-name
  strings). A version bump that misses setup.nsi used to abort the
  NSIS stage with "OutFile is 3.5.37 - update it to ..."; build-all
  now AUTO-SYNCS those version strings from the release version and
  keeps building (same self-heal philosophy as the install-script
  re-staging).
- GUIDE REFRESH: the /docs full guide was still the v3.5.19-era text
  (no Auto-Print rule types, no URL print, no Laravel kit, no printer
  types). It now covers the CURRENT product: 3.3b Printer types &amp;
  the TYPE ROUTES card (with fresh console screenshots of the Type
  selects + the routes card), 3.5b ZPL label pages &amp; raw streams
  in rules (the lang=escpos pitfall + the inline Content-Disposition
  warning), 4.4 who prints the job (explicit &gt; type routes &gt;
  default), 9a printLabel(), 9b printer_type + routed_by +
  /testprint routing, 9f ONE URL prints one label (GET /print/zpl +
  POST /print/combo + the Zebra Browser Print 9100 coexistence),
  9g Laravel (the kit, the text/plain inline route, the server-side
  printer_type example), the 9e URL map rows, and the config bullet
  (type_routes + raw-port fallback). New section addresses:
  /docs/printer-types, /docs/zpl-labels, /docs/laravel (+ the
  /content/ aliases and TOC cards). The standalone
  docs/AdvPrint-Pro-Full-Guide.html + .pdf are re-exported from the
  same embedded text (scripts/export_docs_3538.py), and
  scripts/shoot_v3538.py / verify_docs_3538.py keep the screenshots
  and the section checks reproducible.

## v3.5.37 - THE URL-PRINT RELEASE (2026-12-17)

The owner: "hor my any areare specific url to hit and print
through zpl please jsujjext rule and js script laravel url and
controller code how managed any where just click buton to print
zpl ... some so when lab receipt print using specific pdf same
time zpl to another print lavel same time ... zebra browser
print driver not run same time 9100 prort used same time it
create a probelm also also solvethis probelm".

After the 3.5.36 RAW-SPOOL FIX the labels really print (history
shows PRINTED for #28-#31), so this release builds the URL
layer on top of the WORKING base:

- GET /print/zpl (+ /print/label, /api/print/zpl,
  /api/print/label): ONE URL prints ONE ZPL label - ?text=
  (urlencoded ^XA...^XZ) or ?url= (a .zpl / plain-text URL the
  hub downloads, SAME SSRF guard as pdf_url, redirects
  re-guarded) + &token= (query token - every GET endpoint
  already accepts it) + &printer= / &title= / &copies= /
  &priority= / &queue=true / &dedupe=false. Instant by default
  (queue mode off, own thread); an unknown printer answers 400
  with the installed list.
- POST /print/combo (+ /api/print/combo): receipt PDF + ZPL
  label in ONE request, BOTH printers at the SAME TIME (queue
  mode off, own threads). JSON {receipt,label} or multipart
  (Http::attach('pdf', $bytes) + label_* fields). Both halves
  validated BEFORE one job fires; the answer carries both job
  ids; one audit row keeps the pair together.
- THE ZEBRA 9100 FIX: Zebra Browser Print listens on 9100 too -
  whichever app started second lost the bind. The hub's
  JetDirect listener now walks 9100 -> 9101 -> 9102
  (raw_printer_fallback, default ON), /health reports the
  ACTUAL port (raw_printer_port) next to the configured one
  (raw_port_configured), the firewall helper opens the fallback
  ports as well, and raw_printer_port 0 disables the listener -
  the hub's own RAW/ZPL printing goes through the Windows
  spooler and never used 9100.
- THE LARAVEL KIT: laravel/ ships config/advprint.php,
  routes/advprint.php, AdvPrintController, AdvPrintZpl (tube
  label builder), advprint.js (browser helper), a demo blade
  and README; docs/LARAVEL-ZPL-PRINTING.md is the full recipe
  book. The extension version moves to 3.5.37 with the hub
  (the features themselves are hub-side; the embedded
  EXT_ZIP_B64 + signed CRX are rebuilt so the hub serves the
  matching extension).

## v3.5.36 - THE RAW-SPOOL FIX (2026-12-17)

The owner: "#23 2026-12-17 16:36:23 Sample label ZDesigner
ZD230-203dpi ZPL RAW DEAD argument 3: TypeError: expected
LP_c_void_p instance instead of pointer to DOCINFO1".

The reason column the v3.5.35 release put on every DEAD row
exposed the REAL root cause: `raw_print_windows` declared
`StartDocPrinterW.argtypes = [c_void_p, DWORD,
POINTER(c_void_p)]` and then called `StartDocPrinterW(h, 1,
byref(DOCINFO1))`. ctypes rejects a byref(DOCINFO1) for an
LP_c_void_p argtype AT CALL TIME with exactly that
ArgumentError - so EVERY Windows RAW (ZPL / ESC/POS) job died
in the SETUP phase before ONE byte reached the printer. The
hub had already answered ok:true / status:"printing" (that
only means the job was ACCEPTED - the worker prints after the
response), so the labels never came out and the history showed
DEAD.

- THE PROTOTYPE: arg 3 is now POINTER(DOCINFO1) and DOCINFO1
  declares real LPCWSTR (c_wchar_p) members assigned as Python
  strings so the struct owns its buffers (the old
  cast-to-c_void_p pattern stored raw addresses of TEMPORARY
  c_wchar_p objects - a use-after-free).
- THE BELT-AND-BRACES GUARD: a winspool call rejected by
  ctypes in the SETUP phase (any future prototype mismatch)
  raises RawSpoolSetupError - retryable with the normal
  backoff, never a silent DEAD row.
- THE REST OF THE 3.5.35 CONTRACT STANDS: setup-phase failures
  (printer not reachable / StartDocPrinter / StartPagePrinter)
  auto-retry 10 s / 20 s; mid-stream failures (bytes already
  flowing) keep the no-auto-retry dead-letter rule;
  WritePrinter verifies every byte.
- The extension version moves to 3.5.36 with the hub (the fix
  itself is hub-side; the embedded EXT_ZIP_B64 + signed CRX
  are rebuilt so the hub serves the matching extension).

## v3.5.35 - THE DEAD-HISTORY FIX (2026-12-17)

The owner: "#19/#20 Sample label, #21 Sample label-reprint (ZDesigner
ZD230-203dpi ZPL, RAW) show DEAD in the history with a Reprint button -
in history it show Dead - while the console proves the label workflow
kept printing ([AdvPrint] result ok:true status:"printing", [Print]
Printed ... in 995ms)".

- THE SETUP-PHASE AUTO-RETRY: RAW (ZPL / ESC/POS) jobs never
  auto-retried - the v2.9.1 rule exists to protect medical labels from
  DUPLICATES, and it is correct for MID-STREAM failures (bytes already
  flowing to the device, the label may be half-printed). But the same
  rule also caught SETUP-PHASE failures (OpenPrinterW "printer not
  reachable" / StartDocPrinter / StartPagePrinter) where NOT ONE byte
  ever reached the printer - so one busy Windows-spooler / driver
  moment dead-lettered three labels in a row and the workflow stopped
  until somebody clicked Reprint. Those failures now raise
  RawSpoolSetupError and get the NORMAL exponential backoff
  (retry_base_seconds: 10 s / 20 s) - the job self-heals and the
  history shows PRINTED. Retrying a setup failure can never duplicate
  a label because nothing was ever sent.
- MID-STREAM FAILURES KEEP THE NO-AUTO-RETRY RULE: WritePrinter
  errors and no-answer timeouts still land in the dead-letter list
  (one Reprint click reprints them on purpose).
- THE REAL REASON ON EVERY ROW: the ONE-UI history table shows the
  stored error text right under the status chip (dead / failed /
  held / retrying rows) and the classic console history shows it
  next to the status - "Dead" never arrives without its reason
  again (the exact winspool error code says WHY the send was
  refused; the extension popup already showed the text).
- THE SHORT-WRITE GUARD: WritePrinter now verifies the spooler
  accepted EVERY byte it was given - a short write fails loudly
  with "WritePrinter accepted only N of M bytes (label may be
  incomplete)" instead of silently reporting a printed label.
- The extension version moves to 3.5.35 with the hub (the fix
  itself is hub-side; the embedded EXT_ZIP_B64 + signed CRX are
  rebuilt so the hub serves the matching extension).

## v3.5.34 - THE CENTER STATUS FIX (2026-12-09)

The owner: "Hub offline - jobs are saved and will retry / Retry now /
Power: Hub not reachable. Start it: python advprint.py serve - connect
hub print from also print work but view it extention show hub offline,
work but why show hub offline i think it show status off 127.0.0.1 but
it connected enterpchub, also option not goes ceter pc view not goes,
chrome extention diffrent pc connect bug exist".

- THE ACTIVE-HUB STATUS: the popup said HUB OFFLINE while every job
  printed fine through the CENTER hub, because the hubStatus probe
  ALWAYS asked the SELF hub (127.0.0.1:9235) and, with Share Send off,
  answered with that result alone - printing used the ACTIVE hub (the
  self/center ladder) but the status did not. Now the status comes
  from the SAME active hub the printing uses: a child PC printing
  through the center shows "Connected - hub v... on ... (center hub)",
  and when the center is down the banner + hint name the CENTER hub
  and the fix on THAT PC (start AdvPrint Pro there + FIX-FIREWALL.bat
  on that PC) instead of "start it: python advprint.py serve" (which
  would start the wrong PC's hub).
- THE OPTIONS PAGE FOLLOWS THE ACTIVE HUB ("option not goes ceter pc
  view not goes"): the page probed ONLY hubUrl (127.0.0.1) and the hub
  address row was display:none forever, so a child PC dead-ended on
  "No answer from 127.0.0.1" with no way to even type the center
  address. Now: the address row is ALWAYS visible, the page resolves
  the ACTIVE hub (background hubState), "Use this hub" runs the SAME
  pairing handshake as the popup Setup panel (loopback = This PC hub,
  LAN address = the center + centerToken, exact firewall/token error
  reasons), the token lands in the RIGHT field (token vs centerToken),
  and when the center hub answers, its console opens in a new tab (the
  same "Options opens the console" behaviour the local hub always
  had) while the card keeps the extension's own settings.
- THE CACHE + SYNC FIX: config changes written from OUTSIDE the
  background (options page storage writes) now invalidate the
  background config cache + the self/center probe cache instantly -
  before, a hub switch could stay invisible to the print path until
  the service worker was killed. The rules mirror, the ext_prefs sync
  and the extension update check follow the ACTIVE hub too (a child
  PC used to sync its rules into nothing and never saw hub-served
  updates); token auto-heal + tokenDetect heal the ACTIVE hub's OWN
  token field (token vs centerToken, loopback-guarded, so a healed
  local token can never overwrite the center profile).
- THE HUB-SERVED EXTENSION REBUILT: EXT_ZIP_B64 (the ZIP way child
  PCs install from the center hub) and the signed CRX (same extension
  ID likldbkamojokkfdlcjibiljpgbbnohc) now carry 3.5.34.
- Carried unchanged: everything from 3.5.33 (THE COMPLETE BASE) and
  every older release.

## v3.5.33 - THE COMPLETE BASE - THE WORKING 3.5.25 TREE + EVERY LATER FEATURE (2026-12-09)

The owner: "copy https://github.com/bitdreamit/AdvPrint-Pro/archive/
refs/tags/v3.5.25.zip work fine other later all version probem. now
3.5.32 instailation failed base 3.5.25 then add later all version
seture in latest 3.5.33".

- THE SIGNING KEY IS BACK IN THE RELEASE ZIP: extension-signing/
  advprint-printer.pem (byte-identical to the key every release
  since 3.5.25 signed the CRX with) ships again, and the .gitignore
  lines (*.pem, extension-signing/) that let an export silently
  drop it are gone - build-all's REQUIRED_TREE_FILES preflight
  passes and AdvPrint-Pro-Setup-3.5.33.exe builds (the 3.5.32
  source zip shipped WITHOUT the key, which is why the build
  stopped at "MISSING 1 file(s): extension-signing/advprint-
  printer.pem" and the installation failed).
- THE COMPLETE BASE: the tree is the complete WORKING v3.5.25
  product (all 430 files - pem, content scripts, i18n.js,
  managed.json, installers, docs, tests) with EVERY later-version
  feature on top and nothing dropped: ONE UI console (17 tabs),
  LAN sharing + mDNS domain, IPP 631 + RAW 9100 + fast print,
  fleet peers + /api/peers, rules, ONE CONFIG FILE + TOKEN
  FINGERPRINT, /api/local-token, /connect OPTION A, the printto
  backend, the data-folder migration, run_hub.bat/.sh +
  FIX-FIREWALL.bat.
- THE LAN FIX STAYS factory-ON: share_lan true + the one-time
  marker migration, the LAN listener binds EVERY interface
  (IPv4 + IPv6), /health carries hub_fw, the console LAN card
  blocked note + UAC fix, the boot log LAN URLs + FIREWALL
  warning, doctor reports LAN sharing + the firewall rule,
  FIX-FIREWALL.bat adds TCP 9235 + UDP 5353 inbound in one
  double-click - other phones / PCs open /send and /ui with the
  token.
- Carried unchanged: everything from 3.5.32 (REAL HUB BACK II)
  and every older release.


## v3.5.32 - THE REAL HUB BACK II - THE FULL SOURCE ZIP + EVERY 3.5.30 FEATURE AGAIN (2026-12-08)

The owner: "your 3.5.31 full bug and incomple" + the build-all
preflight "MISSING 1 file(s): extension-signing/advprint-printer.pem".
Built FROM the complete v3.5.30 source zip, updated to 3.5.32.

- THE LAN FIX (same-day update, the owner: "other phone or pc cant
  access /send or /ui - only own pc it work"): LAN sharing
  factory-ON (share_lan true) + one-time .lan-open-migrated-3532
  migration for configs saved by older releases (the old false
  default sat in every existing config.json and the hub answered
  on 127.0.0.1 only); /health carries hub_fw; the console LAN card
  shows the blocked note + one-click UAC fix; the boot log prints
  the LAN URLs other devices use + a FIREWALL warning; doctor
  reports LAN sharing + firewall rule; FIX-FIREWALL.bat ships at
  tree root and in the Setup exe (TCP 9235 + UDP 5353 inbound in
  one double-click).
- THE FULL SOURCE ZIP AGAIN: the signing key
  extension-signing/advprint-printer.pem, the extension content
  scripts (content/api.js, content/hook.js, content/relay.js),
  i18n.js, managed.json and all 466+ tree files ship in the release
  source zip - build-all's REQUIRED_TREE_FILES check passes and
  AdvPrint-Pro-Setup-3.5.32.exe builds again (this is why no hub
  could be built - and run - from the 3.5.31 zip).
- THE DATA FOLDER MOVE IS BACK: %LOCALAPPDATA%\AdvPrintPro on
  Windows / ~/.advprint-pro on Unix stays the canonical data folder,
  with the one-time _migrate_legacy() copy of the old ~/.advprint -
  tokens, pairings, printers and history stay where 3.5.30 put them.
- THE PRINTTO BACKEND IS BACK: ShellExecuteW printto prints silently
  on a PC without SumatraPDF before any install hint.
- THE LAN PEERS REST IS BACK: GET/POST /api/peers +
  POST /api/peers/remove + the console Peer PCs card manager + the
  #peer= one-click hand-off bar.
- CARRIED FROM 3.5.31: ONE CONFIG FILE (canonical scan + adopt),
  TOKEN FINGERPRINT sha256[:8] (/health, 401 hints, boot guard,
  token / doctor), GET /api/local-token (loopback), /connect OPTION A
  FIRST (extension-only + copy-token), /connect/pair + /connect/status
  (THE SIMPLE CONNECT).
- THE EMBEDDED KIT at 3.5.32: scripts/embed_console.py re-embedded
  the ONE UI console (Peer PCs card restored) and the extension zip
  (manifest.json 3.5.32 at the zip root) into BOTH advprint.py
  copies; the unix/windows twins are byte-identical.
- TOOLING: setup.nsi 3.5.32 (OutFile + VIProductVersion +
  DisplayVersion), build-all.py header # 27, run_hub.bat / run_hub.sh
  launch the REAL hub engine directly with the doctor hint.

## v3.5.31 - ONE CONFIG FILE + TOKEN FINGERPRINT - THE REAL HUB BACK (2026-12-08)

The owner: "not run hub any more it has probelm advprint dont run any
more" - an experimental slim rebuild (the 3.5.30 / 3.5.31-slim files)
had replaced the real product's engine and extension with a reduced
hub, and running installs lost the product they knew. This release
puts the COMPLETE working 3.5.29 product back into the tree and adds
the token-trust fixes on top of it.

- THE REAL HUB BACK: tool/*/hub/advprint.py is the full 3.5.29 engine
  again (THE ONE UI console, LAN sharing + IPP + RAW + mDNS, fleet +
  rules + queue + service + tray, the extension with its content
  scripts). Every slim-rebuild file is gone; the unix/windows twins
  are byte-identical again.
- ONE CONFIG FILE (the "same token different time show different
  result" kill): the first 3.5.31 boot scans every known config.json
  folder (~/.advprint, LOCALAPPDATA/AdvPrintPro, APPDATA/AdvPrintPro,
  ~/.advprint-pro, ~/.config/advprint-pro, ~/.printhub, the hub
  folder). ONE canonical config stays in the data dir; when a NEWER
  copy carries a DIFFERENT token its token + port are adopted once
  (marker .config-merged-3531, loudly logged, the other file stays as
  a backup). 'doctor' lists every candidate with its fingerprint.
- TOKEN FINGERPRINT (sha256(token), first 8 hex): /health carries
  token_fp + config_file; every 401 hint shows the SENT fingerprint
  vs the HUB fingerprint; the second-instance boot guard compares the
  running hub's fingerprint with this start's and names BOTH config
  files; 'token' and 'doctor' print it. Same 8 chars on both sides =
  same token; different = another config file is in play.
- GET /api/local-token (loopback only): the hub PC can always read
  its own token + fingerprint + config path + a ready dashboard link
  - a locked or stale dashboard is one curl away from fixed.
- /connect OPTION A FIRST: the invite page leads with the
  extension-only path (install ONLY the extension on the visiting PC
  - no hub install - with a one-click copy-token button); the full
  peer-hub install stays as Option B.
- Version surfaces bumped everywhere (engine, ONE UI, extension,
  gui_app, Setup EXE, deb); every 3.5.29 feature is carried
  unchanged.

## v3.5.29 - THE SIMPLE CONNECT - ONE ADDRESS + ONE TOKEN + ONE CONNECT (2026-12-07)

The owner: "no install hub only chrome extention center pc ip:port
and token add click connect but not connect it centerbub is too
complecacted give mescreen shoot and update documentatoion docs also.
connect extention hit center hub then center hub show list then
connect alow simple process and fast connect need now fleet is very
complected no one can connect now. update simlesimply and profetional
and easy and extention when connect other it option gose ui access
own related".

- THE SIMPLE CONNECT endpoints: POST `/connect/pair` + GET
  `/connect/status` work on EVERY hub role (standalone included).
  The extension sends its id + name + version with the hub token;
  the hub answers with its name / version / default printer and
  lists the extension in its registry. The TOKEN IS THE APPROVAL -
  no role switch, no join link, no PENDING friction on the simple
  path. Wrong token = 401 with the exact fix in plain words.
- THE CONNECTIONS CARD (Console > Fleet, first card, every role):
  the extensions + PCs paired with THIS hub - ONLINE chips, Remove,
  Approve when pending - plus the one-paragraph how-to. The old
  full-column table stays for the central role as Fleet detail.
- THE POPUP: the setup panel is now SIMPLE CONNECT - the mode picks
  itself from the typed address (loopback = this PC's hub, anything
  else = the center) and Connect does the REAL handshake: the pill
  goes green with the hub's own name, or the popup shows the exact
  reason (wrong token / cannot reach + the TCP 9235 firewall hint).
- THE EXTENSION'S OWN OPTIONS VIEW: when printing through ANOTHER
  PC's hub the options page shows ONLY the extension's own related
  settings - its printer choice + its own history on THAT hub -
  instead of dragging the user into the full console.
- Carried unchanged: the whole 3.5.28 THE SETUP PANEL + FLEET
  PREMIUM & SECURE, the 3.5.27 THE FLEET, the 3.5.26 THE ONE
  PRINTER IP, the 3.5.25 ZIP delivery and every older feature.

CARRIED UNCHANGED: the 3.5.28 THE SETUP PANEL release and the full
history below.

## v3.5.28 - THE SETUP PANEL + THE ONE CHOICE PER HUB + FLEET PREMIUM & SECURE (2026-12-06)

The owner: "every thing existing 3.5.27 same need extra topup same
but needed extar setup option like to connect center hub if no hub
exists in this pc or uant connect diffrent hub used , if connect
this exosting hub or other pc hub goes when option button clock ,
also default printer is on every extention own chouse so sepereated
by ip of own network ip but bydefault center hub default printer but
can choose own chose aso and managed own history etch update 3.5.28
bumpversion base 3.5.27 fleet need more premioum option and neded
seture add".

- THE SETUP PANEL (extension popup): the status pill grows a Setup
  toggle that shows/hides the hub panel - "This PC hub" or "Center /
  other PC" + address + token + Connect. No hub on this PC, or a
  different hub wanted: paste the other PC's address and Connect -
  the extension prints through it. Connect switches hubs in ONE
  click, the panel auto-hides on success, the open/closed state is
  remembered (advSetupOpen), and the status line names the ACTIVE hub
  ("(center hub)"). New background handlers: `hubConnect`,
  `activeHub`, `extHistory`.
- THE ONE CHOICE PER HUB (per network ip): the popup printer memory
  is keyed by the ACTIVE hub's host:port (`advPrinterMem`) - the
  center hub keeps its own remembered printer, this PC's hub another
  one. The DEFAULT on open stays the hub's (center hub's) default
  printer; the user can always pick their own (remembered per hub).
- MANAGED OWN HISTORY PER HUB: the extension's own print history is
  kept keyed by the hub ip:port (`advHistoryMem`) beside the flat
  compat layer - updated on EVERY job and on every verify outcome;
  Clear history wipes the active hub's slice with the hub's.
- FLEET PREMIUM (center): `fleet_approve` (manual node approval - a
  PENDING node stays connected but its history does NOT merge and its
  printers stay unlisted until Approve), `fleet_node_limit` (0 =
  unlimited; a join beyond it is refused 403), `fleet_history_days`
  (auto-prune ingested fleet history older than N days on every
  heartbeat) + POST `/fleet/approve` + the PREMIUM card in Console >
  Fleet (Approve/Deny buttons in every node row, PENDING chips,
  pending counter).
- FLEET SECURE (center): `fleet_join_nonce` (when set the join link
  must carry `&nonce=`; POST `/fleet/rotate-join` mints a fresh nonce
  and instantly kills every old link), the heartbeat rate limit (429
  + retry_after when a node beats faster than 5 s), GET `/fleet/audit`
  + the `fleet_audit` table (joins, approvals, denials, removals,
  rotated links, refused joins - last 500) + the Audit trail card.
- Carried unchanged: the whole 3.5.27 THE FLEET, the 3.5.26 THE ONE
  PRINTER IP, the 3.5.25 ZIP delivery and every older feature.

CARRIED UNCHANGED: the 3.5.27 THE FLEET (the center hub manages
everything) and the full history below.

## v3.5.27 - THE FLEET - THE CENTER HUB MANAGES EVERYTHING (2026-12-06)

The owner: "now base 3.5.26 update better vesrsion every pc needed
installed adbprinter hub if use advprinter extention crx, how hub
update so that center hub can handel extention also and managed, so
center pc, or indevidual pc advprinter hub independent / no indepented
both can maanged setip extra option setting togol seiing to setup
diffrent ip and setting related so option click to connect center hub
with/without own setup on this pc and panged history of own and other
so it be more professional".

- THE FLEET ROLES: `fleet_role` = standalone (the default - every
  existing hub behaves exactly as before, fully independent) |
  central | node. Console > Fleet switches the role in one click;
  `/health` carries `fleet_role`, `fleet_status`, `fleet_join_url`,
  `fleet_nodes`, `fleet_share_paused`.
- THE CENTER: the ONE-CLICK JOIN PAGE (`/fleet/join?token=...`) hands
  the operator a copyable join link; the node registry lives in the
  `fleet_nodes` table; GET `/fleet/nodes` + GET `/fleet/history`
  (own + every connected PC's rows MERGED, badged with the PC's name,
  ids `F<n>`) + POST `/fleet/register` / `/fleet/heartbeat` (always
  token-checked) + POST `/fleet/remove` (management-gated).
- THE NODE: paste the join link (Console > Fleet > Connect to central
  hub) and the hub heartbeats every 20 s - printers + recent history
  push to the center (UPSERT by (node_id, job_local_id), 200
  events/beat, 5000-row cap, `fleet_token` masked in /config);
  Disconnect returns to standalone in one click; the node console can
  show the center's merged history through its own hub
  (`/jobs?fleet=1` server-to-server proxy).
- WITH/WITHOUT OWN SETUP: `fleet_keep_local` True = own LAN sharing
  continues; False = `fleet_share_paused()` - one gate switches the
  node's own LAN listener, mDNS adverts and /ipp/print OFF while
  connected (printing on this PC keeps working).
- THE EXTENSION WITHOUT A LOCAL HUB: the extension Options page grows
  a real HUB ADDRESS setting (address + token + Use this hub) - a PC
  with NO AdvPrint hub prints through the center hub directly.
- Carried unchanged: the 3.5.26 THE ONE PRINTER IP + the 3.5.25 ZIP
  delivery and every older feature.

CARRIED UNCHANGED: the 3.5.26 THE ONE PRINTER IP (the URL you type
stays) and the full history below.

## v3.5.26 - THE ONE PRINTER IP - THE URL YOU TYPE STAYS + THE MULTIHOMED mDNS A RECORDS (2026-12-06)

The owner: "ipp off diffrent pc show own pc ip or own network ip auto
suppos ipp://192.168.1.101:9235/ipp/print add but this pc ip
192.168.1.102 when this pc ipp://192.168.1.101:9235/ipp/print manually
this it auto goes ipp://192.168.1.102:9235/ipp/print need fixed
version 3.5.26".

- THE ONE PRINTER IP: every server-side printer URL used to be built
  from `lan_ip()` - the address the DEFAULT ROUTE uses. On a hub PC
  with two live IPv4s on the same subnet (Wi-Fi + Ethernet, or a
  VPN/virtual adapter) that probe could answer with the OTHER
  192.168.1.x address than the one the LAN knows the hub by, so the
  QR codes, the IPP `printer-uri-supported` list, the mDNS A record
  and the boot JSON all advertised an address different from the one
  the console showed - and Windows, which binds an added queue to the
  ADVERTISED URI and merges discovery + manual add by the printer
  UUID, silently "auto went" from the typed IP to the other one. Now
  `printer_ip()` is the ONE canonical address: the `hub_ip` pin when
  set, else the IPv4 sharing the default gateway's subnet (/24, then
  /16), else the old probe - and EVERY surface uses it (IPP URIs,
  queue URLs, send/invite links, both QR payloads, selftest, landing
  page, mDNS A record, boot JSON, /health).
- THE URL YOU TYPE STAYS: the EXACT URI the client asked for now
  LEADS `printer-uri-supported` (the echo used to be inserted at
  index 2, after the canonical pair, so Windows adopted the
  advertised address). A manually added
  `ipp://192.168.1.101:9235/ipp/print` keeps that address - the hub
  echoes it FIRST in every IPP answer.
- THE PRINTER IP PIN IN THE CONSOLE: the add-printer card leads with
  the canonical URL row (badged PRINTER IP, server truth from
  `BOOT.printer_ip`), lists EVERY interface IP as a copyable
  `ipp://` chip (PRINTER IP + PINNED badges) and grows the
  Printer-IP picker (`hub_ip` config key, validated against this
  PC's own IPv4 addresses, empty = auto) for two-NIC PCs.
- MULTIHOMED mDNS A RECORDS: every announce and answer carries the
  hub's OTHER IPv4s as additional A records next to the canonical
  one; the responder tracks the whole address-set and re-announces on
  any NIC/DHCP change; a client that cannot reach the first address
  tries the next one.
- Carried unchanged: the 3.5.25 EXTENSION ZIP DELIVERY (the ZIP way
  in, the auto-deleted .crx out) + the one-click mDNS firewall fix,
  the 3.5.24 DOMAIN MODE RELIABILITY (resolver drain fix, default
  advprint.local + migration, QR/caption match, hub_mdns_fw
  diagnosis) and every older feature.

CARRIED UNCHANGED: the 3.5.25 EXTENSION DELIVERY FIX (the ZIP way in,
the auto-deleted .CRX out, the one-click mDNS firewall fix) and the
full history below.

## v3.5.25 - EXTENSION DELIVERY FIX - THE ZIP WAY IN, THE AUTO-DELETED .CRX OUT + THE ONE-CLICK mDNS FIREWALL FIX (2026-11-30)

The owner: "advprint.local only same pc work diffrentpc not work. but
main problem download extention crx automatically block by browser not
installed and nor download complete browser auto delete this extention
.crx fixed 3.5.25 based on 3.5.24".

- THE EXTENSION ZIP DELIVERY: Chrome's Safe Browsing flags a .crx
  downloaded from outside the Chrome Web Store as a dangerous file and
  DELETES it the moment the download completes, and Chrome refuses to
  open a .crx by hand at all - the .crx was never meant for humans.
  The hub now embeds the unpacked extension as a ZIP (EXT_ZIP_B64,
  filled by the same embed step that carries the ONE UI) and serves it
  OPEN at `/extension/advprint-pro-extension.zip` (attachment; a newer
  `AdvPrint-Pro-Extension-*.zip` dropped next to the crx wins, a
  source-tree run zips `extension/` on the fly). Any PC on the LAN
  downloads the ZIP over ip:port, unzips and Load-unpacked it - the
  install that works on Chrome / Edge / Brave / Vivaldi / Chromium /
  Opera with Developer mode, no Store, no policy.
- THE CONSOLE LEADS WITH THE ZIP WAY: the Extension tab's first card
  is "Install on this PC - the ZIP way" (one-click Download extension
  ZIP + the 4-step Load-unpacked guide + the Firefox temporary note);
  the old Download CRX button is re-labelled "Download CRX (policy
  only)" with a readable warning that Chrome DELETES .crx downloads -
  the .crx endpoints stay for the ExtensionInstallForcelist policy
  installer and Chrome's updater (the machine paths that DO work);
  /extension/info carries zip_url and the /extension landing page
  leads with the ZIP + steps.
- THE ONE-CLICK mDNS FIREWALL FIX: POST /tool action
  `fix-mdns-firewall` runs ONE elevated netsh (single UAC prompt, the
  fw-allow shape) that deletes + re-adds the "AdvPrint Pro mDNS"
  UDP 5353 inbound rule, resets the 30 s check cache, re-checks and
  audits; the LAN Domain card grows a "Fix firewall (UAC)" button
  shown whenever hub_mdns_fw is false - a portable install, a cleanup
  tool or a deleted rule no longer requires re-running Setup.
- ANDROID NOTE: the Domain card note now also says Android browsers do
  not resolve .local names at all (use the ip:port link or the QR on
  Android - the OS add-printer path DOES speak mDNS).
- Carried unchanged: the 3.5.24 DOMAIN MODE RELIABILITY (resolver
  drain fix, RFC 6762 answer polish, default advprint.local +
  migration, QR/caption match, hub_mdns_fw diagnosis), the 3.5.23
  DOMAIN MODE (ip:port AND domain:port, custom unique domain, conflict
  rename, ipp:// doc fix) and every older feature.

CARRIED UNCHANGED: the 3.5.24 DOMAIN MODE RELIABILITY (the name
resolves on OTHER devices - the drain fix; default advprint.local; the
QR/caption match) and the full history below.

## v3.5.24 - DOMAIN MODE RELIABILITY - THE NAME RESOLVES ON OTHER DEVICES + DEFAULT advprint.local + THE QR/CAPTION MATCH (2026-11-30)

The owner ordered: "printer.local's DNS address could not be found.
Diagnosing the problem. DNS_PROBE_POSSIBLE
http://printer.local:9235/send?token=... only access same pc not
access from other pc. phone etc but http://192.168.0.121:9235 work
but not http://printer.local:9235 any access domain not work for same
network. QR code show different on qrcode and bottom text both is
different. domain name default be advprint.local fixed".

(1) THE RESOLVER DRAIN FIX - why other devices could not resolve the
name: the mDNS responder loop ran its maintenance tick AND read at
most ONE packet per 3 s window (settimeout(2.0) + a single recvfrom).
On a real LAN that one slot was almost always consumed by the hub's
own looped-back announcements (IP_MULTICAST_LOOP is on by default) or
other devices' mDNS chatter - the actual A query for the domain
arriving from another PC/phone was dropped and nothing ever answered
it. The OS caches on the hub PC itself stayed warm from the looped
announcements, which is exactly why the name resolved on the same PC
and nowhere else. Now the tick only runs when the line is quiet (>=
2.5 s since the last tick) and the blocking recv answers EVERY packet
the moment it arrives - a burst of queries (Windows fires 2-3, phones
retry) is all answered.

(2) RFC 6762 ANSWER POLISH: a question with the QU bit (top QCLASS
bit) gets a UNICAST reply straight to the asker even when it listens
on 5353; legacy clients (source port != 5353) keep the unicast reply
WITH the echoed question; multicast replies now carry NO echoed
questions (QDCOUNT 0); the socket joins the multicast group on EVERY
non-loopback IPv4 interface (the kernel used to pick only the
default-route NIC), pins IP_MULTICAST_IF to the LAN IP with TTL 255;
a DHCP IP change reopens the socket so membership + the outbound
interface follow the NEW IP, then a goodbye + the startup burst
(2 announces ~1 s apart, RFC 6762 8.3) republish every record.

(3) THE DEFAULT DOMAIN IS advprint.local: the config default changed
and a one-time .domain-migrated-3524 migration upgrades a stored
printer.local on the first 3.5.24 boot (a deliberately set custom
name - including "" = off - is never touched). The LAN tab, the
add-printer card chips and the /ipp/print landing page all say
advprint.local; the claim probe + passive watch still keep ONE unique
name per network (advprint.local taken -> advprint-2.local ...).

(4) THE QR/CAPTION MATCH: the big line under the QR in the modal is
EXACTLY the link the QR encodes (the http:// page any phone camera
opens); the ipp:// add-printer URL and the domain form sit in their
own labelled rows with a clearly labelled Copy add-printer URL
button.

(5) READABLE BLOCKED-MDNS DIAGNOSIS: /health carries hub_mdns_fw (the
'AdvPrint Pro mDNS' UDP 5353 firewall-rule state on Windows) and the
LAN Domain card says when Windows Firewall blocks mDNS (ip:port still
works); the card note carries the AP-isolation hint; a stale conflict
message can never stick any more.

CARRIED UNCHANGED: the 3.5.23 DOMAIN MODE (custom unique domain,
claim probe, passive watch), the ONE-UI console fixes, FAST PRINT,
the IPP job status fix and every older story.

## v3.5.23 - DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX (2026-11-30)

The owner ordered: "thanks 3.5.22 is now base extra ipp feature
privious working + add extra domain:port printer.local:port same time
ip:port so that when ip of center pc change it also work domain be
customabae some network one unique domain must otherwise it conflect,
so custom domain also support, so any time new ip same network can
acceess and print 192.168.x.x now ip:port and domain:port both working
for hub so tools be pore profetional, doc ipp:// but in doc it show
httpp:// that not work ipp, now ip and domain both mode same time
workable. update 3.5.23"

### Added (DOMAIN MODE)

- **The hub answers on `domain:port` AND `ip:port` at the same
  time.** One extra A record (+ AAAA) rides the existing mDNS
  responder: `printer.local:9235` (default) resolves on every phone,
  PC and TV that speaks mDNS, the console and the `ipp://` printer
  URL both work by NAME, and when the center PC's DHCP IP changes the
  responder re-announces the name with the new IP automatically -
  ip:port keeps working the whole time.
- **The custom unique domain.** `config.json "hub_domain"` (LAN tab >
  Domain address card > type + Save) accepts any unique DNS name;
  POST /config validates it before it reaches config.json; `""` turns
  the extra name off. `.local` names resolve everywhere without a DNS
  server.
- **One unique domain per network - or the hub renames itself.**
  Before claiming a new name the hub PROBES the LAN; a taken name
  auto-switches to `printer-2.local` / `-3` / ... (never re-claimed)
  with a readable log; a passive watch also catches a second AdvPrint
  hub announcing the same live name. /health + the console LAN card
  show ON AIR / CONFLICT / OFF with the reason.

### Fixed (the ipp:// doc bug)

- **Every paste-a-printer-URL surface now teaches the `ipp://`
  scheme** the OS add-printer boxes actually accept: the guide's
  Windows-paste tip, Windows 11 step 6, Windows 10 step 5 + both
  example boxes, the /ipp/print landing page ("paste THIS one"),
  the ONE UI add-printer card (the Windows row + a labelled
  browser-test http chip), the built-in quick-start fallback and the
  legacy dashboard.

### Kept (everything from v3.5.22)

- THE ONE-UI CONSOLE FIXES in full (the instant History filter, the
  poll mirrors, the under-title subtitle, Docs in every tab, the
  never-stale quick-start) and every older carried feature (FAST
  PRINT, the IPP job status fix, the version-free guide, HIDE
  PRINTERS, the clean 3.5.13 base).

## v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB (2026-11-29)

The owner ordered: "fix Hub offline - retrying every 3 s ... when
history filter any status then All status select it not show any more
without reload fullpage i think filter has problem/bug. ... most
importernt linkup docs ouwn section in all tab right div button of doc
modal and modal bellow full guidepage. quick start guide modal alter
some time it show old guide it also fixed needed. now 3.5.21 as base
then update 3.5.22 give."

### Fixed (the ONE UI, all 17 tabs)

- **The Job History filter answers INSTANTLY.** The status select,
  the search box and the load-limit select re-render the table the
  moment they change (`bindHistoryFilters`) - even while the hub is
  offline. "Any status -> All statuses" brings the rows back with no
  waiting and no full page reload.
- **One flaky answer can no longer darken the whole console.** The
  poll's secondary endpoints (`/stats` `/queue` `/printers` `/audit`
  `/config`) soft-fail onto last-known mirrors; the renders run
  anyway. Only `/health` + `/jobs` are required, so the
  "Hub offline - retrying every 3 s ..." card shows only for a hub
  that really does not answer.
- **The subtitle sits UNDER the title.** In every tab the grey
  subtitle line renders on its OWN line below the tab title (the
  action buttons stay beside the title) - "no needed same line".
- **Docs in every tab.** All 17 tab headers carry a Docs button that
  opens the docs modal with the FULL live guide scrolled to that
  tab's own section; the modal header names the section.
- **The quick-start guide never goes stale.** `openDocs()` is
  generation-guarded (a stale fallback timer can no longer replace a
  freshly loaded guide), the iframe URL carries a cache-buster, the
  fallback waits 8 s and is clearly labelled as the built-in quick
  start when it does show.

### Kept (everything from v3.5.21)

- FAST PRINT end to end: the warn-and-go status map, the hold grace
  (`hold_grace_seconds` default 45), the never-blocking cached reads
  + fresh re-check, the 10 s retry backoff with the one-time
  migration, the 8 s hold-release pass - and every older carried
  feature (the IPP job status fix, the version-free guide with its
  per-section addresses, the no-blink hidden card, the compact
  locked preview, HIDE PRINTERS).

## v3.5.21 - FAST PRINT - SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT (2026-11-28)

The owner ordered: "Printing Time Faster needed when from other phpne
pc ipp it take many time more then 1mim some time 5min but needed
instant faster this process some timereceipt two pc in one itserve
needed faster but this process very bad . how profetionaly it faster
printing hub update 3.5.21 fastest improvement profetionaly and
standard processing better improvment this speed.thanks".

### Fixed (where the minutes actually went)

- **The status map no longer turns warnings into blockers.** Windows'
  DetectedErrorState 3 (Low Paper) and 5 (Low Toner) are level
  warnings - the device keeps printing normally - but the old map
  reported them as paper-out / error, so with Printer status hold on
  every LAN / phone job sat HELD for minutes. They are READY now;
  the real blockers (Out of Paper, No Toner, Door Open, Jammed,
  Offline, Service Requested, WorkOffline) stay blocking.
- **The hold grace - a held job can no longer wait forever.** A
  local (spooler-backed) job that has waited `hold_grace_seconds`
  (new setting, default 45) prints ANYWAY: the OS spooler buffers
  the page and delivers it the moment the device answers, exactly
  like a real print server. `hold_grace_seconds: 0` restores the
  old strict wait; direct IP destinations always keep waiting (no
  spooler buffer there).
- **The print path never stops to measure printer status.** The
  worker's hold check reads the never-blocking cached map
  (`printer_ready_fast`) and re-checks ONCE with a fresh scan
  before an actual hold - a stale "offline" from up to 20 s ago no
  longer holds a printer that is answering right now, and a slow
  WMI/PowerShell no longer sits between the job and the backend.
- **Faster automatic retries.** `retry_base_seconds` default
  30 -> 10 (10 s / 20 s / 40 s). Existing configs upgrade once on
  the first 3.5.21 boot (marker-gated; a hand-set value is never
  touched).
- **Faster hold release.** The release pass runs every 8 s (was
  15 s) on the cached map and applies the same hold grace.

### Kept (everything from v3.5.20)

- The IPP job status fix (job-printer-uri + time-at-* stamps in
  printer-up-time units, the completed state map, real-state submit
  responses), the modern version-free guide /docs, the install
  finish page 1-Run 2-Open-the-guide, the no-blink Hidden-printers
  card, the compact locked ?view=1 preview and the 3.5.17 HIDE
  PRINTERS engine + never-loaded-again guarantees - all untouched.

## v3.5.20 - THE IPP JOB STATUS FIX - THE SENDER DEVICE SEES THE PRINT FINISH (2026-11-28)

The owner ordered: "When print through ipp complete print by hub but
sender device it not show complete status it has simple bug for all
Share Printing ipp related update 3.5.20 on base 3.5.19".

### Fixed

- **The sender device now SEES a shared IPP print finish.** The hub
  printed every LAN job correctly, but the device that submitted it
  (Windows MS IPP Class Driver, Android Default Print Service, iOS
  PrintKit, macOS CUPS) never flipped its queue entry to completed:
  (1) every job group was missing **job-printer-uri** (REQUIRED by
  RFC 8011 4.3.2) - the strict sender stacks correlate the polled
  job by printer uri, so the status update was rejected and the
  sender stayed on "pending/sent" forever; (2) the job groups never
  carried **time-at-completed** (and open sessions even reported
  time-at-creation in raw epoch seconds instead of the RFC
  printer-up-time units) - a finished job could not be finalised;
  (3) the db state map left **forwarded** jobs pending forever and
  reported held jobs with no reason.
- **The submit responses report the REAL state**: Print-Job /
  Print-URI / Send-Document read the fresh db row back and answer
  with the job's actual job-state + time-at-creation (a queue-mode
  job says pending, an instant print may already say
  printing/completed) instead of the hardcoded pending the old code
  always answered. The Get-Job-Attributes polling loop - what
  Windows / macOS / Android / iOS run after submitting to a shared
  queue - now answers the FULL job description, so the sender's
  queue entry clears as COMPLETED the moment the hub has printed.

### Kept (everything from v3.5.19)

- The modern version-free guide /docs, the install finish page
  1-Run 2-Open-the-guide, the per-section guide addresses, the
  no-blink Hidden-printers card, the compact locked ?view=1 preview
  and the 3.5.17 HIDE PRINTERS engine + never-loaded-again
  guarantees - all untouched.

## v3.5.19 - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE (2026-11-28)

The owner ordered: the guide should use the modern design ("ui doc
like this modarn design ... or more beter"), be a FRESH document with
no version info ("no version related info needed fresh document
(Hide - v3.5.17: no need like this) more profetional"), the
install-complete flow must be "1.run 2.open doc goes
http://127.0.0.1:9235/docs", and "update 3.5.18 to 3.5.19".

### Changed

- **The in-app guide /docs is a fresh, version-free, modern
  document.** The owner's modern design is now the real guide:
  gradient hero with the product illustration, glass top bar
  (breadcrumb + print + light/dark), start-here cards, the
  About-this-guide panel, the collapsible share-one-section address
  grid, window-framed screenshots, per-section copy-address chips,
  the right-hand section rail and the prev/next pager. EVERY trace of
  version history is gone from the document: no "Version 3.5.x" badge
  or title, no "rebuilt with every release" talk, no "Hide -
  v3.5.17" annotations, no "(v3.5.18)" parentheticals, and the
  "11. Release notes" section is removed completely (TOC card,
  section body, DOCS_SLUGS entry, sidebar icon-map entry) -
  /docs/release-notes now answers the friendly no-such-section page.
  10 sections, 18 real screenshots, a worked EXAMPLE box on every
  section, its own /docs/&lt;slug&gt; address.
- **The console matches the fresh guide**: the About panel lost the
  stale "Release notes" button (Docs stays) and the offline
  quick-start fallback lost its version-notes section.

### Added

- **The install-complete flow is 1-Run 2-Open-the-guide.** The setup
  finish page now carries BOTH steps as checkboxes (both ticked by
  default): "1. Run AdvPrint Pro (start the print hub)" launches the
  hub; "2. Open the full guide - http://127.0.0.1:9235/docs" gives
  the hub 3 seconds to bind the port and opens the guide the hub
  itself serves (the SAME page Console > Docs shows). Still no extra
  installed old-file link; silent /S installs keep starting the hub
  only. The guide's Quick start step 1 documents the same flow.

### Kept (everything from v3.5.18)

- The no-blink Hidden-printers card, the compact locked ?view=1
  preview, the per-section guide addresses (/docs/&lt;slug&gt; +
  /content/&lt;slug&gt;) and the 3.5.17 HIDE PRINTERS engine +
  never-loaded-again guarantees - all untouched.

## v3.5.18 - NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE REBUILT INSIDE THE PRODUCT (2026-11-28)

### Follow-up (same release): guide addresses + the connect walkthrough

- Every guide section has its own address: /docs/<slug> and the
  /content/<slug> alias open the guide scrolled to that section; copy
  chips on every heading; the TOC is a grid of address cards; mistyped
  slugs get a friendly address list.
- The LAN Sharing / IPP part is now a click-by-click CONNECT course for
  non-technical users: Windows 11, Windows 10, macOS, Ubuntu/Linux,
  Android, iPhone - illustrated dialogs, real hub screenshots showing
  where the printer URL lives, a worked example on every section.

The owner ordered: the grey Hidden-printers card "blink every time,
it bad no need this"; the locked History preview should "reduce it
direct info show on title ... so reduce area"; the old
docs/AdvPrint-Pro-Full-Guide.html "very old - update every time
when update", "no need extra link this when install, it open doc
inside http://127.0.0.1:9235/".

### Fixed

- **The Hidden-printers card no longer blinks.** It renders
  CHANGE-ONLY: the computed rows are diffed against the last
  render and the DOM write is SKIPPED when nothing changed - the
  poll loop used to rebuild the same rows every cycle and replay
  the slide-in animation on EVERY poll. A real hide / unhide still
  animates exactly once.
- **The locked History preview shrinks to one bar.** The job
  details moved into the `<title>` (Job #ID - short title
  (printer, status)) and ONE muted line inside the lock bar - long
  titles are ellipsized with the full title in the tooltip, the
  old second meta strip is gone, the PDF gets the whole page. The
  v3.5.13 lock itself is untouched.

### Added

- **The full guide rebuilt INSIDE the product.** `/docs` is a
  brand-new A-to-Z guide for non-technical users: what the product
  is, quick start, EVERY console tab explained with a real
  screenshot and every setting in plain words, Hide Printers,
  printing from other PCs and phones, the Developer API (9a-9e),
  troubleshooting, files & privacy, release notes. It is served by
  YOUR hub at `http://127.0.0.1:9235/docs?token=...` and rebuilt
  with every release - it can never go stale again.
- The console **Docs menu / modal** shows this live page (iframe,
  deep links intact, offline quick-start fallback) instead of a
  second aging copy; `docs/AdvPrint-Pro-Full-Guide.html` is
  regenerated from the same content.
- **No extra old-guide link at install**: the installer
  finish-page "Open the full setup guide" checkbox and the
  "Setup guide (A to Z)" Start-menu shortcut are removed - the
  guide opens inside the console.

### Kept (everything from v3.5.17)

- The full HIDE PRINTERS engine + the follow-up "HIDDEN PRINTERS
  ARE NEVER LOADED AGAIN" - hidden printers stay gone from every
  picker, not shared, printable by exact name, and are never
  loaded/probed/refreshed again until a manual Unhide.

## v3.5.17 - HIDE PRINTERS - THE PRINTER-SECTION DISABLE OPTION (2026-11-27)

The owner ordered: "update 3.5.16 to 3.5.17 continue update base
on 3.5.16 printer section disable option AdvPrint Pro - HIDE
PRINTERS" (confirmed choices: lists only - card + hidden row -
one-click preset - full release).

### Added

- **Hide button on every printer card** (Console > Printers): a
  hidden printer slides into the new grey **"Hidden printers"**
  card with an Unhide button per row, plus the one-click
  **"Hide common virtuals (PDF / XPS / OneNote / Fax)"** preset
  button.
- **Hidden printers leave GET /printers** - the ONE endpoint that
  feeds the console destination picker, the extension popup and
  the child-PC picker, so the noise disappears everywhere at
  once. The Printers tab asks the same endpoint with `?all=1`
  (items carry `hidden`, plus `hidden_printers` + `hidden_max`).
- **No longer shared**: a hidden printer gets no per-printer IPP
  queue URL, no mDNS/Bonjour announcement, and its queue name
  stops resolving (landing page, IPP print path, 631 mirror).
- **CLI**: `python advprint.py printer-hide NAME` /
  `printer-show NAME`; `printers` marks hidden ones with
  `[hidden]`.

### Fixed (the owner's follow-up - same 3.5.17 build)

- **Hidden printers are never loaded again**: "no need try every
  time load call and load - no need load once hide it, manually
  unhide/enabled". The status scan drops every hidden name (result
  AND standing cache), so nothing in the hub ever sees, tracks or
  probes a hidden printer's state; hide/show/preset flush the
  cached status map the moment they run (no rescan, zero load).
- GET /printers?all=1 answers hidden rows STATICALLY: status is the
  literal `hidden`, no `ipp_queue`, no `ipp_path` - the grey card is
  NAME-only and the console loads it once per visit, never per poll.
- A job naming a hidden printer still prints by exact name (unknown
  printers never block), and the v2.6.8 name self-heal never
  "corrects" a hidden name. The manual Unhide is the only thing
  that loads a printer again.

### Kept (the owner's "lists only" choice)

- A rule, an API job, a reprint or a peer forward naming a
  hidden printer **still prints** - nothing breaks. The peer
  probe now asks `?all=1`, so forwarding to a printer the PEER
  hides still works and old-version peers fall back gracefully.

### Management

- Stored in config.json as `printers_hidden` (order-preserving,
  deduped, **capped at 64** - the 65th hide is refused with a
  readable message). Every change is audited:
  `printers.hidden` / `printers.hide_preset` / `printers.shown`.

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), deb control, hub VERSION + VERSION_NAME, console stat
card + BOOT fallbacks x3 (both twins + embedded), CHANGELOG /
README / START-HERE sections, docs/API.md note, build-all.py
header step 14, MANIFEST-3.5.17.txt - all carry 3.5.17.

## v3.5.16 - FRESH 3.5.13 BASE - IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR (2026-11-22)

The owner rolled back to the 3.5.13 working version and reported:
"3.5.13 is back need your later all version has problem it ipv4 and
dns set blank when pc start every time go to blank ipv4 and dns for
this resion no internet connect every time goes to reset this then
work so later 3.5.13 feturee remove and freash 3.5.13 to 3.5.16".

### Removed (the owner's decision - ALL post-3.5.13 IP features)

- The LAN tab "Share IP lock" card and every config key it added
  (share_ip_lock, share_last_ip, share_ip_history) - v3.5.14.
- POST /share/ip/retry and the /health share_ip object -
  v3.5.14/v3.5.15.
- The advertise-by-NAME switch share_use_mdns + the urls_name row -
  v3.5.15.
- The extension LAN-PC auto-heal ladder (hubUrlLanAlts + lanHeal) -
  v3.5.15; the extension is the clean 3.5.13 one again.
- Every static-IP how-to text from the console - that guidance could
  end with the adapter left on "Use the following IP address" with
  blank IP + blank DNS (exactly the owner's screenshot), which kills
  the internet at every boot until the adapter is reset by hand.

### Added

- **FIX-MY-NETWORK-DHCP.bat** (install/ folder, USER-INITIATED ONLY -
  never automatic, never called by the hub, the extension or the
  installer): one double-click (Administrator) resets EVERY network
  adapter to "Obtain an IP address automatically" + "Obtain DNS
  server address automatically" - the same manual reset the owner
  had to repeat, now one click. Safe to run any time; it changes
  nothing else.
- docs/RELEASE-NOTES-v3.5.16.md carries the manual Control Panel
  repair steps (Control Panel > Network and Internet > Network
  Connections > Wi-Fi > Properties > Internet Protocol Version 4 >
  Obtain an IP address automatically + Obtain DNS server address
  automatically > OK) for PCs where the double-click is not wanted.

### Fixed

- The root cause of the owner's "no internet after PC start": the
  blank IPv4/DNS state can no longer be reached through AdvPrint -
  the console carries no static-IP guidance any more, and this
  release is built from the CLEAN 3.5.13 source (verified: the only
  netsh calls in the whole product are the advfirewall
  inbound-allow rules; the hub binds to EVERY address the network
  currently offers and follows DHCP changes by itself - the v3.3.0
  per-interface listeners).

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), deb control, hub VERSION + VERSION_NAME, console stat
card + BOOT fallbacks x3 (both twins + embedded), CHANGELOG /
README / START-HERE sections, docs/API.md note, build-all.py
header note, MANIFEST-3.5.16.txt - all carry 3.5.16.

## v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH (2026-11-22)

The two v3.5.13 changes the owner asked for ("Fix History view button
to view this history it print auto it need lock - this history
already has option reprint" / "history refresh button also add"):

### Added

- **HISTORY VIEW LOCK**: `GET /jobs/<id>/file?view=1` (the History tab
  "View" button) no longer serves the raw PDF inline. It now serves a
  locked HTML viewer page that embeds the stored PDF and can never
  print by itself: `window.print()` is overridden, Ctrl+P / Cmd+P is
  intercepted, `beforeprint` is flagged, and every print attempt
  answers with the readable message "view is locked - this preview
  never prints. Use the Reprint button in the History tab". The page
  is `text/html`, so the browser never hands the file to an external
  PDF viewer - the reported failure mode (a PDF's embedded OpenAction
  print command firing the moment the file opens) is structurally
  gone. The banner shows job #, title, printer, status and time.
  Reprint (in the History tab since v2.7.0) stays the one deliberate
  way to print again.
- **`?raw=1`**: serves the original PDF inline WITHOUT the lock - the
  locked viewer's `<embed>` uses it, and a user who deliberately
  wants the classic browser PDF view can call it. The default
  (no parameter) response stays an attachment download.
- **HISTORY REFRESH BUTTON**: the History tab gains a Refresh button
  next to "Clear dates" - one click re-fetches the list now instead
  of waiting for the 3 s poll; with a From/To date filter active it
  re-runs the server-side date query.

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), hub VERSION + VERSION_NAME ("v3.5.13 (HISTORY VIEW LOCK +
HISTORY REFRESH ...)"), console boot fallbacks x3 + hub stat card,
CHANGELOG/README/START-HERE sections, docs/API.md - all carry 3.5.13.

## v3.5.12 - SILENT-PRINT RATE LIMIT CONTROL + AUTO-UPDATE BY DEFAULT (2026-11-22)

The two v3.5.12 features the owner asked for ("ui also controlled ...
otherwise how controlled" / "extension update auto check ... by own ...
otherwise normal user cant easly update"):

### Added

- **hookPrintAllow(tabId) is now OWNER-CONTROLLED** (extends the v3.5.11
  audit S7 fix): the per-tab rate limit for PAGE-triggered silent
  printing (default unchanged: max 3 jobs / 10 s per tab) is two REAL
  settings - `hookPrintRateMax` + `hookPrintWindowSec` - with two number
  fields in Console > Power Switches ("Page-triggered silent print rate
  limit"). They ride the ext_prefs mirror like every other power key,
  so every paired browser adopts them within seconds. `EXT_PREF_KEYS`
  and `managed.json` know the new keys (enterprise pinning possible).
- **READABLE "rate limited" ERROR**: a page that hits the limit now
  gets `rate limited - max 3 page-triggered print jobs per 10 s on this
  tab; wait a few seconds or raise the limit in the Console (Power
  Switches > Page-triggered silent print rate limit)` instead of the
  old short refusal - the operator SEES why nothing printed. Prints the
  USER starts (popup, console, selection, screenshot, right-click)
  never ride this path.
- **AUTOMATIC EXTENSION UPDATES, ON BY DEFAULT**: manifest.json carries
  `update_url: http://127.0.0.1:9235/extension/updates.xml` (the hub
  has served gupdate 2.0 XML + the signed CRX since v3.0.7), so every
  CRX-installed Chrome/Edge/Brave checks for a newer extension BY
  ITSELF and installs it. Plus a 6-hourly in-extension update check
  (chrome.alarms `advprintUpdateCheck` + on startup + on install,
  `autoUpdate: true` default) that raises a notification with a
  click-to-update shortcut when the hub serves a higher version - and
  the new "Automatic extension updates" switch in Console > Power
  Switches (index 6, ext_prefs mirror) controls the check from the ONE
  UI. A normal user no longer needs chrome://extensions to get updates.

### Version data

- Full bump 3.5.11 -> 3.5.12 across VERSION.txt, extension/manifest.json
  (+ update_url), popup.html, api.js, i18n.js, options.html, setup.nsi,
  deb control, hub VERSION/VERSION_NAME and the console boot fallbacks.

## v3.5.11 - SECURITY HARDENING (the v3.5.10 source audit fixes) (2026-11-21)

The external audit of the v3.5.10 tree (static review + pytest run)
found S1-S8 security issues and B1-B3 quality issues. This release
applies every fix that cannot break an existing client or workflow:
S2, S4 (code part + unit hardening), S5 (header part), S6, S7, S8,
B1 and the esc2() dead-code cleanup. S1 (signing key rotation), S3
(page_url server-side fetch), the full B2 test overhaul and the B3
repo de-duplication are documented but intentionally deferred - they
change extension IDs, rendering behaviour or repo history and need
an explicit owner decision (steps in docs/RELEASE-NOTES-v3.5.11.md).

### Fixed / Added

- S2 CHUNKED BODIES: `read_raw_body()` now validates the chunk-size
  header with `re.fullmatch(rb"[0-9a-fA-F]{1,8}", tok)` - the old
  `int(b"-5", 16)` accepted a NEGATIVE size that lowered the running
  total and made `rfile.read(-5)` read until EOF (MAX_BODY bypass).
  `_preauth_gate()` additionally treats `Transfer-Encoding: chunked`
  as a LARGE body, so an unauthenticated chunked request is refused
  (401, body not read) before any byte is swallowed. Native IPP
  routes keep their pre-gate exemption.
- B1 auto_queued BOOLEAN: `/print` wrapped the expression in
  `bool(...)`; a held job answers `"auto_queued": true` plus a new
  `held_reason` response field with the old text. The audit's failing
  test (test_v23_instant_auto_queue) passes again.
- S4 FILE PERMISSIONS: `write_config_file()` writes config.json (it
  holds the token) 0600 via os.open + fdopen + fsync + os.replace and
  chmods pre-existing configs tight; `ensure_dirs()` creates/tightens
  the data folder 0700. installer/deb/data/advprint.service gains
  NoNewPrivileges=yes + PrivateTmp=yes (safe for the postinst's
  `systemctl --user` flow; no ProtectHome on purpose - the data folder
  lives in the user's home).
- S5 REFERRER-POLICY: every response now sends
  `Referrer-Policy: no-referrer` (added to CORS_HEADERS, so JSON,
  HTML, PDF and inline error pages all carry it). token_header_only
  default intentionally unchanged (would break existing QR /send
  links + LAN API clients; new installs are already strict).
- S6 RAW SPOOL FILES: `print_raw()` (CUPS path) now spools through
  `tempfile.mkstemp(prefix="advprint-raw-", suffix=".prn")` instead of
  the predictable `advprint-raw-<pid>.prn` shared by every raw job in
  the process (concurrent-job race + shared-/tmp symlink pre-create);
  the fd and the file are closed/unlinked in `finally`.
- S7 PAGE PRINT GESTURE + RATE LIMIT: extension/content/hook.js only
  forwards window.print() when `navigator.userActivation.isActive`
  (no gesture -> native print dialog fallback; Ctrl+P unaffected);
  extension/background.js adds `hookPrintAllow()` - max 3
  page-triggered silent jobs per tab per 10 s, further ones refused
  with a readable error. Popup/console/selection/screenshot prints
  are user-started and never rate-limited.
- S8 SQL IDENTIFIERS: `JOB_UPDATE_COLUMNS` frozenset + validation in
  `db_update()` (raises ValueError listing the rejected keys); values
  were already parameterised - this removes the identifier foot-gun.
- B3 (partial): the no-op `esc2(s){ return s; }` placeholder is
  removed from console.html (and the embedded CONSOLE_HTML);
  `.gitignore` now covers `*.pem` and `extension-signing/` (the key
  stops being committed going forward; the local file stays - the
  build requires it).
- Tests: tests/test_v3510.py reads the version from VERSION.txt
  instead of pinning "3.5.10" (the audit's B2 recommendation, applied
  to the newest release test so it survives future bumps); new
  tests/test_v3511.py locks every fix above (chunk grammar + pre-auth
  chunked gate, bool auto_queued live-hub test, db_update allow-list,
  0600 config perms, mkstemp spool name, Referrer-Policy header,
  userActivation + rate limit markers, twin byte-identity).

### Version bump

  3.5.10 -> 3.5.11 across VERSION.txt, extension/manifest.json,
  advprint.py VERSION/VERSION_NAME (+ hub console fallbacks + stat
  card), installer/setup.nsi (OutFile / VIProductVersion / FileVersion
  / ProductVersion / DisplayVersion / silent-install docs), deb
  control, README / CHANGELOG / START-HERE / docs/BUILD-WINDOWS.md,
  MANIFEST-3.5.11.txt.

## v3.5.10 - ONE POWER SWITCH (popup + console + options = the same switch) (2026-11-21)

The owner reported: the popup power switch turned itself back ON some
time after being switched OFF, the popup switch and the console switch
did not perform the same operation, and the Queue on/off switch had no
visible effect in the UI.

### Fixed / Changed

- ROOT CAUSE (auto-ON): the popup wrote `enabled`/`queueMode` only into
  `chrome.storage.local`, while `adoptHubExtPrefs()` copied the hub's
  STALE `ext_prefs` back over those keys on the 5-minute rules sync
  alarm - the hub never learned about popup changes, so the stale
  console value silently reverted the popup flip (the console switch
  kept working because it writes the hub directly).
- PUSH (local -> hub): every local change of a power key (popup,
  Options, any content script) now triggers `scheduleExtPrefsPush()`
  (800 ms debounce) and `pushExtPrefsToHub()` POSTs a FULL `ext_prefs`
  object to `/config`, merged with the hub's current copy so
  `print_defaults` survives the whole-dict replace.
- NO-AUTO-REVERT GUARD: `adoptHubExtPrefs()` returns early while
  `_extPrefPushPending` is set - a pending local change can never be
  clobbered by the stale hub copy. Last writer wins; the push retries
  every minute (and on popup open / startup) until it lands.
- FAST SYNC: new `EXT_PREF_SYNC_ALARM` (`advprintExtPrefSync`, period
  1 minute) runs `extPrefSyncTick()` (push-when-pending, else adopt);
  the `getCfg` message handler fires a sync tick on every popup open;
  `chrome.runtime.onStartup` creates the alarm too.
- POPUP LIVE MIRROR: the popup listens to `chrome.storage.onChanged`
  for `enabled`/`queueMode` and re-renders its switches live, so a
  console flip shows up in an open popup within a second.
- LIVE QUEUE CARD: the Queue tab status card (`#qmodeHead`) was static
  demo HTML (`Queue mode ON` + `hub #2047 in progress` hardcoded) - the
  Queue-mode switch had no visible effect anywhere. `renderQueueMode()`
  now renders the real `ext_prefs.queueMode` + the real hub pause state
  + the real printing count on every poll (RUNNING/PAUSED chip, ON/OFF
  text).
- HONEST TEXT: console notes + toasts now say the popup/console/
  Options switches are THE SAME switch and sync within seconds (the
  old "within 5 min" wording is gone).
- Console re-embedded into both hub twins (byte-identical); version
  3.5.9 -> 3.5.10 across manifest, popup, i18n, api.js, options,
  setup.nsi, DEB control, VERSION.txt, START-HERE, README, docs.
- Locked by `tests/test_v3510.py` (version coherence + twins
  byte-identical + embed fresh, exact source pins for the sync engine,
  the no-auto-revert guard, the 1-minute alarm, the popup mirror, the
  live queue card, carried guarantees) and `scripts/smoke_v3510.py`
  (real-hub Playwright probe: console flip -> hub state -> live card).

## v3.5.9 - UNBREAKABLE DEB BUILD (scanner-proof staging) (2026-11-18)

The owner reported: the first v3.5.8 build died in the DEB stage with
`FileNotFoundError` on
`dist\deb-build\advprint-pro_3.5.8\opt\advprint\hub\console.html`,
and only the second run succeeded.

### Fixed / Changed

- ROOT CAUSE: the pure-Python DEB packer walks the staged tree
  (`os.walk`) and then opens each file; the Windows on-access scanner
  (Defender real-time protection) hid the freshly copied
  `console.html` for a moment **between the walk and the open()** -
  the same failure class as the v3.5.5 makensis "no files found"
  case. Nothing was really missing; the second run passed because the
  scanner had let go.
- VISIBILITY RETRY: every staged file is now read through
  `_read_visible()` (six attempts, 0.3 s doubling backoff) and the
  tar mtimes through `_visible_mtime()` - a momentary hide self-heals
  without a re-stage.
- LOUD WALK: `_tar_from_dir` passes an `onerror` hook to `os.walk` -
  a hidden directory now fails the build loudly instead of being
  silently skipped (a silent skip would quietly ship an INCOMPLETE
  .deb).
- STAGE VERIFICATION: the staged DEB tree is checked file-by-file
  against `deb_expected_files()` (the complete expected layout: the
  whole DEBIAN control dir, the hub payload, every hub .html, the
  CRX, the launcher scripts and the service source) BEFORE tarring.
- RE-STAGE + RETRY: the whole stage → verify → tar cycle moved into
  `build_deb_scannerproof()` - any vanish still getting through
  (including between the verify and the tar walk, now caught by
  `build_deb(expect=...)`) triggers an automatic re-stage and retry,
  up to 3 attempts, with the Defender exclusion fix printed on final
  failure.
- Version bump 3.5.8 -> 3.5.9 everywhere (hub, console, extension,
  installer, DEB, build kit docs, tests); hub twins re-synced
  byte-identical via scripts/embed_console.py.

## v3.5.8 - REAL WINDOW BUTTONS + BRAND + TAB MEMORY (2026-11-18)

The owner asked: "fake minimize maximize close correct also update
actually work able", the title replaced by "AdvPrint Pro by Bit Dream
IT - Innovative Healthcare Solutions", tab URL path support with
refresh surviving on the same tab, no uuid next to Dashboard, and
"cmd powershell hiddenly work need no flick any".

### Fixed / Changed

- REAL WINDOW BUTTONS: minimize collapses the console to its title
  bar (click again restores); maximize toggles REAL fullscreen via
  the Fullscreen API (double-click on the title bar works too; an
  edge-to-edge in-page fallback covers browsers that refuse
  fullscreen); close really calls window.close() and shows an
  honest toast when the browser blocks it. The hub keeps printing
  either way - the tray icon manages it.
- BRAND TITLE: the browser tab + console title bar now read
  "AdvPrint Pro by Bit Dream IT - Innovative Healthcare Solutions".
  The composite "Printing Hub · ALL-IN-ONE Console vX — Pro Themes"
  title, the "All-in-One Console vX · <machine-id> · THE ONE UI"
  title bar and the "ALL-IN-ONE" address-bar text are gone. The
  version stays visible in the status bar pane and the Hub tab stat
  card.
- TAB MEMORY + URL PATH: showTab() validates the tab, writes
  ?path=<tab> into the URL via history.replaceState (the token
  query is preserved) and stores the last tab in localStorage; on
  boot ?path wins, else the saved tab, else the Dashboard. Refresh
  after clicking History stays on History.
- NO UUID ON THE DASHBOARD: the machine-id text next to "Dashboard"
  (and in the old title bar) is gone; the subtitle is "live · every
  feature in ONE window".
- SILENT EXECUTION CARRIED: every helper the hub launches on Windows
  keeps creationflags=CREATE_NO_WINDOW (v3.5.7), still enforced by
  the AST build-gate sweep in tests/test_v357.py.
- Version bump 3.5.7 -> 3.5.8 everywhere (hub, console, extension,
  installer, DEB, build kit docs, tests); hub twins re-synced
  byte-identical via scripts/embed_console.py.

## v3.5.7 - SILENT WINDOWS (no CMD window flashes) (2026-11-18)

The owner reported: "when windows run first multiple time cmd run ...
if it by advprint please run this silently not show on screen" - on
Windows the hub runs windowless (pythonw / AdvPrintPro.exe), but a few
helper launches inside the hub still popped their own console window.

### Fixed

- reg.exe policy calls (query / add / delete) now launch with
  CREATE_NO_WINDOW - the console's policy status poll alone used to
  flash up to 10 CMD windows per poll (5 browsers x 2 hives) and the
  policy install button up to 15 more; all invisible now.
- The elevated service helper (service-install / service-remove) hides
  its PowerShell parent window; the UAC prompt itself still appears
  (elevation must be approved by a human) but nothing else does.
- The CUPS `lp` fallback print path launches hidden too (defensive -
  only reachable when SumatraPDF is absent).
- NEW BUILD GATE: tests/test_v357.py sweeps the whole hub + tool
  source and hard-fails if ANY subprocess call whose command is a
  known console binary (reg, powershell, schtasks, netsh, sc,
  taskkill, tasklist) is missing `creationflags=HIDE` - the flashes
  can never come back. HIDE is 0 on macOS/Linux, so POSIX behaviour
  is byte-for-byte unchanged.
- Version bump 3.5.6 -> 3.5.7 everywhere (hub, THE ONE UI console,
  extension, installer, DEB, build kit docs, tests); hub twins
  re-synced byte-identical (1,150,729 bytes each).

## v3.5.6 - LAN ADMIN CONSOLE + IPP:// PRINTER URLS (2026-11-18)

The owner asked: "any ip allow to access admin console ui if permission
like loopback 127.0.0.1 and self ip auto add extra ips also access
admin controlled from different ip same network. so control more easy"
- and separately flagged that the add-printer URL the hub displays said
`http://` where Android's manual-add screen needs `ipp://` (an http://
URL keeps Android's Save button disabled).

### THE ONE UI is now reachable from the network (two INDEPENDENT controls)

- `allowed_ips` (LAYER 1, unchanged v3.2.3 semantics) - who may reach
  the hub at all: printing, send portal, IPP, API. Empty/`*` = whole
  LAN. Untouched by this release.
- `ui_admin_mode` (LAYER 2, NEW config key, factory default `"lan"`)
  - who may open the console UI + every settings endpoint:
  `"self"` = the hub PC only (the exact v3.2.6 lock), `"lan"` = every
  device on the hub PC's own SUBNET too (IPv4 same /24, IPv6 same
  /64), `"any"` = every address LAYER 1 already lets in.
- `admin_ips` (LAYER 2, NEW config key, default `[]`) - extra console
  admins from ANY network (exact / CIDR / wildcard), honoured in
  every mode: the office PC at 192.168.1.2 while the hub sits on
  10.x, a phone on mobile data, a VPN peer.
- Loopback + the hub PC's own IPs ALWAYS pass every layer (the owner
  can never lock themselves out; self IPs are auto-added, never
  listed). An EMPTY admin_ips list means NOBODY extra - unlike
  allowed_ips, where empty means all - the two lists never share
  logic (ip_allowed_by_list maps [] -> ["*"], so admin_ips uses the
  dedicated admin_ips_hit()/ui_admin_allows() helpers).
- Every remote console session is audited (`ui.remote_admin`, IP +
  how it got in, throttled 1 per 10 s per IP like the ACL gate).
- The v3.2.6 branded 403 page became the "console is gated" page: it
  explains the three modes and the one-click fix in THE ONE UI > LAN
  Sharing > Console admin access, and keeps the print instructions.
- THE ONE UI LAN tab gained the "Console admin access" card: three
  mode chips, the admin IP editor (add/remove chips), the hub's own
  subnet chips and copyable console URLs for the other devices. The
  security note + the built-in docs modal describe the new model.
- `/health` now carries `ui_admin_mode`, `admin_ips`,
  `ui_admin_subnets` and `ui_admin_urls`; `/config` GET/POST round
  -trips both new keys (POST validates the mode, cleans the list,
  caps it at 32 entries).

### Printer URLs display ipp:// (Android manual add works)

- The standard-port 631 chip, the Android row of the add-printer
  guide, the IPP landing page and the gated page now DISPLAY
  `ipp://IP:631/ipp/print` (or just the IP - Android assumes port 631
  + /ipp/print itself). The hub still SPEAKS plain HTTP/IPP on those
  ports; only the displayed scheme changed.
- Windows' add-by-URL guide keeps `http://` (Windows' IPP Device box
  wants http://) - the both-styles card stays honest.
- The QR payload for the IPP printer STAYS `http://` (phone cameras
  cannot open ipp:// links; v3.2.6 rule untouched, still test-pinned).

### Version bump + build kit carried

- Version 3.5.6 everywhere: hub VERSION/VERSION_NAME, VERSION.txt,
  console twins (title + stat card + 3 BOOT fallbacks), manifest,
  popup, i18n (EN+BN), api.js fallback, options chip, setup.nsi
  (OutFile/VIProductVersion/FileVersion/ProductVersion/DisplayVersion
  + silent + re-download), deb control, test V bumps.
- New: tests/test_v356.py (27 checks), scripts/bump_356.py,
  docs/RELEASE-NOTES-v3.5.6.md, scripts/smoke_v356.py.
- The v3.5.5 build kit is untouched: build.cmd / scripts/build-all.py
  with the tree guard, twin guard, NSIS pre-validation, abs-path
  compile pipeline, wipe() and the CRX signature gate (stable key,
  extension ID likldbkamojokkfdlcjibiljpgbbnohc unchanged).

## v3.5.5 - FULL SOURCE + WINDOWS BUILD KIT (one command builds everything on Windows) (2026-11-16)

A support build ("stage/install/hub-stop.ps1 -> no files found") showed
that an incomplete source tree failed deep inside makensis with a
confusing error, and that building the release still needed a Linux
box. v3.5.5 ships the whole build toolchain inside the tree and makes
every failure loud and early. Locked by `tests/test_v355.py`.

### 1. The Windows build kit (new, in-tree)

- `build.cmd` - one-click Windows launcher: finds Python, installs the
  single dependency (`cryptography`), runs the build, pauses for
  double-click users.
- `scripts/build-all.py` - the cross-platform canonical builder
  (Windows / Linux / macOS), mirroring `build-all.sh` artifact for
  artifact: CRX3 pack + 4-copy sync + version guard + Chrome-identical
  signature gate, extension zip, NSIS stage (hub + installers + bundled
  runtime + docs), DEB, SHA256SUMS.
- PURE-PYTHON DEB BUILDER - ar + tar.gz written by stdlib code with
  root ownership and explicit modes, so Windows needs NO WSL and NO
  dpkg-deb (validated with dpkg-deb --info on Linux).
- makensis auto-discovery: PATH, `C:\Program Files (x86)\NSIS`,
  `C:\Program Files\NSIS`, or the `~/nsis-root` prefix pattern.
- `docs/BUILD-WINDOWS.md` - the step-by-step Windows guide (install
  Python + NSIS, clone/ZIP, build, verify, install, troubleshooting).

### 2. Loud, early failure guards (the support-case fix)

- REQUIRED-TREE CHECK: every file the stage needs is verified to
  exist BEFORE anything is built - a missing `hub-stop.ps1` now fails
  in one second with the exact file name, not minutes later inside
  makensis.
- setup.nsi PRE-VALIDATION: every `File` reference in the installer
  script must resolve, and its `OutFile` version must equal
  `VERSION.txt`, or the build stops with fix-it instructions.
- TWIN-SYNC GUARD: `tool/unix/hub/{advprint.py,console.html,gui_app.py}`
  must stay byte-identical to their `tool/windows/portable/hub/` twins.
- The stage copy step no longer silently skips missing files.
- SELF-HEAL (round-2 support case): the 9 Windows install scripts
  (.bat/.vbs/.ps1) ship as base64 copies inside build-all.py; a file
  removed by antivirus quarantine (Windows Defender) is restored
  automatically - with a printed warning - and the build continues.
- MAKENSIS POST-MORTEM + RETRY: if a staged file disappears during
  the compile (on-access scanner; surfaces as 'File:
  "stage/install/hub-stop.ps1" -> no files found, line 198'), the
  build names the vanished files, prints the one-time exclusion fix
  (Add-MpPreference -ExclusionPath "<repo folder>") and retries
  makensis once with freshly staged copies.

### 3. Coherence and small fixes

- Version 3.5.5 everywhere: hub `VERSION`/`VERSION_NAME`, VERSION.txt,
  extension manifest/popup/i18n (EN+BN)/api.js fallback, console title
  + BOOT fallbacks (x3) + hub stat card, NSIS
  `VIProductVersion 3.5.5.0` + `DisplayVersion` + exe name, deb
  `control`, smoke script copy `scripts/smoke_v355.py`.
- Stale verchip fix: extension Options page version chip v3.5.1 ->
  current (the popup comeback release forgot it).
- `scripts/build-all.sh` unchanged for Linux/CI users.

## v3.5.4 - CRX SIGNATURE VERIFIED (full release; the extension package is signed and build-checked) (2026-11-15)

v3.5.3 kept the status bar always visible but shipped its .crx with a
stale signature; the same-day hot-fix repaired the file, and v3.5.4 is
the FULL release that bakes the fix into the tree, bumps every version
string and rebuilds every artifact. Locked by `tests/test_v354.py`.

### 1. The CRX is signed and verified again

- Every CRX repacked fresh from `extension/` with the SAME stable
  release key `extension-signing/advprint-printer.pem` - extension ID
  stays `likldbkamojokkfdlcjibiljpgbbnohc` (pairing, settings and the
  hub `/extension/updates.xml` auto-update chain survive).
- `tool/crx3.py verify <crx> [version]` - Chrome-identical verification
  (ID/key match, RSA-PKCS1v15-SHA256 over "CRX3 SignedData" + the exact
  archive inside, payload zip integrity, expected version). It FAILS on
  the broken v3.5.3 file and PASSES the good v3.5.2 one.
- `scripts/build-all.sh` runs the verification as a HARD GATE right
  after the sync/version guards - a stale-signed CRX can no longer
  reach a release.
- Cross-checked against Chromium's own `--pack-extension` output for
  the same key: same extension ID, signature verifies.

### 2. Version coherence 3.5.4

Hub `VERSION`/`VERSION_NAME`, `VERSION.txt`, `extension/manifest.json`
3.5.4, popup + i18n (EN/Bangla) + api.js fallback, console title +
`BOOT.version` fallbacks (x3) + hub stat card, NSIS
`VIProductVersion 3.5.4.0` + `DisplayVersion` + setup exe name, deb
`control` 3.5.4. The v3.5.3 statusbar-fix CSS stays byte-for-byte
(marked "v3.5.3 statusbar fix" in the stylesheet on purpose - it is
history, not the current version).

### 3. Rebuilt and verified artifacts

AdvPrint-Pro.crx (5 synced copies), AdvPrint-Pro-Extension-3.5.4.zip,
advprint-pro_3.5.4_all.deb (embedded CRX md5-checked),
AdvPrint-Pro-Setup-3.5.4.exe (NSIS payload CRX md5-checked),
docs/SHA256SUMS-3.5.4.txt.

## v3.5.3 - STATUS BAR ALWAYS VISIBLE (the bottom bar stays on screen) (2026-11-15)

v3.5.2 was confirmed working ("3.5.2 fine"); the user then reported the
last layout bug: the status bar - Hub Running / IP:port / Printers /
Queue / History / LAN / DropZone / Uptime / version - "is outside
bottom, not showing - update 3.5.3 to show also this". The bar rendered
BELOW the viewport bottom edge on every window size. Locked by
`tests/test_v353.py`.

### 1. Root cause - a 936px frame inside a 900px window

- The stylesheet never reset the browser's default 8px body margin and
  never set `box-sizing`, so `.desktop{height:100vh;padding:14px}`
  laid out 900px of CONTENT plus 14px padding on each side = 936px of
  real page, and the UA body margin pushed it another 8px down.
- `body{overflow:hidden}` silently clipped everything past the fold -
  and the LAST element in the window is the status bar, so the bar went
  outside the bottom exactly as reported. Measured before the fix at a
  900px-tall window: the bar occupied y=894..921, i.e. 21 of its 27
  pixels were below the fold.

### 2. The fix - surgical, three declarations

- `body{margin:0}` - kills the UA default margin (was pushing the whole
  frame 8px down).
- `.desktop{box-sizing:border-box}` - `height:100vh` is now the REAL
  total size, the 14px frame padding included.
- `.window{box-sizing:border-box}` - the 1px window border no longer
  adds 2px of phantom height.
- Result: the frame exactly fills the viewport at any window size and
  the status bar sits fully on screen. Verified with a rendered-browser
  probe at 1280x720 / 1366x768 / 1440x900 / 1600x1000 - bar bottoms
  705 / 753 / 885 / 985 px, all inside their viewports, document
  scroll height exactly equal to the viewport (no hidden overflow),
  zero JS errors.

### 3. Everything else

- Exactly the working v3.5.2 build: real success rate, save-password
  fix, date+time history, per-row View file button, server-side date
  filter, live dashboard cards, ProTheme engine (8 themes + density /
  corners / frame), rules table fit, single port for every queue.
- Version coherence bumped across hub / extension / installer:
  manifest.json 3.5.3, popup + i18n + api.js fallback, NSIS
  3.5.3.0 / DisplayVersion, deb control 3.5.3, VERSION.txt, console
  title, BOOT.version UI fallbacks.

### 4. Same-day hot-fix: "crx signature verification failed"

- Report: "crx signature verification failed - previous 3.5.2 crx work
  fine but current so fix". The v3.5.3 CRX shipped with a header whose
  RSA signature was computed over an OLDER zip state than the archive
  actually packed inside; the cmp sync guard (copies identical) and the
  version guard (payload says 3.5.3) both pass on such a file, so it
  slipped out and Chrome rejects it on install. Forensics with an
  independent Chrome-identical verifier: v3.5.2 CRX = signature VALID
  (why 3.5.2 loaded), v3.5.3 CRX = signature INVALID over both the old
  and the new payload.
- FIX: every CRX repacked fresh from `extension/` with the SAME stable
  release key `extension-signing/advprint-printer.pem` - extension ID
  stays `likldbkamojokkfdlcjibiljpgbbnohc` (settings/pairing survive,
  hub auto-update path unchanged). Cross-proved against Chromium's own
  `--pack-extension` output for the same key: same ID, signature
  verifies.
- GUARD so it can never happen again: `tool/crx3.py verify <crx>
  [version]` (Chrome-identical check: ID/key match + RSA over
  "CRX3 SignedData" + archive + payload zip integrity + expected
  version) wired into `scripts/build-all.sh` as a hard build gate after
  the sync/version guards.
- Rebuilt artifacts: AdvPrint-Pro.crx (also re-synced to
  prebuilt/, tool/unix/hub/extension/, tool/windows/portable/hub/
  extension/, installer stage), AdvPrint-Pro-Extension-3.5.3.zip,
  advprint-pro_3.5.3_all.deb, AdvPrint-Pro-Setup-3.5.3.exe - all
  verified to embed the fixed CRX byte-for-byte (deb + NSIS payload
  extraction check).

## v3.5.2 - DASHBOARD DATA YOU CAN TRUST (success rate, save-password fix, history tools) (2026-11-15)

v3.5.1 made every dashboard CARD live; the user then reported the last
two pain points: "3.5.1 fine - need update dashboard success rate also,
now fake" and "search anything and the browser offers to SAVE A
PASSWORD - the search text as user name and the token as password -
this is very bad". Plus three everyday requests: show DATE AND TIME in
the history/visitor rows, a per-row button to VIEW the file in
history, and an extra DATE-WISE filter. Locked by `tests/test_v352.py`.

### 1. Real success rate (the "always 33.3%" is gone for good)

- The old `db_stats()` counted ONLY `status='printed'` as success over
  the 7-day window. A hub whose jobs mostly end as `saved` files (or
  whose printer is offline so jobs `fail`) sat frozen on whatever
  printed/failed ratio the week happened to hold - a number that never
  moves reads as FAKE even when it is technically real.
- NEW math: success = `printed + saved` (a saved file IS a delivered
  document), failures = `failed + dead`; `canceled` jobs are USER
  actions, not printer outcomes, so they stay out of the math.
- `/stats` now returns the full picture: `printed_7d`, `saved_7d`,
  `failed_7d`, `canceled_7d`, `total_7d` next to `success_rate`.
- The KPI tile shows the counts BEHIND the percentage: the small label
  reads "7d N ok / M fail" (was the static text "7 days") and the
  hover tooltip spells out the whole calculation ("14 printed + 2
  saved = 16 ok, 1 failed/dead -> 94.1% of 17 finished (3 canceled
  not counted)"). A number that moves AND explains itself can never
  be mistaken for demo data again.

### 2. No more browser "save password?" prompts

- ROOT CAUSE: the Connections tab token boxes were real
  `type="password"` fields. Chrome's credential heuristics pair text
  inputs with password fields on the same page - so typing in the
  history SEARCH box (or the Hub URL box, or anywhere) made the
  browser offer to save the SEARCH TEXT as a user name with the hub
  token as the password. Nothing was ever submitted anywhere; it was
  pure field-pairing noise, but it looked like the console was
  phishing its own user.
- FIX: both token boxes (Self PC token + LAN PC token) are ordinary
  text inputs now, masked by CSS (`-webkit-text-security: disc`) -
  the browser never sees a password field, so it can never offer to
  save one. The Self PC box carries `id="selfTokenInp"` and AUTO-FILLS
  with the real hub token at boot (the old markup held a static demo
  token forever - one more fake value gone); "Detect token" re-fills
  it on click.
- Belt and braces: at boot the console sets `autocomplete="off"` on
  EVERY text / search / date input, and the markup carries it on the
  history search + token + date inputs; the token-entry modal and the
  old /dashboard page search get it too. Firefox ignores
  -webkit-text-security (shows the token in plain text) - acceptable
  for an owner-only console page, noted in the CSS comment.

### 3. DATE + TIME in every row (no more "when was 14:19:41?")

- History rows, the dashboard Recent Jobs list, the Audit (visitor)
  rows, the LAN visitors' first/last hit columns, the DropZone
  activity list and the /debug problem rows used to slice
  `created_at` to the TIME ONLY ("14:19:41") - yesterday's jobs
  looked like they happened today. All of them show the full
  "YYYY-MM-DD HH:MM:SS" now. (Log-panel lines and the paired-PC
  schedule time stay time-of-day on purpose.)

### 4. History: per-row VIEW file button

- Every finished job that still has its stored file on disk gets a
  "View" button next to Reprint. It opens
  `/jobs/<id>/file?view=1&token=...` in a new tab -
  `_send_file()` learned `inline=True` and answers
  `Content-Disposition: inline` so the BROWSER's PDF viewer shows the
  document (the default stays `attachment` = download, so nothing
  changes for existing links). Raw .prn spool files get no View
  button (no browser viewer for them). The endpoint is still
  token-gated like every other GET route.

### 5. History: date-wise filter over the WHOLE database

- The filter row now has From / To date inputs + a "Clear dates"
  button. While a date is set, the table renders from a server query
  - `/jobs?limit=200&date_from=YYYY-MM-DD&date_to=YYYY-MM-DD`
  (both inclusive, both optional, bad values ignored) - instead of
  filtering only the last-100 rows the poll fetched. `db_list()`
  grew optional `date_from` / `date_to` parameters
  (`substr(created_at,1,10)` BETWEEN); the caption reads
  "date filter A -> B - N match(es)" while active.
- Clearing the dates falls back to the live poll list instantly.

### 6. Version strings

- 3.5.2 across the hub (`VERSION`, `VERSION_NAME`, boot-json
  fallbacks, embedded console title + KPI tile), the extension
  (manifest.json, popup.html, i18n.js EN+BN, api.js fallback),
  `VERSION.txt`, `START-HERE.txt`, `README.md`, the NSIS installer
  (OutFile / VIProductVersion / version keys / DisplayVersion /
  error string), the .deb control and this changelog. docs/
  RELEASE-NOTES-v3.5.2.md explains the release; the standalone
  template (`AdvPrint-Pro-Console-UI-Template-v3.5.2-ProTheme.html`)
  carries the same console.

- Zero changes to printing, IPP/RAW sockets, rules, LAN pairing,
  themes or the queue worker - everything else is exactly the
  working v3.5.1 build.

## v3.5.1 - DASHBOARD LIVE DATA (dashboard-only bug fix on v3.5.0) (2026-11-15)

The user reported that the ONE UI dashboard showed fake, never-changing
data in EVERY release: "always show 33.3% success and default printer
and other this is not dynamic". Root cause: parts of the dashboard were
STATIC DEMO MARKUP that no render code ever replaced - the hub already
returned every real value (`/health`, `/stats`, `/printers`, `/peers`,
`/dropzone`, `/config`), the console simply never wrote it into those
rows. v3.5.1 is a dashboard-only fix on the untouched v3.5.0 (ProTheme)
tree; locked by `tests/test_v351.py`.

### 1. Print Hub Status card - every row is real (3 s refresh)

- `uptime` ticks from the hub's real start time (`/health.uptime_s`
  -> hubStartTime -> fmtUptime). The static "uptime 04:12:37" is gone.
- `Service` = HEALTHY while the real worker thread is alive
  (`/health.worker_alive`), DEGRADED otherwise (was hardcoded).
- `Listen` = the address this browser actually reached (unchanged).
- `LAN sharing` = real `share_lan` + per-device LAN URL (unchanged).
- `IPP printer` = real `ipp_printer` config. ALSO FIXES: the row used
  to be clobbered with the mDNS text ("printers announce themselves")
  by the old key-guessing loop matching the substring "ipp".
- `RAW port` = real JetDirect state: `/health.raw_active` +
  `raw_printer_port` + the first actually-bound address
  (`raw_addrs`, 0.0.0.0 rewritten to the LAN IP for display);
  shows OFF with "raw printing disabled" when the port is off.
- `DropZone` = real `drop_enabled` + the live waiting-PDF count
  (`/dropzone`, now refreshed every poll, was boot/tab-only).
- `Connections` = real counts: this PC (+1 when a LAN PC is saved)
  and online/total peers from `/peers` (published by
  loadConnections into the new dashConnState). Was always "2 PCs
  2 peers".
- `Token` = the REAL token masked to first...last 4 (unchanged).
- The dashboard subtitle shows the real PC name (`/health.host`),
  not the static "AI-Lab".

### 2. Default Printer card - the REAL default printer, live

- Name: `/health.default_printer` (falls back to the configured
  printer, then to the `is_default` row of `/printers`).
- Status chip: READY / OFFLINE / PAPER OUT / ERROR from the live
  printer scan; UNKNOWN when the printer is not in the scan.
- Hold: the REAL `hold_offline` setting ("jobs wait while the printer
  is offline" + STATUS HOLD ON/OFF).
- Was hardcoded "HP Laser 103 107 108 / OFFLINE / status hold ON" in
  every previous version - even when the machine's real default
  printer was a different one.

### 3. Recent Jobs caption + KPI row

- The Recent Jobs caption now reads "last 6 of N today" with N =
  today's real job count from the job database.
- The KPI row was already live (jobs_today, 7-day success rate,
  queue size, printers ready, version) and is unchanged.

### 4. Implementation notes

- All values are written by explicit element ids (`dashUptime`,
  `dashService`, `dashListen`, `dashLan`, `dashIpp`, `dashRaw`,
  `dashDrop`, `dashConn`, `dashToken`, `dpName`, `dpStatus`,
  `dpHold`, `dashRecentCap`, `dashSub`) from the new
  `renderDashboard()`; the old key-guessing "glance" loop in
  `renderStats()` is gone (it was the reason several rows stayed
  static forever and the IPP row got the wrong text).
- Zero server-side changes: every value already came from the hub
  endpoints; only the console wiring was missing.
- Everything else is exactly the working v3.5.0 build: ProTheme
  theme engine (8 themes + density/corners/frame), rules table fit,
  single port for every queue. The standalone template
  (`AdvPrint-Pro-Console-UI-Template-v3.5.1-ProTheme.html`) carries
  the same fix; its offline sample data is labelled TEMPLATE PREVIEW.

## v3.4.8 - RULES TABLE FITS (layout-only release on the working v3.4.7 base) (2026-11-14)

The first v3.4.8 attempt bundled the table fix with three logic changes
(rule-editor kind remapping, run-bookkeeping push, /rules/test GET/POST
parity) and the result "not work, fully bug" - the user reverted to the
working v3.4.7. THIS release is rebuilt on the untouched v3.4.7 tree
and contains EXACTLY ONE functional change, the rules-table layout fix,
plus the version bump. Locked by `tests/test_v348.py`, which also
asserts the reverted logic changes STAY absent and the installer
runtime is still bundled.

### 1. THE ONE UI RULES TABLE FITS - the Edit button never leaves the card

The rules table (14 columns: # / Rule / URL address filter / Match by /
Page content / URL type / Printer / What to print / Cpl / Paper / On /
Auto / Runs / actions) used to force a ~1145px minimum width through
the `white-space:nowrap` headers, so inside a ~990px card the Runs
column and the Edit/Del buttons rendered OUTSIDE the visible card
whenever Paper or another extra column showed. Fixed at the root with
CSS only (no logic touched):

- `.tbl th` may now wrap to a second line
  (`white-space:normal;vertical-align:bottom`);
- every ONE UI `.tbl` table sits in a `<div class="tbl-wrap">`
  (`overflow-x:auto`) that scrolls horizontally INSIDE the card as a
  last resort - no column and no button can ever render outside the
  card border again (the modal `.mtable` is untouched);
- the rules table is `tbl compact` (tighter 6px cells) with shrunken
  column min-widths (Rule 84->58, URL filter 110->80, Printer 90->70,
  Cpl 30->26, Runs 58->52, actions 86->84), so at the standard 1280px
  console width it fits WITHOUT any scrolling;
- `renderRules` clamps the Page-content cell like the pattern cell
  (`.doc` + max-width on the TD) so a long "page content must contain"
  line cannot stretch the row either.

Measured on the real hub: table 990px == card 990px, overflow 0px,
Edit inside the card at 1280px; at 800px the wrap scrolls internally,
the page itself never grows a horizontal scrollbar, and scrolling the
wrap to the end brings the Edit button back inside the card rect
(`scripts/ui_check_v348.py`, PASS + screenshots).

### Everything else

Byte-for-byte the working v3.4.7 behavior: configurable hub port,
DropZone watch toggle, strict LAN share with the IP hit list, URL rules
that really match (glob/regex/contains + /rules/test), one port for
every queue, the popup printer memory, manual LAN/IPP re-scan, auto-CRX
on install, idempotent set-default.

## v3.4.7 - CONFIGURABLE HUB PORT + DROPZONE WATCH FIX + STRICT LAN SHARE + URL RULES THAT REALLY MATCH (2026-11-14)

Base: v3.4.6 (one port for every queue, the popup that remembers the
last printer, manual LAN/IPP re-scan, auto-CRX on install). The user
said "current work fine" and asked for the next version with five
items. Every item is locked by `tests/test_v347.py`.

### 1. THE HUB PORT IS CONFIGURABLE - "user can also change hub port
### to dynamic any port ... needed if any pc has already exist same
### port for diffrent software"

`port` is a normal config key now (default **9235**). The ONE UI
Settings > HUB PORT row existed since v3.2.1 but only toasted
"port lives in config.json" - it saves for real now (validated, with a
restart hint). Three more ways to move the hub: `python advprint.py
port 9300` (new CLI: shows the port with no argument, saves with one),
`"port": 9300` in config.json, and the `ADVPRINT_PORT` env (still wins
over config.json, as always). Validation: 1024-65535, and 631 / 5353 /
9100 are refused (the hub's own IPP mirror / mDNS / RAW listener).
`POST /config {"port": ...}` answers `restart:true` + a note that says
exactly what to click and which URLs must change (browser, other PCs,
IPP printer URL). The hub's boot payload carries the LIVE port
(`BOOT.port`), the Settings panel shows it, and if the port is taken
at boot by ANOTHER program, hub.log now prints all four ways to move
the hub off it. After the restart the hub shows its default-for-this-PC
port everywhere: banner, /health, pairing URLs, IPP URLs, mDNS.

### 2. DROPZONE WATCH FIX - "drop zone not work last few version
### alwase disable dropzone watch off when click to open"

Root cause found: the ONE UI DropZone panel's header button was a
static "Disable" whose handler ALWAYS posted `drop_enabled:false` -
clicking it with the watch ON killed the watch, clicking it with the
watch OFF did nothing useful, and no button anywhere could ever turn
the watch ON. The backend watcher was never broken (it re-reads the
config every poll, exactly as built in v2.8.1). The button is a real
Enable/Disable toggle now: bound once by id, label follows the live
state on every refresh (blue "Enable" when off), posts the OPPOSITE
of the current state, and the "watching" stat shows ON/OFF instead of
1/0. The classic dashboard's DropZone toggle was already correct and
stays.

### 3. STRICT LAN SHARE - "show which ip hit this printer all
### diffrent hited ip show here then hit add allow list then this
### printer can print through hub"

New config key `lan_strict` (default OFF). While it is ON the hub
records EVERY distinct client IP that touches the HTTP gate - allowed
or REFUSED, console / send portal / API / IPP - in a capped in-memory
ring (128 newest). New endpoints: `GET /lan/hits` (strict state +
newest-first rows + the current allow list), `POST /lan/allow`
(`{"ip": ...}` appends to allowed_ips - if the list was `["*"]` it is
REPLACED, which is the lock-down moment and the response says so;
`{"ip": ..., "remove": true}` takes it off; 127.0.0.1 is refused as
"always allowed"), `POST /lan/hits/clear`. The ONE UI LAN panel gets a
"Strict LAN mode" card (switch + hits table with per-row Allow /
Remove + Clear + Refresh, refreshed by the 3 s poll), the classic
dashboard LAN card renders the same list inline. Denials keep landing
in the audit trail (`acl.denied`), allows/removes too (`acl.allowed` /
`acl.removed`). The switch itself blocks nothing - blocking is what
the Allowed-IPs list does; the workflow is: switch ON, watch the hits,
Allow the real PCs, the list locks the hub down by itself.

### 4. URL RULES THAT REALLY MATCH - "how handel those kind regex
### uri/url rule dynamic id or any needed or domain" (the htncr.org
### lab set)

The ONE UI rule editor had two real defects: it never saved a pattern
TYPE (the hub's rules_mirror cleaner STRIPPED the `type` field, so
every rule degraded to a glob - regex with dynamic ids was impossible
from the UI), and its "Test which rule fires" card was static demo
content - the buttons were wired to nothing. Fixed and expanded:

- The hub keeps `type` ("glob" | "regex" | "contains") in
  rules_mirror now; the extension has understood all three for years.
- The rule editor has a **pattern type** select (Glob - `*` wildcard /
  Regex - dynamic ids / Contains - easiest) and a **"load a ready
  recipe..." dropdown** preloaded with the user's lab set:
  single-test-id report, sample->ZPL, receipt client/all/lab/admin->A5,
  whole-domain glob, any-PDF glob, contains-text.
- A server-side mirror of the extension's matcher
  (`rule_pattern_to_regex` / `rule_matches` / `evaluate_rules`) plus
  `POST /rules/test` + `GET /rules/test?url=...`: the hub evaluates
  rules_mirror EXACTLY like the browser (top to bottom, first match
  wins, on/enabled respected, optional title/kind filters) and answers
  the winning rule + printer - or "no rule" = OS default through the
  normal auto pipeline. Nothing is printed by the test.
- The Rules panel's Test box is REAL: two rows (plain URL, and URL +
  simulated page kind for content rules), Enter key works, the result
  names the rule, printer, action, paper, copies and the matched
  pattern + type. The rules table shows the type chip (GLOB/REGEX/
  CONTAINS) on every row.
- `docs/PRINT-RULES-RECIPES.md` - the proper doc the user asked for:
  the four htncr.org recipes VERBATIM with the why (the `$` anchor
  that separates ONE `tests[]` id from MANY, `%5B%5D` vs `[]`, `\d+`
  dynamic ids, `(client|all|lab|admin)` alternations, domain locking),
  the multi-test fall-through to default A4, the three ways to verify,
  and the developer file map.

### 5. NO MORE VERSION PREFIXES IN UI NOTES - "diffrent area show
### difrent version note it show ugly so only not show version before
### note"

Every "v2.8 ·", "v3.2.6 ·", "- v2.2:", "since v2.6.4", "v3.3.5 -" and
friends are gone from the ONE UI panel subs, card headers, notes and
the dashboard section titles (24 replacements; the /docs manual keeps
its version history - that is what docs are for). The About card now
says "port 9235 by default (changeable in Settings)" instead of a
hardcoded port.

Also in this release: the POST /config handler no longer NameErrors
when a body contains zero valid keys (a latent crash found while
adding the port key). One port, the popup printer memory, the LAN/IPP
manual re-scan and the auto-CRX machinery all stay unchanged.

## v3.4.6 - ONE PORT FOR EVERYTHING + POPUP REMEMBERS THE LAST PRINTER (2026-11-14)

Base: v3.3.5. The user asked the right question about the v3.3.5
design - quoting its own changelog ("One DEDICATED TCP port per
printer (9236, 9237, ... right after the hub port) ... Firewall: the
Setup now opens TCP 9235-9259") and asking **"why not hub default
port only - one port to handle different PCs to connect through IPP
or other?"** - and reported the popup printer bug ("popup selected
printer every time new page or same page reload it show selected
first, it not show current selected default selected printer; cache
show last selected, selected auto in popup"). Both are locked by
`tests/test_v346.py`:

### ONE PORT FOR EVERYTHING - the dedicated queue ports are removed

The v3.3.5 answer (one extra TCP port per printer) worked, but it was
masking tape. A CUPS server has served MANY queues from ONE port (631)
forever and Windows adds them side by side - because a client keys a
queue on the FULL URI plus the printer attributes, not on host:port
alone. The v3.3.4-era failure ("only default or only one add
possible") was a shared queue IDENTITY: every path answered with the
same printer-name/uuid. That identity has been per-queue since
v3.3.4/v3.3.5 (unique name, stable unique uuid, client-URI echo, one
mDNS service per queue with its own rp + uuid). With identity fixed,
ONE port is correct again:

- **REMOVED**: the dedicated listeners (`ippq_reconcile`,
  `ippq_stop_all`, `_IPPQ_HTTPDS`, ...), the stable port map
  (`ipp_queue_port_base`, `ipp_queue_port_allocations`,
  `ipp_queue_dedicated_url`), the `Handler.queue_binding` per-port
  routing, the config keys `ipp_queue_ports` + `ipp_queue_port_map`
  (old config.json values are silently ignored), the `/printers`
  fields `ipp_port` + `ipp_dedicated`, and the firewall range rule
  (TCP 9235-9259). The Setup's delete-rule for "AdvPrint Pro Queues"
  survives so a v3.3.5 upgrade cleans the leftover range rule.
- **KEPT, on the ONE hub port**: `/ipp/print` = the default queue,
  `/ipp/print/<printer>` = that one printer (raw name, URL-encoded,
  slug, Unicode-aware); Get-Printer-Attributes answers each queue's
  OWN identity; mDNS keeps ONE service PER queue (unique instance,
  `rp=ipp/print/<slug>`, unique uuid in TXT) - every SRV now points
  at the SAME hub port. The unicast SRV/TXT answers too.
- **Effect**: fewer sockets, ONE firewall rule (TCP 9235 + RAW 9100 +
  IPP 631 mirror + mDNS 5353), no port exhaustion at 24+ printers,
  and every printer of the hub still adds side by side from every PC
  on the LAN. The console printer cards lead with the per-printer
  path URL again.

### FEATURE - the popup shows the RIGHT printer and REMEMBERS it

The selector fell back to the FIRST printer after every popup
open/reload because it read `r.default_printer` - a field the hub
never sends (the hub answers `default`).

- FIELD FIX: `_printerApplied = r.default || r.default_printer || ""`
  - the popup now opens on the hub's CURRENT OS default.
- MEMORY: every real user pick is saved to
  `chrome.storage.local.advLastPrinter`; on the next open the popup
  auto-selects the remembered printer when the hub's default is
  unknown/unlisted (priority: hub default -> remembered -> first).
- VISIBILITY: the OS default is marked `[default]` in the dropdown
  (i18n `popPrinterDefaultTag`, EN "default" / BN "ডিফল্ট"); the
  tooltip says "Last used:" when the remembered choice is shown
  (`popPrinterLastUsed`).
- The v3.3.4 change-only guard is untouched: popup open/reload still
  sends ZERO set-default commands (programmatic select fires no
  change event; the guards + the idempotent endpoint stay).

### Unchanged on purpose

The v3.3.5 manual LAN/IPP re-scan, the auto-CRX-on-install machinery
(installer policy + silent per-start HKCU pass), the v3.3.4
multi-printer uuid fix and the idempotent set-default are all
untouched. Version 3.4.6 everywhere (VERSION.txt, hub, manifest,
popup badge, options, i18n, api.js fallback, console BOOT fallbacks,
Setup EXE). Developer delta: `docs/AdvPrint-Pro-v3.4.6-A-to-Z-DEV-GUIDE.md`.

## v3.3.5 - DEDICATED QUEUE PORTS + MANUAL RE-SCAN + AUTO-CRX-ON-INSTALL (2026-11-14)

Base: v3.3.4 (everything below is additive; the v3.3.4 uuid fix, the
popup printer/reload/network release and the idempotent set-default
stay unchanged). One still-broken report + two new requests, each
locked by `tests/test_v335.py`:

### BUG 1 (deep fix) - "ipp work fine but only default or only one add
posible ... when add aggain another it show error to add"

v3.3.4 gave every queue its own uuid, but all queues still answered on
the SAME endpoint: one shared mDNS SRV record (same host:port) and the
same `ip:9235/ipp/print` URL family. Windows' Add-Printer flow keys a
connection on host:port first - the second queue resolved to the
endpoint that was already installed and the add errored. The only fix
Windows cannot argue with is a DIFFERENT endpoint:

- **One DEDICATED TCP port per printer** (9236, 9237, ... right after
  the hub port): every queue port serves exactly ONE printer for ALL
  `/ipp/print*` paths (`Handler.queue_binding`). Firewall: the Setup
  now opens TCP 9235-9259 (rule "AdvPrint Pro Queues").
- **One mDNS SRV PER SERVICE with its own port** - `_mdns_services()`
  6-tuples (instance, rp, ty, note, slug, port); the announce packet
  AND the direct unicast SRV answer both carry the queue's port.
- **STABLE ports**: the allocation (`ipp_queue_port_allocations`) keeps
  existing assignments and is persisted in config
  (`ipp_queue_port_map`) - an installed queue survives restarts; a
  removed printer frees its port; ports off / bind refused gracefully
  fall back to the path queue.
- All three address forms keep working: `ip:9235/ipp/print` (central),
  `ip:9235/ipp/print/<printer>` (path) and the NEW
  `ip:<queue-port>/ipp/print` (dedicated). `/printers` now returns
  `ipp_port` + `ipp_dedicated` per printer; the console printer cards
  show the dedicated URL with a COPY button; the queue-port landing
  page describes the bound printer.

### FEATURE 2 - the "Show other PCs (LAN / IPP)" list is MANUAL now

"printer page when Show other PCs (LAN / IPP) on it auto load every
time no need this page has re-scan option it just manualy trige when
need." Before, the 3 s poll re-probed the paired LAN PC and rebuilt
the remote cards on EVERY tick. Now the list renders from the LAST
MANUAL SCAN (zero network during polls), and a FRESH probe of the
other PC happens ONLY when the user asks: the Printers panel
**Re-scan** button (which now also re-reads the other PC when the
switch is ON) or the switch itself. `GET /peer/status?fresh=1` skips
the 8 s probe cache. With the switch ON and nothing scanned yet, a
hint card explains the manual flow ("press Re-scan").

### FEATURE 3 - AUTO CRX ON INSTALL: the tool installs its own extension

"when tool install it auto add update crx extention so extention also
built in in this tool auto update or install this extention."

- **The Setup now writes the FULL extension policy itself**
  (`EXT_FORCELIST_FULL`): Forcelist + ExtensionInstallAllowlist +
  ExtensionInstallSources for Chrome, Edge, Brave, Chromium, Vivaldi
  AND Opera - machine-wide (HKLM) AND for the current user (HKCU).
- **The hub re-applies the per-user pass SILENTLY on every start**
  (`autocrx_hkcu_auto`, config key `autocrx_hkcu`, default ON): HKCU
  needs no elevation - no UAC, no PowerShell script, no .bat. Every
  Chromium browser picks the built-in CRX up at its next start and
  auto-updates it from this hub's `/extension/updates.xml` on every
  later release. The console Extension tab gets the
  "Auto-install/update the extension (this PC)" switch.
- The v3.3.4 one-click "Auto-integrate (admin)" (HKLM+HKCU elevated)
  and the .bat offline fallback stay as they are.

## v3.3.4 - MULTI-PRINTER IPP ADD + POPUP PRINTER/RELOAD/NETWORK RELEASE (2026-11-14)

Base: v3.3.3 (user-verified "popup update and ipp work fine"). Three
new real-world reports, each locked by `tests/test_v334.py`:

### BUG 1 - "only default or only one add possible" - multi-printer IPP add
On the LAN, Windows could add the hub ONCE (the central queue bound to
the hub's default printer); adding a SECOND, per-printer queue
(`http://ip:9235/ipp/print/<printer>`) was refused - Windows reported
the printer as already existing / errored out. Root cause: the mDNS
(Bonjour) announcer stamped the SAME `UUID` TXT record on EVERY
advertised service - the central queue AND all per-printer queues.
Windows/Bonjour use that UUID to tell printers apart, so the second
per-printer service looked like a re-announcement of the first one and
the add was rejected. Fix: every service now carries its OWN stable
uuid - the hub uuid for the central queue, a per-queue uuid
(`token|hostname|queue-slug`) for each printer queue (`_mdns_txt_records
(slug=...)`, `_mdns_services()` 5-tuples). Fixed on BOTH answer paths:
the proactive announce packet AND direct unicast TXT queries (Windows
asks one instance by name). The per-printer IPP endpoints themselves
(v3.0.9/v3.2.9: Get-Printer-Attributes / Validate-Job / Print-Job on
`/ipp/print/<printer>` with the queue URI echoed and a unique
printer-uuid per queue in IPP too) stay unchanged - they already
worked; discovery was what made the SECOND add impossible.

### BUG 2 - "popup reload / set printer - cmd continues to run multiple times"
Two layers fixed, so the OS setter command (Windows PowerShell
SetDefaultPrinter / Unix lpoptions -d) runs EXACTLY ONCE per real
user change and NEVER on a popup open/reload:
- POPUP: the new printer selector sends set-default ONLY when the
  user picks a DIFFERENT printer. Popup open/reload only SELECTS an
  option programmatically (a programmatic value set fires no change
  event); `_printerApplied` blocks a repeat for the same printer;
  `_settingPrinter` blocks parallel calls; a failed set reverts the
  selection. `refresh()` gained an in-flight guard so the popup boot
  storm can no longer stack duplicate hub calls.
- HUB: POST /printers/set-default is IDEMPOTENT now - when the
  requested printer IS already the verified OS default (cached read,
  10 s), the endpoint answers immediately with `unchanged: true` and
  spawns ZERO commands. Even a looping or old-UI client can no longer
  multiply the cmd.

### FEATURE - the popup is a control surface now (user-approved ONE design, UI update)
The popup ships the new ONE design (navy gradient header, overlapping
status pill, inline reload arrow beside the printer selector, three
Power switch tiles, wide Options card):
- PRINTER selector: the hub's printers with their statuses; the
  current OS default is preselected (shown in the tooltip); picking
  another printer makes it the OS default (via the guarded, idempotent
  endpoint). New `hubSetDefault` background message.
- RELOAD button (the arrow beside the selector; the network icon is
  clickable too): re-reads hub state, switches, printers and jobs -
  with a spinning indicator and a one-reload-at-a-time guard. Reload
  never sends set-default.
- NETWORK ICON in the header: gray = hub offline, green = hub on this
  PC, teal + pulse = Sharing is ON and the hub listens on the LAN
  (other PCs and phones can send jobs). The tooltip names the state
  and the listening address (hub /health `lan_bind_addrs`).
- "Receive" is now "Sharing" + CONNECTION icon: the Share Receive
  switch is labelled Sharing (en + bn) and carries the network-nodes
  icon instead of the download-tray arrow (Save PDF keeps its download
  icon). Behaviour unchanged - the switch still writes hub share_lan.
- New i18n strings (en + bn, incl. popSelectPrinter); popup version
  badge = manifest version (3.3.4).

### FEATURE - AUTOCRX: browser auto-integration is INTERNAL (no extra .bat)
No extra .bat needed any more: the hub runs the policy pass itself.
`ext_policy_activate()` generates `advprint-activate-extension.ps1`
(the SAME policy writes the fixed .bat does: Forcelist + Allowlist +
Sources for Chrome/Edge/Brave/Vivaldi/Chromium/Opera, HKLM + HKCU,
duplicate-skip, never deletes) and starts it ONCE via
`Start-Process powershell -Verb RunAs -Wait` - a single UAC prompt -
then reads back a JSON result for a real per-browser report. Entry
points: ONE UI console Extension tab > "Auto-integrate (admin)";
`POST /extension/policy/activate` (optional `{"host": "ip:port"}` for
LAN activations); `POST /tool` action `autocrx`; CLI
`python advprint.py activate-extension [host:port]`. The .bat stays in
prebuilt/ as an offline manual fallback only.

### FIXED - allow_extention_advprint_pro.bat (Apply HKLM / Apply HKCU)
The old script DELETED `ExtensionInstallForcelist` on every run and
never wrote it back - so the CRX force-install was silently wiped and
"Apply HKLM / Apply HKCU" seemed to do nothing (the bat "worked" - it
wrote Allowlist + Sources - while removing the one policy that makes
the extension install). The rewritten helper:
- writes ALL THREE policies per browser (Chrome, Edge, Brave, Vivaldi,
  Chromium, Opera): Forcelist (`ext-id;http://hub:9235/updates.xml`),
  Allowlist, Sources - with duplicate-skip (no slot churn);
- has a real MENU: [1] Apply HKLM (machine-wide; auto-elevates via UAC
  when double-clicked without admin), [2] Apply HKCU (current user, no
  admin needed), [3] Apply BOTH, [R] Remove, [0] Exit - and can be
  scripted: `...bat HKLM|HKCU|BOTH|REMOVE`;
- asks for the hub address once (Enter = 127.0.0.1:9235; LAN PCs can
  enter the hub IP so the policy points at the reachable URL);
- no longer deletes anything in the apply path (Remove is explicit);
- fixed the truncated `http://127.0.0` success hint.

### DELIVERY
Full source + full code zip: `AdvPrint-Pro-v3.3.4-FULL.zip` (source
tree + built artifacts: CRX3, extension zip, Windows Setup EXE, deb,
SHA256SUMS). Extension copies synced (manifest 3.3.4); hub VERSION
3.3.4 in BOTH `tool/unix/hub/advprint.py` and
`tool/windows/portable/hub/advprint.py` (byte-identical).

## v3.3.3 - SHARE SEND POPUP-FIX + PEERS-ONLINE RELEASE (2026-11-12)

Base: v3.3.2 (user-verified "v3.3.2 version work fine"). Four new
real-world reports from the same LAN, each locked by `tests/test_v333.py`:

### BUG 1 - false popup: Share Send Mode "cant be on"
Flipping the Connections LAN PC card's Share Send switch popped
"Connect the LAN PC first - enter its hub URL + token and press
Connect" EVEN THOUGH the card showed CONNECTED and the pairing was
saved. Root cause (console.html): the switch handler pre-checked the
in-memory `lanPeerState` and blocked the flip while it was still null.
`lanPeerState` stays null until the FIRST `/peer/status` answer - and
that answer waits behind seven sequential poll calls (health, stats,
queue, printers, jobs, audit, config; /printers alone can take seconds
on Windows WMI), so clicking Share Send right after opening the console
always hit the false popup. Fix: the client no longer blocks - the POST
goes out and the SERVER (which reads the persisted lan-pc pairing)
decides; on 400 the switch reverts and the server's real message shows.
The 3 s poll can no longer visually revert an in-flight flip
(`_shareSendPending` guard), and the switch mirrors
`cfgCache.share_send` from the main poll body so a saved ON state never
renders OFF during the boot window.

### BUG 2 - peers table: "conected hub online and on but other pc show offline"
The Other PCs (peers) table showed every peer OFFLINE forever and every
Shift queue button stayed disabled - while the LAN PC card above showed
CONNECTED for the SAME PC. Root cause: the `/peers` endpoint answers
with the field name `alive`, but the console table read `p.up`
(undefined on every response). Fixed on BOTH sides: the hub now sends
`up` AND `alive`, the table reads `p.up || p.alive`. Two more lies in
the same table fixed: every row read "\u00b7 PC" because the endpoint
never returned the entry's name/label (it does now, so the row shows
which PC it is), and the table only rendered at page load - a peer that
came online stayed OFFLINE until a manual reload (now refreshed on
every poll; `/peers` is cached 15 s server-side, so this costs
nothing).

### BUG 3 - the SAME PC listed twice (duplicate peer rows)
The peers table listed `http://192.168.1.101:9235` TWICE. Root cause:
the LAN PC card's Connect (`/peer/pair`) removed only entries NAMED
"lan-pc", so an entry for the same hub saved earlier by an invite link
(name = the PC's host name) survived next to the fresh pairing; the
duplicate probed with a stale token. Fixed everywhere: peer_hubs
entries are deduped by normalized URL (scheme://host:port, lowercased)
on every write path - `/peer/pair`, invite `/peer/connect`, POST
/config peer_hubs cleaning - `/peers` dedupes defensively at read time,
and job forwarding (`_try_peer_forward`) can never hand the same job to
the same hub twice. Bonus fix in the invite flow: opening an invite
link for an ALREADY-PAIRED PC used to DELETE the lan-pc entry and
append a plain host-named one - silently unpairing Share Send Mode so
the switch later answered "Connect the LAN PC first" (the v3.3.2
popup's second root cause). The invite now updates the lan-pc entry in
place.

### BUG 4 - Shift queue was doubly broken
The "Shift whole queue to" input kept its static demo value
(http://10.26.94.77:9235 - a PC from the design mockup) forever, and
"Shift all waiting" read `qsa(...)[1]` - which, after the LAN PC card
was inserted above it, is the SELF PC TOKEN field, so the shift fired
at a garbage "URL". Plus both console Shift buttons sent
`{peer: url}` while the endpoint reads `target` - the URL was silently
ignored and the endpoint guessed the first live peer. Fixed: the input
has `id=shiftTarget`, is prefilled with the LAN PC's URL (else the
first ONLINE peer), the handlers read it by id and send
`{target, scope:"all"}`, and `/queue/shift` accepts `peer` as an alias
for `target` (older consoles keep working).

### Verification
- `tests/test_v333.py`: 21 checks - /peers `up`+`alive`+name/label +
  dedupe, /peer/pair same-URL dedupe (no duplicate rows), invite
  preserves the lan-pc pairing, share_send validation still refuses
  ON-without-peer, /queue/shift accepts target AND peer, shift token
  lookup by normalized URL, console.html contains no blocking
  pre-check + has shiftTarget + polls loadConnections.
- full pytest suite green; console.html JS node --check clean.


## v3.3.2 - SHARE SEND MODE + WINDOWS IPP ADD-FIX RELEASE (2026-11-12)

Base: v3.3.0 (the any-PC invite / dual-stack listener release) with the
v3.3.1 LAN-PC work redone properly. Every fix is locked by
`tests/test_v332.py`. Four real-world reports from the LAN, all fixed:

### BUG 1 - Windows "couldn't connect to the printer" (IPP add, any PC)
Adding `ipp://<hub-ip>:9235/ipp/print` (or a per-printer queue) from
another PC failed with the Microsoft IPP Class Driver error. Root
cause: the Get-Printer-Attributes response was missing the RFC 8011
REQUIRED `uri-security-supported` printer description attribute - the
strict MS parser refuses the whole response when a required attribute
is absent. Also locked down:
- `uri-authentication-supported` and `uri-security-supported` now carry
  EXACTLY ONE value per `printer-uri-supported` entry (RFC parity rule;
  the old code hardcoded two "none" values, which broke the moment a
  client URI was echoed into the list on a multi-adapter hub)
- additional IPP values (empty name) belong to the attribute right
  before them - all auth values are emitted before the security values,
  never interleaved
- the v3.0.8 strict wire lint (tests/test_ipp.py) covers the new
  attribute and the parity rule for the generic AND per-printer queues

### BUG 2 - tokenless IPP Print-Job > 1 MB died mid-transmit
`_preauth_gate()` answered 401 BEFORE reading a >1 MB body without a
token. Windows speaks IPP without any token (like a physical network
printer) and its Print-Job bodies are routinely over 1 MB, so the
still-transmitting client got a connection abort and every real print
died even when the add had succeeded. IPP routes (`/ipp/print`,
`/ipp/print/<queue>`, `/ipp`) are exempt now; the hub keeps its own
IPP guards (ipp_printer switch, browser-Origin refusal, 25 MB body cap,
per-request audit with the source IP).

### BUG 3 - unknown per-printer queue hard-404'd the whole add flow
A queue name that did not match any local printer (slightly mistyped,
or "device address" typed by hand) answered a JSON 404 to
Get-Printer-Attributes -> "Windows couldn't connect to the printer"
again. Now the add VALIDATES: Get-Printer-Attributes / Validate-Job
answer as the generic queue with the requested name as printer-name and
the client URI echoed (the add succeeds), Print-Job prints on the hub's
default destination with an audit note, and the browser landing page of
an unknown queue is the generic how-to page instead of raw JSON.

### BUG 4 - SHARE SEND MODE ("auto redirect own ip") is REAL now
The Connections panel's "Another PC (LAN PC)" card was a demo mockup:
its Connect button read the SELF PC URL field (hence "it redirects own
ip") and a reload wiped everything. Rebuilt end to end:
- `POST /peer/pair {url, token}`: validates the URL, REFUSES self-pairs
  (loopback / this hub's own IPs on its own port), probes the OTHER PC
  with its token, requires its LAN sharing ON, and persists the pairing
  as the `lan-pc` peer_hubs entry in config.json - reloads and hub
  restarts keep it
- `GET /peer/status`: the card's state source on every poll - pairing,
  live probe (peer version, ITS LAN sharing / IP printer state, its
  printer list, latency) and the switch state; probes cached 8 s
- `POST /peer/unpair`: the Clear button - forgets the pairing, Share
  Send OFF
- Share Send Mode switch (in the card, saves instantly): `POST /config
  {share_send}`; server-side rejects ON without a persisted pairing
  (the exact "Connect the LAN PC first" state can no longer be a
  transient UI lie), and when ON the worker forwards EVERY new job to
  the paired PC first (peer lacks the printer -> prints locally with an
  audit note)
- the LAN PC hub URL input is NEVER auto-filled with this PC's own
  address any more (the "auto redirect own ip" root cause); the saved
  OTHER-PC URL is restored from config instead, the token is never
  rendered back
- `POST /peer/test-page {printer}`: prints a test page on the paired
  PC's named printer through a server-side relay (no cross-origin
  browser call, no token in the page)

### Printers panel - devices from a different IP
New "Show other PCs (LAN / IPP)" switch (`show_remote_printers`): the
paired LAN PC's devices appear as extra cards with a LAN PC / IPP
badge, the source ip:port, the device's own `ipp://` URL and Test Page
/ Set Default (disabled - the default belongs to that other PC) /
Details actions.

## v3.3.0 - THE ANY-PC INVITE + DUAL-STACK LISTENER RELEASE (2026-11-12)

Base: v3.2.9 - the multi-PC IPP release (per-printer queue echo, 128
backlog, per-device hub URLs) with every earlier fix unchanged. Three
new real-world reports from the LAN, all fixed and locked by
`tests/test_v330.py`.

### BUG 1 - the invite page connected the WRONG PC ("it redirect own pc")
Opening `http://<hub-ip>:9235/connect?t=<token>` on another PC showed a
page that pointed at the serving PC's own `lan_ip()` guess - and a user
who opened the invite ON the hub PC itself got a form that silently
added the hub to ITS OWN `peer_hubs`. Fixed end to end:
- the invite page builds the hub URL from the address THE VISITOR
  actually used (sanitized Host header, v3.2.9's per-device rule) - the
  exact `ip:port` the user typed is the exact peer that gets saved
- a loopback visitor gets a NEW self-invite explainer page
  (`connect_self_html`) instead of the add-to-self form: what happened,
  and the 3 steps to connect the other PC for real
- `POST /peer-connect` REFUSES a self-invite (peer URL == this hub's
  own LAN IPs / hostname / localhost on the hub's port) with a clear
  result page - nothing is written to config.json
- the page probes the VISITING PC's own hub (127.0.0.1:9235/health)
  before you click: green "your PC's hub is running" or a readable
  warning + manual `peer_hubs` snippet instead of a raw browser
  connection error; the submit is retried over fetch and failures are
  explained inline
- a `?t=` mismatch now explains the real cause: the token may belong to
  a DIFFERENT PC's hub (the exact confusion behind the report)
- the page lists the hub's OTHER addresses (IPv4 + IPv6) as one-click
  "use this" chips when the typed address is not the best route

### BUG 2 - every listener answers on IPv4 AND IPv6, every interface
The LAN hub (9235), the standard IPP mirror (631) and the RAW JetDirect
port (9100) each bound exactly ONE IPv4 address (`lan_ip()`) - on a PC
with several adapters the hub was DEAF on all the others, and nothing
ever listened on IPv6. Now:
- new `bind_listener_sockets()`: one IPv4 socket per non-loopback
  interface IP + one `[::]` socket with `IPV6_V6ONLY=1` (backlog 128 on
  every socket; partial binds degrade gracefully, never fatal)
- the LAN panel "Hub addresses" chips and the RAW / 631 rows show the
  REAL bound sockets (health: `raw_addrs`, `ipp_std.addrs`,
  `lan_bind_addrs`, boot: `lan_ips6`); URLs wrap IPv6 in brackets
- the ensure() refreshers rebind when the INTERFACE SET changes (new
  Wi-Fi/VPN adapter picked up automatically, not just when `lan_ip()`
  moves)
- mDNS announces an AAAA record (and answers AAAA queries) when the hub
  has a usable global/ULA IPv6 - IPv6-only LANs can discover + print
- the ACL story is unchanged: `allowed_ips` (`*` / exact / CIDR /
  wildcard) gates every connection on every bound socket, the UI stays
  loopback/own-IP only

### BUG 3 - per-printer IPP queues work for ANY printer that exists
The old queue slug folded every non-ASCII character away, so Bangla /
Arabic / CJK printer names ALL collapsed to the single slug `printer` -
those queues collided and none was separately addressable. Now:
- `_ipp_queue_slug` is Unicode-aware (`\w`): distinct slugs for every
  script, percent-encoded in the `ipp://` URL and the IPP
  `printer-uri-supported` echo
- queue matching runs through a collision-tolerant JOIN key - dash /
  underscore / space / %20 variants all resolve to the same printer,
  and queues added before v3.3.0 keep working after the upgrade
- a negative queue match force-refreshes the OS printer list ONCE
  (rate-limited): a printer added on the hub PC gets its own queue in
  seconds instead of after the 30 s list cache + 5 s negative memo
- the unknown-queue 404 lists the queues that ARE live right now, and
  the mDNS announce cap went 12 -> 24 printers so bigger labs see every
  queue in their printer picker

Everything from v3.2.9 stays unchanged.

## v3.2.9 - THE MULTI-PC IPP RELEASE (2026-11-12)

## v3.2.9 - THE MULTI-PC IPP RELEASE (2026-11-12)

Base: v3.2.8 - the clean ipp:// URL, the scheme-free Website API rule
and every earlier fix unchanged. Three real-world multi-PC reports by
the user on the AI-Lab LAN, all fixed and locked by `tests/test_v329.py`.

### BUG 1 - a per-printer queue refused to connect from other PCs
Adding `ipp://<ip>:9235/ipp/print/<printer-name>` on a SECOND PC failed
with "Windows cannot connect", while the generic `/ipp/print` kept
working. Root cause: `Get-Printer-Attributes` answered with only the
generic `printer-uri-supported` pair - the client never saw the queue
URI it had asked for, so the Add-Printer validation refused it. The
IPP node now echoes the queue end to end:
- `printer-uri-supported` leads with BOTH forms of the queue URI
  (`http://ip:9235/ipp/print/<slug>` + `ipp://...`), then the generic pair
- `printer-name` is the REAL printer name (was the hub hostname),
  `printer-info` says "AdvPrint Pro queue <name> on <host>"
- every queue gets its own stable `printer-uuid` (clients remember each
  queue separately) and `job-uri` under the queue path
- a queue name that arrives ONLY in the request's `printer-uri`
  attribute is honoured too (Windows class driver, Android print
  services) - the job still lands on the right printer

### BUG 2 - one hub, MANY PCs: the node is now professional and optimized
- accept backlog raised 5 -> 128 on ALL listeners (9235 hub, 631 IPP
  mirror, RAW 9100): with several PCs/phones printing at once the old
  backlog refused burst connects (the "works alone, breaks when more
  than one PC prints" report)
- every `_IPP_JOBS` session mutation (Send-Document append/counter/
  join, Cancel-Job flag, Get-Job-Attributes read) now runs under the
  session lock - parallel PCs can no longer interleave
- per-printer queue name resolution is memoized (10 s hit / 5 s
  negative TTL, thread-safe) - N PCs adding printers no longer re-run
  the OS printer enumeration per request
- `_write_atomic` temp files are unique per call and virtual-PDF saves
  are serialized: two jobs for the "File (PDF)" printer in the same
  second no longer kill each other's `.part` file (one job silently
  failed with `[Errno 2]`)
- every ACL 403 now echoes the ACTIVE `allowed_ips` rules, and the IPP
  landing page states who may print - `*` / exact IP / CIDR / wildcard
  are enforced identically on 9235, 631 and RAW 9100

### BUG 3 - every LAN PC saw the SAME hub URL
All pages showed `http://<hub-lan-ip>:9235` (the hub's default-route
address - on a PC with a VPN/adapter that can be an address the client
can NOT reach). Now:
- pages build their URLs from the address THE OPENING DEVICE used
  (Host header, sanitized) first, then the hub's best IP
- the LAN panel lists EVERY interface IP of the hub as copyable chips
  ("Hub addresses" row) so each PC picks its own reachable ip:port
- `/printers` queue URLs, the queue landing pages, the main IPP landing
  page (9235 + 631) and the console boot JSON are all per-device
- the LAN PC hub URL input follows the device that opened the page

Everything from v3.2.8 stays unchanged.

## v3.2.8 - THE ipp:// + HTTP-PAGE FIX RELEASE (2026-11-11)

Base: v3.2.7 - the complete Developer API guide, full API parity and
every earlier fix unchanged. Two real-world bugs reported by the user
on the AI-Lab PC, both fixed and locked by `tests/test_v328.py`.

### BUG 1 - IPP landing page printed the protocol twice
- Opening `http://192.168.1.101:9235/ipp/print` in a browser showed
  `ipp://http://192.168.1.101:9235/ipp/print` - the page prepended
  `ipp://` to `lan_share_url("ipp")`, but that value is an `http://`
  URL, so the `.replace("ipp://", "")` safety call never fired and the
  address Windows/macOS/iOS/CUPS expect was malformed.
- NEW `_ipp_scheme_url()` + `ipp_scheme_bare()` helpers in
  `tool/unix/hub/advprint.py`: strip `http://` / `https://` FIRST, then
  prepend `ipp://` (idempotent for URLs already carrying `ipp://`).
  `ipp_landing_html()` now renders the one clean printer URL
  `ipp://192.168.1.101:9235/ipp/print` next to the browser-friendly
  `http://...` URL. The per-printer landing page (`/ipp/print/<printer>`)
  was already correct and stays as-is.

### BUG 2 - window.advprint worked on https:// but not on http:// pages
- Root cause: the v2.9.1 Website API allowlist (`background.js`
  `apiSiteAllowed()`) pinned the SCHEME - a pattern typed as
  `https://host/*` matched https pages only, so the SAME site served
  over `http://` was refused with the misleading
  "add the site in AdvPrint Pro Options > Website API" message (the
  extension Options page never had such a section).
- v3.2.8 rule: **the HOST is what you allow, not the transport** - a
  pattern that pins `http://` or `https://` now matches that host on
  BOTH web schemes; `*://host/*` and bare-host patterns stay
  scheme-free; `file://` and other schemes still never match.
- The refusal message now names the real editor (AdvPrint Pro Console
  > Connections > Website API) and suggests a ready-made pattern for
  the blocked host (`*://<host>/*`).
- The console Website API card documents the scheme rule inline
  (embedded CONSOLE_HTML + console.html - re-embedded with
  `scripts/embed_console.py`, the new version-agnostic replacement for
  the per-release embed helpers).
- `docs/DEVELOPER-API.md` gained a full "Website API permission"
  section: default `*`, the four pattern forms, the scheme rule, and
  the exact troubleshooting case "works on https, not on http".

### BUG 2 - DELIVERY layer: the hub was still serving extension 3.2.6

  (found by the user's follow-up: "http localhost site not print api
  advprintpdf but urlopen pdf work for both - where actually the
  http/https bug?")
- The browser extension is AUTO-UPDATED from the hub's own package
  (`/extension/updates.xml` + `/extension/AdvPrint-Pro.crx`), and
  Chrome only updates when that package shows a HIGHER version. The
  v3.2.8 build signed a fresh 3.2.8 CRX into `dist/` and the installer
  stage but left the EMBEDDED hub copies stale
  (`tool/unix/hub/extension/`, `tool/windows/portable/hub/extension/`
  still carried 3.2.6) - so paired browsers silently never received
  the fix and kept the old scheme-pinned refusal on every http page.
- Build (`scripts/build-all.sh`): after signing, the fresh CRX is
  copied to BOTH embedded locations + the installer stage, byte-
  compared against `dist/AdvPrint-Pro.crx`, its manifest version is
  parsed and the build HARD-FAILS unless it equals `VERSION.txt`.
- Hub (`advprint.py`): NEW `_ver_lt()`; `ext_health()` (the /health
  `extension` block), `/extension/info` and the `/extension` page now
  report `hub_version` + `stale` (served package older than the hub);
  the `/extension` page renders a red "Stale package - your browsers
  are NOT auto-updating" warning with the exact fix. `crx_package()`
  already re-parsed on file change, so dropping a fresh CRX over the
  old one heals the hub WITHOUT a restart.
- Console (ONE UI): the Extension panel chip shows the REAL served
  version (fetched from `/extension/info`, an open endpoint) instead
  of the hub version, and a red `#extStaleWarn` banner explains the
  trap the moment the served package is older than the hub.
- User-facing upgrade path: re-run the v3.2.8 Setup (or copy
  `prebuilt/AdvPrint-Pro.crx` over `hub/extension/AdvPrint-Pro.crx`),
  wait for Chrome's auto-update (or chrome://extensions > Update),
  confirm chrome://extensions shows 3.2.8. No settings migration.

### Housekeeping
- Version rolled everywhere (hub VERSION/VERSION_NAME, VERSION.txt,
  manifest.json, popup, options, i18n, api.js fallback, console boot
  fallback, setup.nsi, DEB control, README "What's new").
- `tests/test_v328.py` locks both fixes AND the delivery guard
  (embedded-CRX freshness, `_ver_lt`, `ext_health` stale flag,
  build-script sync lines, console warning markers); the rolling
  version pins in test_hub_v2 / v321 / v322 / v323 / v324 / v325 /
  v326 / v327 moved to 3.2.8; historical content checks untouched.

## v3.2.7 - THE DEVELOPER API RELEASE (2026-11-10)

Base: v3.2.6 - every fix and the local-only UI security model unchanged.
This release turns the print API into a documented product surface:
every method, every option, every response field, with full worked
examples for the real cases - shipped in THREE places so the answer is
always one click away.

### The Developer API guide - A-to-Z, with every case
- NEW `docs/DEVELOPER-API.md` (~600 lines): `window.advprint` method by
  method (status/printers/history/printPage/printPdf/print/printPdfLink)
  with the camelCase -> hub mapping, the Promise/timeout/fallback
  mechanics and error-handling patterns; direct HTTP `POST /print` with
  the three token placements and FOUR body styles (JSON / raw PDF bytes
  / raw label bytes `kind=raw` / multipart + the CSP form fallback); the
  payload-source priority order; the full option reference (priority 1
  urgent first, pages ranges + odd/even, n-up, quality presets AND
  explicit DPI, scale, margins, duplex, paper, tray, profiles,
  destination file, queue:false instant mode, run_at scheduling, dedupe
  override, reason, watermark); the response fields and the 400/401/403/
  421/500 error map.
- THE CASES the guide answers step by step:
  - SAME PC, MANY PRINTERS - receipt on the thermal roll + invoice on
    the laser at the same moment (`queue:false` = one thread per job,
    truly parallel), one call per printer loops (the dedupe key includes
    the printer, so the same PDF to 3 printers is 3 jobs, never
    blocked), printer groups as ordered fallback lists.
  - MANY PCs, ONE HUB - the whole LAN POSTs to
    `http://<lan-ip>:9235/print` (Allowed-IPs decide, the console UI
    stays local-only); what actually serializes (FIFO worker, max 2
    headless renders, dedupe window) vs what runs in parallel (instant
    threads, raw jobs, every HTTP request).
  - PDF + ZPL AT THE SAME TIME - raw jobs skip the printer probe and
    run beside the PDF pipeline; full `^XA...^XZ` label examples in
    curl/JS/Python (latin-1 verbatim, YOU own `^PW/^LL/^PQ`) and the
    ESC/POS marker builder (`#big |center| |right| |cut| |drawer|
    |barcode:| |qr:|`).
  - Plus: scheduled end-of-day prints (`run_at`), urgent jobs
    (`priority:1`), duplex booklets + n-up, archive-as-PDF, watermarked
    reprints with audit reasons, kiosk printer-by-paper routing, and
    the complete URL & token map (`ipp://` vs `http://`, per-printer
    queue slugs, 631 mirror, RAW 9100, `/send`, local-only `/ui`).
- The hub `/docs` page grew **section 9 "Developer API"** (9a methods,
  9b HTTP, 9c multi-printer cases, 9d raw printing, 9e URL/token map)
  with a TOC entry; the **in-UI Docs modal** grew the same section 9
  with the live hub URL/token baked in; `docs/EXTENSION-API.md` and
  `docs/API.md` now carry the full option table and point at the new
  guide.

### window.advprint.print() - FULL API PARITY (v3.2.7)
- The extension now also passes `run_at` (scheduled printing), `queue`
  (instant mode), `dedupe` (repeat override), `tray` (CUPS tray) and
  `watermark_text` to the hub - the extension API and the HTTP API
  accept exactly the same option set (extension/background.js).

### Version 3.2.7 everywhere
- VERSION.txt, hub VERSION/VERSION_NAME, extension manifest + popup +
  options + i18n, api.js fallback version, console boot default.

---

## v3.2.6 - SEVEN BUGS + THE UI SECURITY MODEL (2026-11-10)

Base: v3.2.5 - every v3.2.5 fix unchanged. Seven reported defects fixed,
one new feature, two removals and a brand-new security model - each
locked by tests (397 passed) AND verified live in a real browser.

### 1. History / Queue clear really cleans (was "clear but not clean")
- `POST /queue/clear` now cancels every live job (queued / held /
  scheduled / printing) AND deletes every terminal row, so the queue
  view is actually EMPTY afterwards. The old code only flipped queued
  jobs to canceled and left every row visible.
- `POST /queue/clear {finished:true}` is now honored as an alias of
  `POST /history/clear` (the console sent that body for years and the
  hub silently ignored it).
- The console "Clear ALL history" button calls `/history/clear` (the
  real endpoint) instead of `/queue/clear` with a dead body.
- Waiting jobs are never touched by the history clear.

### 2. Printer Details no longer doubles the path
- `/printers` returns `ipp_path` as the BARE queue slug; the console
  joins `BASE + "/ipp/print/" + slug` itself.
- `http://127.0.0.1:9235/ipp/print/ipp/print/<printer>?token=...` is
  dead - Details opens the working per-printer URL.

### 3. LAN panel top switch works + Copy URL carries the token
- The header Disable/Enable button was never wired (only the rows
  were) - it now toggles `share_lan` and its label follows the state.
- "Copy URL" (header + row) now copies
  `http://<ip>:9235/ui?token=<token>` - the old copy was a bare,
  token-less URL that opened the token error page.

### 4. LAN-share row Copy URL carries the token
- Same action as 3 - both Copy URL buttons are fixed.

### 5. QR encodes http:// - copy keeps ipp://
- `/qr?kind=ipp` hard-pins the http:// printer URL as the SCANNABLE
  payload: phone browsers cannot open ipp:// (they Google-search it).
- The QR modal displays `ipp://<ip>:9235/ipp/print` and the Copy
  button keeps the ipp:// printer URL (what Windows / macOS / CUPS
  expect); the note explains both URLs.

### 6. Install doc not backdated + Docs button inside the UI
- The self-host extension page no longer claims "(v3.0.7)" - it shows
  the current VERSION; the /docs install section uses @@VERSION@@.
- NEW: the console has an in-UI Docs modal (Help > Quick start guide,
  About > Docs, About > Release notes) - the guide opens INSIDE THE
  ONE UI with 8 sections (quick start, extension install, printing,
  LAN sharing + security, IPP per OS, send portal, tokens, trouble-
  shooting) + release notes. "Full guide page" keeps /docs for deep
  links. No extra old-UI tab needed.

### 7. SECURITY - the console UI is local-only
- "only own ip or loopback ip can show ui. But LAN Sharing & Other PCs
  related Send/IPP etc different ip can call or access":
  `_mgmt_locked()` answers non-local callers with a branded 403 for
  every UI / settings / management route (/ui, /dashboard, /docs,
  /config, /token/*, /queue control, /history/clear, /tool, /qr,
  /stats, /audit, /export, /debug, /peers, /dropzone, policy install,
  ...). The page points the visitor at the print URLs.
- The PRINT SURFACE stays open per allowed_ips (default `*`): /print,
  /send, /ipp/*, 631 mirror, RAW 9100, /jobs (+cancel / print-now /
  bulk-reprint), /printers, /health, /extension/* (child-PC
  self-update), /connect, /testprint, error reports.
- The hub PC itself (loopback AND its own LAN IP) always passes - the
  owner can never be locked out. A LAN PC opening the share URL gets
  the locked page, not the console.

### NEW - LAN sharing ON auto-enables the IPP printer
- Switching `share_lan` on sets `ipp_printer: true` with it (unless
  the same request set ipp_printer explicitly). The LAN panel header
  gains an independent "IPP: ON/OFF" toggle and the "Network printer
  (IPP)" row gets its own Enable/Disable button; the LAN/mDNS/631
  listeners re-ensure immediately.

### REMOVED - the interactive CLI menu
- `tool.py` no longer has the numbered ASCII menu. Running it opens
  THE ONE UI console in the browser. Every repair subcommand stays:
  start / stop / restart / status / testprint / history / autorun /
  livetest / diagnose / dashboard / service-* / update-check /
  uninstall.
- Start Menu: "AdvPrint Tool.lnk" became "AdvPrint Console.lnk"; the
  portable AdvPrint-Tool.bat opens the console.

### REMOVED - the tray menu is 3 items
- Dashboard / Restart / Exit only (user request: "tray can reduce -
  only need Exit, Dashboard, Restart"). Everything else lives in the
  console.

## v3.2.5 - SIX USER-REPORTED BUGS, ALL FIXED (2026-11-10)

Base: v3.2.4 - every feature unchanged. Six reported defects fixed,
each locked by tests AND verified live in a real browser session.

### 1. Set Default actually sets the OS default (was config-only)
- NEW `POST /printers/set-default` + `os_set_default_printer()`.
- Windows: `LegacyDefaultPrinterMode=1` (per-user opt-out of "let
  Windows manage my default printer", no UAC) + `WScript.Network
  .SetDefaultPrinter` + VERIFY by reading the default back.
- Unix: `lpoptions -d <name>` (per-user CUPS default).
- Hub destination key synced, audit event `printers.set_default`,
  toast shows the verified result.

### 2. Job History: selection survives the 3 s poll + new actions
- `histSel` state re-applied on every render (the old code forced
  `checked = false` - the user's selection vanished on auto-refresh).
- Live "n selected" counter; Reprint selected / Cancel selected /
  Clear selected; per-row Cancel on queued/held/printing rows;
  header select-all. Clear selected NEVER deletes jobs.

### 3. Live Queue: checkboxes like History
- Checkbox column + header select-all (`data-qall`), `queueSel`
  state, Cancel selected + Clear selected + counter, selection
  persists; per-row actions by status unchanged (Cancel / Release /
  Retry / Reprint).

### 4. Per-printer IPP URL verified workable
- `ipp://<ip>:9235/ipp/print/<printer>` resolves raw / URL-encoded /
  slug names case+punctuation-insensitively on GET (landing page) and
  IPP POST (print queue); unknown queue -> 404. Proven live; no code
  change needed - the URL on the printer cards is real.

### 5. Policy install honesty (was "failed: HTTP 200")
- console `api()`: `d.error || d.message || HTTP <status>` - the real
  reason surfaces instead of a blind status line.
- `_ext_reg_add`: reg.exe first, PowerShell `New-ItemProperty`
  fallback when AV blocks reg.exe.
- `/tool policy-install` + `/extension/policy/install` responses carry
  an honest `error` field + truthful per-browser report.
- RELEASE-NOTES-v3.2.5.md documents how to apply and verify the
  policy: one click, chrome://policy verification, manual .reg
  listing, GPO path, managed-PC caveat, Linux JSON policies.

### 6. Start with Windows is honest (tray ON / UI OFF disagreement)
- The console read a config.json key the hub never wrote (always OFF)
  and the switch refused to act ("managed by the service/tray").
- The switch now reads the REAL Startup-file state from `/health` and
  toggles it via `POST /autostart` (writes/removes
  `shell:startup\AdvPrint Pro.lnk` - the same shortcut the tray and
  Task Manager > Startup apps show).
- `POST /autostart` rebuilds the health snapshot immediately so the
  next poll cannot flip the switch back.

### Verification
- `tests/test_v325.py` (19 locks) added; full suite 366 passed,
  1 skipped.
- `scripts/render_v325.py`: live hub + Playwright - all six fixes
  verified end-to-end with screenshots (queue checkboxes + selection
  across a real poll tick, history selection + per-row Cancel + bulk
  cancel, printer card IPP URLs, set-default flip + honest failure,
  policy error field, autostart round-trip + UI switch).

### Files
- dist/: AdvPrint-Pro-Setup-3.2.5.exe, advprint-pro_3.2.5_all.deb,
  AdvPrint-Pro.crx, AdvPrint-Pro-Extension-3.2.5.zip,
  SHA256SUMS-3.2.5.txt (4 artifacts covered - the build script STILL
  had the v3.2.2 bug that dropped the Setup-EXE checksum line; the
  path bug is fixed and a test locks the 4-line result).

## v3.2.4 - THE TOOLBAR POPUP IS BACK (2026-11-10)

Base: v3.2.3 - every fix unchanged. Exactly one change, the one asked
for after the v3.2.3 rollout: the quick extension popup returns.

### 1. The popup is BACK (v3.2.2 had removed it)
- manifest.json carries default_popup again: the toolbar icon opens the
  340px quick popup instead of jumping straight to the console.
- Restored with its full v3.2.1 feature set, adapted to the v3.2.3
  branding decisions:
  - master switches: AdvPrint enabled, Queue mode, Share Receive mode
    (hub share_lan) and Share Send mode (LAN PC route);
  - actions: Print this page / Save as PDF / Print screenshot / Test
    page / Options (the Options button the user asked to keep);
  - live status: hub dot + version, queue state with Pause/Resume,
    pending count, the eight most recent jobs with per-job one-click
    "Print now" for queued/held/failed/dead/scheduled/saved jobs;
  - banners: offline + Retry now (with parked-job flush), default-token
    warning, token-rejected with one-click Fix token (/token/current),
    held-jobs "Print now";
  - the footer is BRANDING ONLY - "100% local - no cloud. By Bit Dream
    IT - Innovative Healthcare Solutions." - the Console/Dashboard/
    Debug/API footer links are gone (they duplicated THE ONE UI);
  - the four dead footer-link listeners are removed from popup.js (the
    elements no longer exist, so the listeners would have thrown);
  - Change-token help now opens the (branding-only) options page, which
    shows its token field exactly when the hub refuses the token;
  - Share-Send-without-URL opens the options page (console) instead of
    the removed options.html#lan-settings anchor.
- background.js: the disabled-state error messages point at the popup
  again ("enable it in the popup (toolbar icon)"); the icon-click
  console fallback stays for builds without a popup.
- i18n.js: every popup string verified present in BOTH languages
  (36 keys, en + bn); header comment updated.

### 2. Options page stays branding-only (v3.2.3 decision unchanged)
- The options page keeps the brand card + footer "100% local - no
  cloud. AdvPrint by Bit Dream IT - Innovative Healthcare Solutions.",
  auto-opens the console, and shows a token field only on 401.

### 3. Version + packaging
- VERSION 3.2.4 across the hub (both copies byte-identical), the
  extension manifest, the NSIS setup (OutFile/VI keys/registry
  DisplayVersion/silent-install hint) and all docs.
- setup.nsi packs popup.html + popup.js again into $INSTDIR\\extension.
- README / START-HERE / CHANGELOG / RELEASE-NOTES / A-to-Z guide
  updated; new tests/test_v324.py locks the popup contract (manifest
  default_popup, popup files present, no dead footer listeners, popup
  i18n keys complete, popup.js <-> background.js message contract).

## v3.2.3 - CLEAN UI, ONE BUTTON + EVERY SWITCH VERIFIED + ALLOWED IPS (2026-11-10)

Base: v3.2.2 - every feature unchanged. Three upgrades requested after
the v3.2.2 rollout, plus one REAL switch bug the live test caught.

### 1. FIXED FOR REAL: the Hub-tab switches never saved (user: "any togol not work")
- Root cause found by clicking every switch against a live hub: the Hub
  panel posts `escpos_codepage` + `thermal_text_engine` with every
  switch save, but those two keys were missing from the hub's accepted
  config-type list - POST /config answered 400 "unknown config key" and
  NONE of the Hub switches persisted (hold offline, instant auto-queue,
  strict header, watermark, reason required, audit, keep files).
- The two keys are now accepted + validated server-side.
- The Hub panel also refreshes from the live config on every 3 s poll
  (it only refreshed when you opened the tab), so inputs can no longer
  carry stale demo values into a save.
- A first switch save can no longer write the static demo paths
  (C:\Users\Admin\Documents\Reports ...) into config.json - file paths
  are only saved when the user actually changed them.
- Verified end-to-end with a browser test: Power, Browser, Hub,
  Settings and DropZone switches are clicked, the POST body is
  captured, /config is re-read server-side, and the page is reloaded -
  every switch keeps its state after reload.

### 2. ONE UI, ONE BUTTON - no control appears twice anymore
- The toolbar now carries ONLY the four real actions: New Job,
  Pause Queue (label flips to Resume), Release ALL, Test Page - plus
  two live status chips (LAN - ON/OFF, IPP - READY/OFF).
- The ten toolbar buttons that duplicated the sidebar (History, LAN
  Sharing, DropZone, Connections, Hub, Rules, Power, Debug, Settings,
  About) are GONE. About/Settings etc. exist exactly once - in the
  sidebar - plus inside the (hidden) menus for keyboard users.
- The address bar lost its five pill buttons (QR codes / Send Portal /
  Connections / DropZone / THE ONE UI); QRs stay in the Network menu
  and the LAN tab.
- The dashboard Quick-actions card (six sidebar duplicates) and the
  dashboard header / printer-card duplicate Test Page + Open Printers
  buttons are removed. The sidebar is the ONLY tab switcher.

### 3. NEW: ALLOWED IPS - decide WHO may reach this hub
- LAN Sharing > Allowed IPs: factory default ["*"] = every device on
  the LAN (exactly as before). The moment you add real entries, ONLY
  those may connect:
  - exact IP: 10.26.94.100
  - CIDR subnet: 10.26.94.0/24
  - simple wildcard: 10.26.*
- Enforcement is total: the ONE UI console, the send portal, the hub
  API, IPP printing on 9235, the 631 standard-port mirror AND the RAW
  9100 port all answer 403 access-denied to anyone else; the RAW port
  closes the connection instantly. The hub PC itself (127.0.0.1) is
  ALWAYS allowed - the owner can never lock themselves out. Denials
  are audited (acl.denied) and the blocked page is branded with the
  usual footer.
- The card shows the mode (ALL LAN vs RESTRICTED - N IPs), the live
  list with one-click remove, Add IP + Allow ALL (*) buttons, and an
  Enter-to-add input. /health now reports allowed_ips + acl_restricted.

### 4. Extension options page = branding only
- The options page shows just the brand card and the footer
  "100% local - no cloud. AdvPrint by Bit Dream IT - Innovative
  Healthcare Solutions." - no Console/Dashboard/Debug buttons (every
  option lives in THE ONE UI). It auto-opens the console when the hub
  answers, or on click; a token field appears only if the hub refuses
  the saved token. The toolbar-icon click keeps opening the console
  directly (no popup).

All v3.2.2 fixes unchanged: both IPP URL styles on 9235 + the 631
mirror, mDNS/AirPrint discovery for Windows/macOS/iOS/Android, working
Power/Browser switches, real menu actions, no popup.

## v3.2.2 - EVERY IPP PATTERN + WORKING SWITCHES + NO POPUP (2026-11-10)

Base: v3.2.1 - every feature unchanged. This release fixes the three
things reported on v3.2.1: the IPP printer URL seemed missing, Android
could not connect in ANY of the documented ways, and none of the UI
switches reacted to clicks. The extension popup is gone.

### 1. The IPP printer answers in EVERY pattern
- ipp://ip:9235/ipp/print and http://ip:9235/ipp/print keep working on
  the hub port (GET = the how-to page with both URLs shown, POST =
  full IPP 1.1/2.0 engine - Print-Job, Create-Job + Send-Document,
  Get-Printer-Attributes, Get-Jobs, Cancel-Job, per-printer queues at
  /ipp/print/<printer>).
- NEW standard-port mirror: the SAME endpoint also answers on the
  standard IPP port - http://ip:631/ipp/print (config
  "ipp_standard_port": 631, 0 = off). Reason: Android's Default Print
  Service / Mopria IGNORES custom ports on manual add and always tries
  port 631 first - that is exactly why Android could not connect to a
  hub that only listened on 9235. Windows needs no admin for port 631;
  on macOS/Linux a refused bind only disables the MIRROR, never the
  hub (logged as [IPP631] in hub.log). The mirror serves ONLY the IPP
  endpoint; every other path redirects to the hub port.
- Setup adds the inbound firewall rule for TCP 631 automatically.

### 2. Discovery now runs by itself (Android / iOS / Windows / macOS)
- mDNS/Bonjour announce (_ipp._tcp + _universal._sub._ipp._tcp, TXT
  with rp=ipp/print, pdl, URF, UUID, usb_MFG/usb_MDL; one extra
  service per local printer) is DECOUPLED from LAN sharing: IPP
  printer mode alone starts discovery.
- IPP printer mode also starts the LAN listener by itself (phones
  cannot print to a loopback-only hub) - turning both switches off
  stops it again.
- Result: the printer appears BY ITSELF in Windows 10/11
  Settings > Printers > Add device, macOS Bonjour list, iOS AirPrint
  picker and Android Default Print Service / Mopria.

### 3. Every switch in THE ONE UI actually works
- v3.2.1 rendered the switches but a click only set a hidden dirty
  flag - the switch did not move and nothing was saved. v3.2.2 ships
  one delegated handler: click = flip + instant save (debounced 400 ms).
  - Power Switches + Browser Behavior -> ext_prefs -> every paired
    browser adopts the change (no save button needed).
  - Hub panel switches -> /config (same patch as the Apply button).
  - Settings panel -> /config; Start-with-Windows and Minimize-to-tray
    stay managed by the service/tray and refuse with a hint.
  - DropZone delete-after-print -> drop_delete, straight to the hub.
  - Rule editor On/Auto toggles flip; saved with the rule form.
- Saves clear their dirty flags so the 3 s poll refreshes again.

### 4. The popup is GONE - the toolbar icon IS the console
- popup.html / popup.js deleted, manifest no longer opens a popup.
- Clicking the toolbar icon opens http://127.0.0.1:9235/ui (the paired
  token is appended automatically) - one UI, not two.
- All "popup" wording in extension messages now points to the Console.

### 5. UI cleanups (more professional, fewer duplicates)
- The two duplicate "Save & push to browsers" buttons are gone (the
  switches save instantly).
- Dashboard quick-actions strip reduced to navigation shortcuts (the
  duplicated REAL test print / Release ALL held / Full self-test live
  in their home tabs).
- DropZone: one Open folder button instead of two.
- All 13 menu items that were demo stubs now fire their REAL actions
  (export CSV, clear finished jobs, copy hub URL, firewall allow, LAN
  test, restart, rotate token, service install, update check, real
  test print, quick-start guide, GitHub) - and any menu choice closes
  the dropdown.
- LAN tab: the full add-printer guide for Windows 10/11, macOS,
  iPhone/iPad (AirPrint) and Android (incl. the 631 fix), live-filled
  ipp:// + http:// URLs with copy buttons, and live status chips for
  AirPrint/mDNS discovery + the standard-port mirror (read from
  /health: ipp_mdns_up + ipp_std).

### Compatibility
- Same token auth (X-AdvPrint-Token), same audit trail, same rules
  mirror, same config keys - 3.2.2 adds "ipp_standard_port" (default
  631) and changes nothing else. Upgrade = replace the files.

---

## v3.2.1 - THE APPROVED UI IS NOW THE PRODUCT (2026-11-09)

Base: v3.2.0 - every feature unchanged. The customer-approved rev-4
All-in-One design (AdvPrint-Pro-AllInOne-UI-Design-v3.1.3-4.html)
replaces the v3.2.0 console face, byte-for-byte:

- console.html = rev-4 markup/CSS untouched (title bar, 9 menus, 218px
  sidebar, 17 tabs, rule editor modal, QR tiles, status bar); the demo
  script was swapped for the production wiring so every value is live
  hub data (3 s poll) and every button talks to the real hub API.
- ONE endpoint: /, /ui and /dashboard serve the SAME page; the
  extension Options opens http://127.0.0.1:9235 directly.
- SELF PC UI (loopback owner) vs CENTER PC UI (LAN, amber banner) in
  the new face.
- Rule editor live: match by URL/content/type, printer from the LIVE
  list, what-to-print, copies, paper, color, duplex, schedule,
  priority, On/Auto, runs; hub rules_mirror keeps all rev-4 fields.
- Extension tab: silent CRX install table for Chrome/Edge/Brave/
  Vivaldi/Chromium/Opera + POST /tool policy-install (HKCU/HKLM);
  Web Store banner explained in-UI.
- The 14 desktop tools exist as one grid in Debug & Tools (no extra
  tools shown); every menu item is wired to the hub API.
- Real QR codes incl. kind=hub; whitelist defaults to * (ALL sites).
- Fixed with the old options UI: duplicate Default-printer entries.
- 301 pytest tests green (test_one_ui_v321.py locks the rev-4 UI).


## v3.2.0 - THE ONE ALL-IN-ONE UI EVERYWHERE (2026-11-09)

Base: v3.1.3 - every previous feature ships unchanged. This release
makes ONE approved IDM window manage EVERYTHING, on EVERY URL, for
EVERY PC - and bumps the whole product to 3.2.0.

### 1. One UI, no separate URLs

- `/` (browser), `/ui` and `/dashboard` all serve the SAME approved
  All-in-One console.html. The classic dashboard stays in the code
  (dashboard_html()) but is no longer the browser answer.
- 17 live panels: Dashboard / Queue / History / Printers / LAN Sharing
  / DropZone / Connections / Hub / Rules / Power Switches / Tools (14)
  / Extension / Debug / Audit / Logs / Settings / About.
- 9 working menus, glossy toolbar, address bar with live hub dot +
  token badge, 218px sidebar tree, real QR codes (hub /qr endpoint),
  QR enlarge modal, keyboard shortcuts, toasts on every action.

### 2. SELF PC vs CENTER PC view (who opened the page decides)

- The hub injects boot JSON into the page: the owner on 127.0.0.1 gets
  the SELF PC UI (full control), a LAN PC opening the share URL gets
  the CENTER PC UI (amber banner "you are viewing the CENTER printing
  PC <host>" - live queue/jobs/history/rules/IPP + test print; the 14
  system tools stay on the center PC itself).
- `?view=self|center` forces a view (previews / screenshots).

### 3. Tools (14) - the desktop tool menu inside the UI

- New POST /tool API (loopback + token only) exposes tool.py's whole
  menu: [1] start [2] stop [3] status [4] test page [5] service install
  [6] service remove [7] autostart toggle [8] GitHub update check
  [9] recent jobs [10] uninstall [11] LIVE TEST A-to-Z [12] open
  dashboard [13] diagnose & fix [14] restart - nothing extra, nothing
  missing. The console Tools panel renders exactly these 14 rows.

### 4. Central rule manager (hub <-> extension two-way sync)

- New config keys rules_mirror / ext_api_sites / ext_sync_at; POST
  /config validates rule dicts (id, name, URL/address filter pattern,
  match by URL or page content, what to print, printer, copies, paper,
  on/auto, runs).
- The console Rules panel is a full editor: New / Edit / Duplicate /
  Delete, URL filter with quick-fill patterns, match by URL type or
  page content (ZPL / text / PDF / image / HTML), printer picker,
  copies, paper, on-auto toggle, runs counter.
- The extension pushes its rules (with live runs from ruleStats) to
  the hub and adopts hub rules on a 5-min alarm ONLY when the local
  rules are unchanged - local edits always win.

### 5. Website whitelist defaults to * (ALL domains)

- extension DEFAULTS.apiSites = ["*"]: every website may print out of
  the box (window.advprint / printPdfLink). Restrict in Options >
  Website API permission; the live list is mirrored to the ONE UI
  (Rules + Extension panels). Old installs without a list migrate to
  ["*"].

### 6. Extension options = same theme, same console

- Options > Console tab shows the complete 17-panel ONE UI in an
  iframe (fallback + retry kept). Version chips bumped to v3.2.0.

### 7. Small

- /health host, LAN IP, port and version are injected into the page
  (boot JSON) - title bar shows PC name + view.
- Silent-install story per browser (Chrome / Edge / Brave / Chromium /
  Vivaldi ExtensionInstallForcelist paths) in the Extension panel.
- tests/test_one_ui_v320.py - 10 new tests (290 total, all green).

## v3.1.3 - THE ONE UI SKIN (2026-11-09)

Base: v3.1.2 - every previous feature ships unchanged, zero behavior
change, no API change. This release makes the installed product LOOK
like the approved UI designs (v3.1.2 shipped the same functionality
behind a plain utility skin).

### 1. Hub console (/ui) = approved Design 1, pixel for pixel

- Real window chrome: blue gradient title bar (AP logo, live hub
  version + PC name from the new /health "host" key), menu bar,
  glossy SVG toolbar (New Job / Pause-Resume / Clear / Printers /
  IPP Queue / Refresh / Extension / Settings / Audit / Dashboard),
  address bar with live hub dot + token badge, 218px category tree
  with count badges, segmented status bar.
- IDM components everywhere: 4 KPI stat cards, striped progress
  bars, chip status badges, dark #0d1731 log terminal, fchip job
  filters, live settings switches in a 2-column form grid.
- Same live API wiring as before (health/stats/queue/printers/
  jobs/audit/config/debug), same auth, same actions.

### 2. Extension options = approved Design 2, all 10 tabs

- The same IDM window chrome around the existing 10 tabs: sidebar
  category tree (Overview / Automation / Settings / System) with
  live red badges (queue + debug), toolbar buttons that DO the real
  actions (Save Settings / Test Page / Connect Hub / New Rule /
  Reprint / Pause Queue / Self-Test / Hub Config / Console / About),
  address bar with the live hub status pill, status bar mirroring
  the active tab + hub state.
- Every input id, save button and settings flow untouched -
  options.js drives the exact same ids as v3.1.2.

### 3. Small

- /health now reports "host" (PC name) - shown in the console title
  bar, matching the mockup ("AI-Lab-PC").
- Window close button in the options title bar closes the tab.

## v3.1.2 - PREMIUM GRAPHICAL WINDOW + CENTER MODE (2026-11-09)

Base: v3.0.9 - every previous feature ships unchanged.

### 1. THE ONE UI - console.html served by the hub at /ui

A full **Windows-IDM style console** (blue gradient title bar, glossy
toolbar, category sidebar, live status bar) served by the hub at
`http://127.0.0.1:9235/ui?token=...`:

- 8 tabs: **Dashboard / Printers / Jobs / Audit / IPP Printer /
  Extension / Settings / Logs**, live 3 s polling.
- Actions: queue pause/resume/clear, job print-now / retry / cancel,
  set default printer, test page, copy every per-printer IPP queue
  URL, export audit CSV, live settings switches (LAN sharing,
  per-printer IPP, mDNS, queue mode, hold offline, instant fallback,
  debug mode).
- Same auth as the dashboard (`?token=`, header, loopback redirect);
  falls back to a readable page when `console.html` is missing.

### 2. gui_app v2 - the native window wraps THE ONE UI

`gui_app.py` (new) hosts `/ui` through a **backend ladder**:
`pywebview (WebView2/WebKit) -> Qt WebEngine -> GTK WebKit ->
Chrome/Edge --app window -> default browser`. The 241 MB PySide6
bundle is **gone** - the installer is back to ~11 MB. The hub is
auto-started when the window opens. New `START-CONSOLE.vbs` launcher
+ tray menu item **Console (THE ONE UI)**.

### 3. CENTER MODE - one center PC, many child PCs

A **child PC installs only the extension** (no tool) and prints
through the Center PC's hub:

- Connections -> **Center PC / child PC mode**: `auto` (local tool
  when it answers, else Center PC - default) / `local` / `center`,
  plus Center PC URL + token. The local-hub probe is cached 60 s.
- The popup gained a **Console** button (opens `/ui` of the ACTIVE
  hub) and the options page gained the **Console** tab (embeds `/ui`
  with an offline fallback card).
- Together with v3.0.9 per-printer IPP queues
  (`ipp://center-ip:9235/ipp/print/<printer>` + mDNS) a whole LAN
  prints through ONE center PC - extension and/or IPP, no client
  tool needed.

### 4. Build everything from source

`scripts/build-all.sh` + repo-relative `installer/setup.nsi` +
DEB templates under `installer/deb/`: the Setup EXE, the DEB, the
signed CRX (repo key in `extension-signing/`) and the extension zip
are built from this tree alone - **no prebuilt binaries needed**.
See `docs/BUILD-FROM-SOURCE.md`.

---

## v3.0.9 - BUG FIX + PER-PRINTER IPP QUEUES (2026-11-09)

Two changes only - everything from v3.0.8 ships unchanged.

### 1. FIXED: printer names duplicated in the extension Default-printer dropdown

The dropdown showed `"AdvPrint Pro @ AI-LabAdvPrint Pro @ AI-Lab"`,
`"OneNote (Desktop)OneNote (Desktop)"`, `"Microsoft Print to PDFMicrosoft
Print to PDF"`, `"HP Laser 103 107 108HP Laser 103 107 108"` - every name
twice. Root cause: `extension/options.js` built the option label as
`p.name + (ternary..., p.name)` - one closing paren was missing, so the
`, p.name` inside the parens parsed as the **comma operator**: the
decorated label was computed and silently discarded, and the expression
evaluated to `p.name + p.name`. Fixed by closing the paren; names render
once again with the `[status]` / `(OS default)` decorations. A regression
test (`tests/test_printer_label.py`) replays the exact expression.

### 2. NEW: per-printer IPP queues - the hub as central IPP middleware

Every LOCAL printer now also gets its own queue on the hub:

    ipp://<lan-ip>:9235/ipp/print/<printer>

- One center PC serves the whole LAN: child PCs, phones and tablets add
  ONE printer of the center PC directly - **no AdvPrint tool needed on
  the client** (the extension or plain IPP is enough).
- Queue names accept the raw Windows printer name (URL-encoded) or a
  slug form (`hp-laser-103-107-108`); matching is case-insensitive and
  ignores spaces/punctuation.
- mDNS/Bonjour announces **one `_ipp._tcp` service PER printer** (plus
  the central queue), so Windows 10/11, macOS, iPhone AirPrint and
  Android Mopria list every printer of the center PC by itself.
- `GET /printers` answers `ipp_queue` + `ipp_path` per printer and
  `ipp_central_url` for the classic shared queue.
- `GET /ipp/print/<printer>` serves a per-queue landing page (URL,
  live status, add-printer steps for Windows / CUPS).
- Unknown queue names get a clean `404` + `ipp.queue.reject` audit
  row; known queues are audited with their real printer name.
- The IPP job is enqueued with its queue's printer - pause / queue
  mode / history / reprint all work per printer like every other job.

---

## v3.0.8 - PROFESSIONAL IPP PRINTER (WINDOWS 10/11 / MACOS / IOS / ANDROID) (2026-11-08)

User report: "http://192.168.1.7:9235/ipp/print - this IPP printer mode
not work ... Windows couldn't connect to the printer ... update and fix
IPP mode, make it more professional for connecting mobile or any OS."

Root cause (three protocol defects in the v2.9 engine):
1. Wrong RFC 8010 value tags/types: printer-state + job-state encoded
   as ASCII text inside a charset/uri tag, printer-is-accepting-jobs
   inside an enum tag, queued-job-count inside a boolean tag,
   copies-supported inside a boolean tag, printer-name inside a text
   tag. Strict parsers (the Microsoft IPP Class Driver every Windows
   10/11 "Add a printer -> IPP Device" install runs) reject the whole
   response on the first mistyped attribute -> "Windows couldn't
   connect to the printer".
2. Missing RFC 8011-required printer description attributes:
   printer-uri-supported, uri-authentication-supported,
   operations-supported, charset-configured, natural-language-
   configured, document-format-default, pdl-override-supported,
   printer-up-time, printer-current-time (+ job template defaults).
3. Missing operations: no Create-Job + Send-Document (how macOS CUPS,
   iOS PrintKit and Android Mopria submit jobs), no Get-Jobs,
   Get-Job-Attributes, Cancel-Job, Print-URI; no chunked request-body
   support for phone IPP stacks.

Fixes / additions in the hub (both tool/unix/hub and
tool/windows/portable/hub stay byte-identical):
- IPP wire layer rebuilt with byte-exact encodings verified against
  CUPS cups/ipp.h; typed helpers _ipp_int/_ipp_enum/_ipp_bool/
  _ipp_range/_ipp_date; additional values repeat the primary tag.
- Get-Printer-Attributes answers the full RFC 8011 section 4.2.5.2
  required set + job template defaults (media, color, sides,
  finishings, copies, compression, multiple-document support,
  which-jobs, job-creation-attributes), printer-uri-supported carries
  BOTH http:// (Windows) and ipp:// (macOS/iOS/CUPS) forms,
  uri-authentication-supported matches the URI count, stable
  printer-uuid, printer-current-time (11-byte RFC 2579 DateAndTime).
- New operations: Print-URI (SSRF-guarded), Validate-Job (no phantom
  job), Create-Job + Send-Document multi-document sessions (ids from
  1000000, 5-minute abandon timeout), Cancel-Job (session + db jobs,
  RFC job-id-required -> bad-request), Get-Job-Attributes,
  Get-Jobs (which-jobs completed/not-completed + my-jobs).
- read_raw_body decodes Transfer-Encoding: chunked; the IPP POST
  route turns body errors into a clean HTTP 400.
- NEW mDNS/DNS-SD announcer (pure stdlib RFC 6762/6763 subset):
  announces _ipp._tcp + _universal subtype + A record on UDP 5353
  while LAN sharing is on; TXT carries rp=ipp/print, pdl, URF=V1.4,
  UUID; answers unicast+multicast queries, re-announces, says
  goodbye on toggle; config key "ipp_mdns" (default true) - this is
  why the printer now appears BY ITSELF in Windows 10/11, macOS,
  iPhone AirPrint and Android print dialogs. (Smoke test caught and
  fixed a DNS header layout bug during development.)
- The IPP info page is now a per-OS add-printer cheat sheet.

Tests: tests/test_ipp.py adds 16 protocol-conformance tests (a strict
wire linter validates every attribute tag/type; Windows-style,
macOS-style and phone-style request flows; chunked upload; error
paths). Suite: 259 passed + 1 skipped. A live-boot smoke test
(scripts/live_ipp_smoke.py) re-verifies the exact Windows flow.

Installer: setup.nsi adds the UDP 5353 mDNS firewall rule (discovery
is useless if the firewall silently drops the announcements).

## v3.0.7 - SELF-HOST EXTENSION AUTO-INSTALL (FORCELIST + CRX + UPDATES.XML) (2026-11-06)

User request: "Self-Host Using 'Extension Install Force-list' (For
Schools/Workplaces) ... host the packed .crx file and a small XML
manifest file on your own free web server ... is it possible when
tool exe install it auto install browser also, so only download exe
or deb auto install extension so it more easy and extension to .crx
for extension every time update version."

- **Stable signing key** (extension-signing/advprint-printer.pem):
  extension ID likldbkamojokkfdlcjibiljpgbbnohc is now PERMANENT -
  derived from the key, same ID on every future release, which is
  the precondition for silent updates.
- **tool/crx3.py**: pure-Python CRX3 packer/reader shipped in the
  tree (format verified byte-for-byte against Chrome's own
  --pack-extension output for the same key).
- **Hub serves the extension**: open GET /extension/updates.xml
  (gupdate 2.0 XML, codebase built from the request Host so the
  port is always right), GET /extension/AdvPrint-Pro.crx with the
  REQUIRED Content-Type application/x-chrome-extension (missing it
  = policy install silently fails per Chromium), GET /extension/info
  (JSON: ID, version, policy value) and GET /extension (landing
  page). The package is re-parsed on file change, so swapping in a
  newer .crx updates every Chrome without touching the hub.
- **/health gains "extension": {served, id, version}**.
- **Policy endpoints** (token-gated): GET /extension/policy/status,
  POST /extension/policy/install (HKCU per-user write with
  next-free-index + our-ID replace, recorded for clean removal),
  POST /extension/policy/remove (deletes exactly OUR entries).
- **Dashboard card** 'Browser extension - silent install': ID +
  served version, check/write/remove buttons, updates.xml URL
  copy, honest domain-requirement note.
- **NSIS Setup**: new section writes the HKLM forcelist for
  Chrome/Edge/Brave/Chromium/Vivaldi (append-safe EnumRegValue
  loop, slot recorded under Software\AdvPrintPro, uninstaller
  removes exactly ours) and ships AdvPrint-Pro.crx into the hub
  folder. install-windows.bat writes the HKCU twin.
- **deb**: ships /opt/advprint/hub/extension/AdvPrint-Pro.crx;
  postinst writes /etc/{opt/chrome,chromium,opt/edge,brave}/
  policies/managed/advprint-pro.json, prerm removes them (removing
  the policy auto-uninstalls the extension on next Chrome start).
  install-unix.sh/uninstall-unix.sh do the same for tarball users.
- **Enterprise-Deploy-Kit**: AdvPrint-Pro.crx + updates.xml +
  forcelist .reg templates + Linux policy JSON + DEPLOY-GUIDE for
  hosting on your own server (schools/workplaces scenario).
- **Extension itself unchanged** - v3.0.6 content rules carry over;
  only the manifest version moved to 3.0.7.

## v3.0.7 - SELF-HOST EXTENSION AUTO-INSTALL (FORCELIST + CRX + UPDATES.XML) (2026-11-06)

User request: "Self-Host Using 'Extension Install Force-list' (For
Schools/Workplaces) ... host the packed .crx file and a small XML
manifest file on your own free web server ... is it possible when
tool exe install it auto install browser also, so only download exe
or deb auto install extension so it more easy and extension to .crx
for extension every time update version."

- **Stable signing key** (extension-signing/advprint-printer.pem):
  extension ID likldbkamojokkfdlcjibiljpgbbnohc is now PERMANENT -
  derived from the key, same ID on every future release, which is
  the precondition for silent updates.
- **tool/crx3.py**: pure-Python CRX3 packer/reader shipped in the
  tree (format verified byte-for-byte against Chrome's own
  --pack-extension output for the same key).
- **Hub serves the extension**: open GET /extension/updates.xml
  (gupdate 2.0 XML, codebase built from the request Host so the
  port is always right), GET /extension/AdvPrint-Pro.crx with the
  REQUIRED Content-Type application/x-chrome-extension (missing it
  = policy install silently fails per Chromium), GET /extension/info
  (JSON: ID, version, policy value) and GET /extension (landing
  page). The package is re-parsed on file change, so swapping in a
  newer .crx updates every Chrome without touching the hub.
- **/health gains "extension": {served, id, version}**.
- **Policy endpoints** (token-gated): GET /extension/policy/status,
  POST /extension/policy/install (HKCU per-user write with
  next-free-index + our-ID replace, recorded for clean removal),
  POST /extension/policy/remove (deletes exactly OUR entries).
- **Dashboard card** 'Browser extension - silent install': ID +
  served version, check/write/remove buttons, updates.xml URL
  copy, honest domain-requirement note.
- **NSIS Setup**: new section writes the HKLM forcelist for
  Chrome/Edge/Brave/Chromium/Vivaldi (append-safe EnumRegValue
  loop, slot recorded under Software\AdvPrintPro, uninstaller
  removes exactly ours) and ships AdvPrint-Pro.crx into the hub
  folder. install-windows.bat writes the HKCU twin.
- **deb**: ships /opt/advprint/hub/extension/AdvPrint-Pro.crx;
  postinst writes /etc/{opt/chrome,chromium,opt/edge,brave}/
  policies/managed/advprint-pro.json, prerm removes them (removing
  the policy auto-uninstalls the extension on next Chrome start).
  install-unix.sh/uninstall-unix.sh do the same for tarball users.
- **Enterprise-Deploy-Kit**: AdvPrint-Pro.crx + updates.xml +
  forcelist .reg templates + Linux policy JSON + DEPLOY-GUIDE for
  hosting on your own server (schools/workplaces scenario).
- **Extension itself unchanged** - v3.0.6 content rules carry over;
  only the manifest version moved to 3.0.7.

## v3.0.6 - RULES MATCH BY CONTENT (ZPL / TEXT / PDF / IMAGE) + OPTIONS REORGANIZED (2026-11-06)

User request: "how it detect which printer is for zpl in this
logic. similarly other rule current design not rule manage like
this. currently it only url base controller/managed. i need this
zpl, text, pdf, image, etc ... Auto-print rules no need popup,
section it shift to setting power switch setting option. updated
setting options.html also all option same but rename easy understud
name /and it details. in setting tab it has many option it also
separate, more tab section and human readable naming." Extension-
only change; the hub is untouched. Nothing removed: old URL rules
keep working, the new rule fields (match/kind) default to the old
behavior, and every option survived the tab split (old hash links
#settings/#api/#lan-settings keep working).

- **Content rules** (rule.match "content" + rule.kind):
  matchRule() gains a kind parameter; isContentRule() treats a
  rule with match=content (or kind without pattern) as a content
  rule; a content rule may still carry a URL filter (both must
  match). Kinds: zpl (^XA...^XZ signature, loose ^-command
  fallback), text (text/plain), pdf (contentType or .pdf URL),
  image (contentType image/* or image URL), html (everything
  else).
- **detectTabKind(tab)**: ONE probe of the already-open tab
  (document.contentType + text sample: selection -> pre/textarea
  -> body, first 4000 chars) classifies the page. Zero network
  traffic, no page JavaScript. Used by the auto path (second
  matching pass after URL rules), the manual path (Print page
  button / reprint box) and gated by hasContentRules() so pure
  URL users pay nothing.
- **ruleActionFor(rule, kind)**: content rules run the pipeline
  that fits the detected kind (zpl->ZPL stream, text->ESC-POS,
  pdf->PDF, image->image, html->page render); the rule's Action is
  honored when compatible, so a wrong dropdown choice can never
  send garbage to the printer.
- **printTabImage()**: image jobs download the picture with login
  cookies and hand it to the hub as image_base64 (screenshot
  fallback via captureVisibleTab); per-rule copies ride along.
- **Rules power switch in Options only**: the popup switch row was
  removed (one less setting in the popup); the SAME rulesPaused
  setting is now a real toggle on the Rule Manager bar
  (#rulesPower) and in General > Power switches (#rulesEnabled),
  always in sync, replacing the old Pause-all button.
- **Options split into 9 tabs**: Queue, History, Rules, General
  (power switches + browser behavior), Printing (default printer
  + default print options), Connections (Self PC, LAN PC, LAN
  sharing tools, Website API), Hub (hub-side settings), Debug,
  About. Every option renamed in plain English with its full
  description; LAN tab merged into Connections; pickDefaultTab
  maps old hashes.
- **Rules table**: new Match-by and Page-content columns (URL
  rules gray the content dropdown out; content rules treat the
  URL as an optional filter), Copy carries the new fields, +
  Action: Image for URL rules.
- **Simulators**: testRuleUrl now fetches the URL once with login
  cookies and reports the detected kind + content type (falls
  back to URL-only matching when the fetch fails); new
  testRuleText classifies pasted label/receipt text and names the
  matching content rule. Neither prints anything.
- **maybeCloseTab(force)**: content-rule hits can close the tab
  (closeAfterPrint) even though the URL-only re-match cannot see
  a kind-only rule.
- Version strings bumped to 3.0.6 everywhere (hub, dashboard
  badge, extension manifest/popup/About, Setup exe
  VIProductVersion 3.0.6.0, deb control, docs).

## v3.0.5 - RULE MANAGER: THE HIDDEN LAB, NOW MANAGED & CONTROLLED (2026-11-06)

User request: "this work hiddenly. so this option or rule need
section to managed also controlled - update this feature - the
hidden Multi-printer lab rule also be controlled/managed through
extension setting section so that this tool be more useful."
Extension-only change; the hub is untouched. Nothing removed, no
settings migration (new settings: rulesPaused, ruleStats, ruleLog,
plus stable rule ids).

- **Dedicated Rules tab** (#panel-rules + a Rules tab button): the
  whole rules table moved out of Settings into its own control
  center, next to a manager status bar (state dot, 'N of M armed',
  log count), Save rules, Pause all rules, the URL simulator, the
  printer chips, the reprint box, the lab card and the NEW activity
  log table. Settings keeps a pointer card with 'Open the Rule
  Manager'.
- **Pause all rules** (cfg.rulesPaused): one switch stops every
  hidden auto-print; shouldAutoPrint() returns null while paused.
  Manual prints are NOT affected. The popup Power section carries
  the same switch with a live 'N rules armed / PAUSED' sub-line.
- **URL simulator**: testRuleUrl matches the URL against the saved
  rules (first-match-wins) and reports rule #, pattern, type,
  printer, action, copies/paper - plus warnings for OFF rules,
  Auto off, and the paused state. Nothing is printed, the dedupe
  is not fed.
- **Per-rule run counters + activity log** (cfg rule ids, storage
  ruleStats/ruleLog): auto AND manual rule prints are recorded
  (runs, last time, status; log capped at 100, newest first),
  shown under each rule row ('12 runs - last 14:02') and in the
  log table (badge shows action + auto/manual, FAILED rows show
  the error). Bookkeeping can never break a print job.
- Version strings bumped to 3.0.5 everywhere (hub, dashboard
  badge, extension manifest/popup/Options/About, Setup exe
  VIProductVersion 3.0.5.0, deb control, docs).

## v3.0.4 - MULTI-PRINTER RULES MADE EASY (2026-11-06)

User request: "the printer dropdown should also show all set up
printers so I can select different ones - then the existing rules
manage multiple printers easily." Extension-only change; the hub is
untouched. Nothing removed, no settings migration.

- **'Printers on this PC' chip strip** in the rules section
  (#printerChips under the table): loaded from GET /printers like
  the dropdowns - every printer (+ groups) with live status, the OS
  default marked; each chip has a '+ rule' button that appends a
  rule row with that printer preselected. Shows a connect hint when
  the hub is not reachable.
- **Copy button on every rule row** (next to Delete): duplicates the
  row with all current values (pattern, type, title, printer,
  action, copies, paper, On, Auto) right below it.
- **'Contains' pattern type**: patternToRegex escapes the text and
  matches case-insensitively ANYWHERE in the URL - the no-syntax
  option for lab staff (Glob/Regex unchanged, first-match-wins
  order unchanged).
- Printer dropdown + chips carry hint titles ('pick a DIFFERENT
  printer per rule...').
- Version strings bumped to 3.0.4 everywhere (hub, dashboard badge,
  extension manifest/popup/Options/About, Setup exe
  VIProductVersion 3.0.4.0, deb control, docs).

## v3.0.3 - RULES PRINT LABELS (ZPL / ESC-POS) + PER-RULE COPIES & PAPER (2026-11-05)

Extension-only feature release - the hub API was already ready
(text + lang=zpl/escpos, copies, paper_size, per-job printer).
Nothing removed, no settings migration; old rules keep working
unchanged (new fields default to blank).

- **Rule Action 'ZPL label (text on page)' and 'ESC-POS receipt
  (text on page)'.** On auto-open (Auto ticked) or manual Print
  page, the extension extracts the page text (selection ->
  <pre>/textarea -> body innerText) and posts {text, lang, printer}
  to /print. ZPL streams byte-for-byte to the rule printer; ESC/POS
  is built by the hub (auto cut). Guard: ZPL rules refuse text with
  no ^ commands (clear error instead of wasted labels). Works for
  the auto path, the popup/dashboard Print page button, and the
  Reprint a PDF link box (printer from resolvePrinter, extras from
  the matching rule).
- **Per-rule Copies + Paper columns.** Copies 1-999 (default hub
  behaviour when blank); Paper A4/A5/A3/Letter/Legal/Tabloid sent
  as paper_size for PDF/page jobs (labels carry their own media -
  ignored for ZPL/ESC-POS). Rule values beat the global Default
  print options (they are set before applyPrintDefaults fills
  blanks).
- **Multi-printer lab card** under the rules table + expanded
  docs/MULTI-PRINTER.md recipes (PDF reports -> laser A4/A5,
  ZPL label pages -> Zebra, receipt text -> thermal - same hub,
  same PC, same time).
- Version strings bumped to 3.0.3 everywhere (hub, dashboard
  badge, extension manifest/popup/Options/About, Setup exe
  VIProductVersion 3.0.3.0, deb control, docs).

## v3.0.2 - POPUP HOOK SWITCH REMOVED + MULTI-PRINTER LAB GUIDE (2026-11-05)

Two changes on top of v3.0.1 - no settings migration, no removed
functionality.

- **Popup window.print() hook switch removed.** Options > Power
  switches > Intercept window.print() is now the ONE switch in ONE
  place (the popup duplicate is gone; the hookPrint setting and the
  Options switch are unchanged). The popup Power section keeps the
  master switch + Queue mode; i18n popHook* keys removed.
- **Multi-printer handling documented end to end**
  (docs/MULTI-PRINTER.md, new; Full Guide section 6.6): one PC,
  A4/A5 PDF reports on the laser AND ZPL labels on the Zebra at the
  same time. Grounded in the real routing code: per-job printer
  name wins (rule / dropdown / page API / API field / profile);
  payload sniffing picks the pipeline (PDF engine, image wrap, ZPL
  + ESC/POS + PostScript + PCL raw passthrough); printer_groups
  fail over to the first healthy member; dest_mode covers unnamed
  jobs; hold/probe behaviour when the target is unreachable.
- Version strings bumped to 3.0.2 everywhere (hub, dashboard
  badge, extension manifest/popup/Options/About, Setup exe
  VIProductVersion 3.0.2.0, deb control, docs). New tests: the
  popup must NOT contain the hook switch; MULTI-PRINTER.md must
  ship. 215 tests pass.

## v3.0.1 - TRAY MENU CLICK FIX + HOOK SWITCH INTO POWER (2026-11-05)

Two fixes on top of v3.0.0 - nothing removed, no settings migration.

- **Tray menu click->action fix (the 'text and click not the same'
  bug, root cause found).** The self-drawn menu's WM_LBUTTONUP did
  `self.items[idx]` with the selectable-row ORDINAL from `_hit()`,
  but `self.items` also holds ("sep",) entries - so every item after
  the first separator was shifted by one: 'Pause queue' did nothing
  (it hit the separator), 'Start at Windows logon' paused the queue,
  'Restart hub' toggled autostart, 'Allow LAN in firewall'
  RESTARTED the hub, 'Exit' opened the firewall UAC prompt. Fixed
  with `_pos_of()` (ordinal -> real items position); regression
  test simulates click bands over the real menu layout and checks
  the command of every row.
- **Intercept window.print() moved into Options > Power switches**
  (was mid-page in Behavior). Same `hookPrint` key as the popup
  toggle - both switches stay in sync automatically.
- Version strings bumped to 3.0.1 everywhere (hub, dashboard badge,
  extension manifest/popup/Options/About, Setup exe
  VIProductVersion 3.0.1.0, deb control, docs). 213 tests pass.

## v3.0.0 - RENUMBERED RELEASE (2026-11-05)

The v2.9.1 packages were already distributed; shipping different
content under the same 2.9.1 number would collide with installed
copies (same version, different bytes). This release therefore ships
the IDENTICAL v2.9.1 feature set - network printer mode, print
destination routing, responsive dashboard tables, the 27-finding
security hardening and the full documentation - under the clean new
number 3.0.0. No feature was added or removed; every surface (hub
VERSION/VERSION_NAME, dashboard badge, extension manifest/popup/
Options/About, Setup exe VIProductVersion, deb control, docs) says
3.0.0. Installs straight over 2.8.2 / 2.9.0 / 2.9.1; settings and
history are kept. 212 tests pass.

## v2.9.1 - RESPONSIVE TABLES + SECURITY HARDENING (audit pass) + FULL DOCS (2026-11-05)

The responsive-table fix plus a complete security/reliability hardening
pass - all 27 confirmed findings of an independent code audit are fixed
(HIGH job-collision / temp-file / rebinding / CORS-IPP / SSRF issues,
MEDIUM print-integrity and network issues, the LOW batch and the
performance items) - plus a full documentation refresh and clean
version numbering (one version everywhere: hub, extension, setup, deb,
docs). 23 regression tests added; 212 tests pass.

- **Job payload collisions (audit H1, fix).** Job files get a random
  suffix + exclusive create; the duplicate check runs BEFORE the file
  is saved and is lock-serialized - a same-second double submission
  can no longer overwrite the original job's payload or print twice.
- **Headless render isolation (audit H2/P4, fix).** Every page render
  gets its own temp dir + correct file: URLs; renders are capped at 2
  concurrent and a timeout kills the whole browser process tree.
- **Host-header allowlist (audit H5, fix).** Foreign Host headers
  (DNS rebinding) get 421; the hub only answers to its own names.
- **IPP browser-Origin block + scoped ACAPN (audit H6, fix).** The raw
  IPP endpoint refuses web-page requests; the Private-Network CORS
  answer is only sent to allowed origins.
- **SSRF guards everywhere (audit H4/H7, fix).** page_url runs the
  pdf_url guard (file:// + internal hosts -> 400); pdf_url re-checks
  every redirect hop.
- **Slowloris + big-body defence (audit M1, fix).** 30 s socket
  timeout; >1 MB unauthenticated bodies are refused before reading.
- **Token out of the logs (audit M2/L8, fix).** Startup URL masked,
  no plain token on first start, /diagnostics log tail redacted.
- **Print-integrity fixes (audit M3/M4/M5/M7, fix).** Cancel stops the
  group fallback (and is no longer overwritten by a finished print);
  instant jobs resolve printer groups; peer forwarding only on real
  offline/error; RAW 9100 rejects oversized payloads, caps
  connections at 8 and ENQUEUES printer-language passthrough (history
  row + cancel/reprint + destination routing); RAW jobs and printer
  timeouts no longer auto-retry into duplicate prints.
- **Atomic /config apply (audit M6, fix).** Validate-then-apply in one
  shot; peer_hubs entries stay real objects; printer_groups validated.
- **Extension Website API allowlist (audit H3, fix).** Options >
  Website API - empty list = page API OFF; upgraded installs are
  migrated from their auto-print rules (htncr.org keeps working).
- **Page-print quality (audit M8, fix).** Scripts stripped + <base
  href> injected for "Print this page" - styles/images resolve again.
- **Performance (audit P1/P2/P3, fix).** Worker wake-event + SQLite
  WAL/synchronous=NORMAL; PDFs upload raw (no base64 detour); the
  auto-print path reads document.contentType instead of double-
  downloading; /jobs + /audit limits clamped.
- **LOW batch (audit L1-L7, fix).** Bengali filenames keep combining
  marks; Sumatra paper= fallback + print-to-default; Content-
  Disposition sanitized (RFC 5987 for Unicode); auth-state lock; the
  stale 2.6.2 extension version fallback updated.
- **Responsive dashboard tables (fix).** Every dashboard card table
  (LAN sharing, Debug, Printers, Queue, Job history, Audit trail and
  the new **Print destination** card) used `overflow-x:auto` with
  `white-space:nowrap` cells, so on a narrow window the right-hand
  columns/buttons disappeared into a horizontal scroll INSIDE the card
  and were invisible on load. Cells now **wrap**: long job titles and
  paths break (`overflow-wrap:anywhere`), status chips stay on one
  line, action buttons flow onto the next line - **every column,
  button and option is visible the moment the page loads**, no inner
  scrolling. On phones the cards go 2-up, controls shrink, and the
  Print destination IP / Port / Proto fields stack cleanly (flex wrap;
  the span now toggles display:flex instead of display:inline).
  Pure CSS/JS - no settings change, no data migration; hard-refresh
  the dashboard (Ctrl+F5) after updating.
- **Full documentation refresh.** The Full Guide (HTML + PDF, 14
  chapters) covers the whole v2.9.x feature set end to end: the
  network printer mode (IPP `/ipp/print` + JetDirect RAW 9100), the
  **Print destination** card (default / selected / IP printer + Test),
  the phone "Auth fail" fix, `POST /ip-printer/test`, the new
  `/health` destination fields, the settings reference rows for
  `dest_mode` / `ip_printer_host` / `ip_printer_port` /
  `ip_printer_proto` / `ipp_printer` / `raw_printer_port`, and three
  new troubleshooting rows (phone auth fail, IP-printer held jobs,
  dashboard cut-off). Release notes v2.9.1 ship separately.
- **Version hygiene.** This tree was briefly labelled 2.9.0 twice
  (the original network-printer build and the follow-up work); to end
  the confusion the follow-up ships as **2.9.1**. Hub VERSION,
  dashboard/portal badges, extension manifest + popup + Options +
  About (single manifest source), Setup exe (NSIS
  VIProductVersion/DisplayVersion/filenames), deb package, VERSION.txt,
  START-HERE.txt, README, CHANGELOG and docs all say 2.9.1 now. The
  v2.9.0 entry below still documents the network-printer features;
  2.9.1 = those features + the responsive-table fix + docs.

## v2.9.0 - NETWORK PRINTER MODE + PHONE AUTH FIX + SMOOTH TRAY (2026-11-04)

Three things in one release: the hub becomes a real IP-printable network
printer ("Windows add device" style), the phone "Auth fail" on the Send
portal is fixed, and the tray menu stops lagging.

- **Network printer mode (new).** Other devices can now add this PC like
  a physical IP printer - two ways, both new:
  - **IPP at `/ipp/print`** (`http://<lan-ip>:9235/ipp/print`, same port
    as the hub - no extra firewall rule). Windows 10/11: Add printer >
    "Select a shared printer by name" > paste the URL - it installs with
    the built-in Microsoft IPP Class Driver. Phones: any print service
    that accepts a manual IPP address. Opening the URL in a browser
    shows a short how-to page (no token needed for IPP - it is its own
    protocol, like a physical network printer).
  - **JetDirect RAW listener on TCP 9100** (config `raw_printer_port`,
    0 = off). Windows: Add printer > "Add a printer using TCP/IP
    address" > this PC's IP + port 9100 + device type "Generic Network
    Card" > pick your real printer's driver. Windows renders ANY file
    (Word, Excel, photos, web) with that driver and streams the
    print-ready bytes here. The listener binds the LAN IP (never
    0.0.0.0), follows `share_lan`, rebinds on DHCP changes, and stops
    with LAN sharing.
  - **Smart payload routing** (shared by IPP + RAW): `%PDF` -> the
    normal PDF pipeline (SumatraPDF/Edge, History, audit, reprint);
    JPEG -> wrapped into a single-page PDF (pure-stdlib DCTDecode);
    `%!PS`/PCL/ESC/POS/ZPL -> winspool RAW passthrough (or `lp -o raw`
    on CUPS). Every job is audited with the source IP and size-bounded
    (`MAX_PDF`). Both switches live in config.json / `/config`
    (`ipp_printer`, `raw_printer_port`) and apply without a restart.
- **Print DESTINATION - ANY printer (new).** The hub does not just
  RECEIVE like an IP printer - it also routes every job to the
  destination you pick (dashboard card "Print destination"; config
  `dest_mode` / `ip_printer_host` / `ip_printer_port` /
  `ip_printer_proto`): the OS **default printer**, **any installed
  printer**, or an upstream **IP printer** (a real network printer at
  IP:port - JetDirect RAW or an IPP Print-Job with `application/pdf`
  and `copies`). A per-job `printer` name always wins. The whole
  pipeline honours it: the hold check probes the IP printer's
  reachability instead of a local printer ("IP printer x.x.x.x:9100 is
  unreachable - job held"), the virtual-PDF-printer save path never
  hijacks an IP-routed job, the instant (queue-off) path routes the
  same way, and audits name the real destination. New
  `POST /ip-printer/test` (reachability + latency, testable before
  saving). `/health` reports `dest_mode`, `dest_display`,
  `selected_printer`, `ip_printer` and the derived
  **`ip_printer_mode`** flag - LAN sharing + IPP/RAW listener means
  every PC or phone can add this PC as THEIR network printer and
  every job prints to the chosen destination.
- **Phone "Auth fail" FIXED.** With `token_header_only: true` the Send
  portal page opened on the phone but the browser UPLOAD could never
  authenticate (a phone cannot send the `X-AdvPrint-Token` header), so
  every phone got "invalid or missing token" right after picking a PDF
  while PCs (extension, header) kept working. `/send` POST now accepts
  the token from the query/body - the same shared QR link transport the
  GET page always used; the token is still required and still compared
  with `hmac.compare_digest`, and every other endpoint stays
  header-strict. The portal also appends the token as a form field, and
  the 401 text is now phone-friendly ("re-scan the fresh QR").
- **One version everywhere (extension).** popup badge, Options header
  chip and the About panel all read `chrome.runtime.getManifest().
  version` - the manifest is the single source; the hardcoded HTML
  fallbacks (stuck at 2.8.0) can never drift again.
- **Smooth tray.** Every tray action (Open dashboard, Print test page,
  Pause, Autostart, Restart, Allow LAN in firewall) now runs on its own
  thread - before, a slow action (browser launch, printer-status WMI,
  UAC) froze the icon and the next right-click lagged. The menu font is
  cached per DPI scale instead of being rebuilt on every right-click.
- **Firewall covers the printer port too.** The one-click "Allow in
  firewall" (dashboard + tray) now adds BOTH rules in a single UAC
  prompt: the hub port (9235) and the RAW printer port (9100).
- Dashboard LAN card: new **IP Printer mode** row (ACTIVE/OFF + the
  destination jobs print to + one-click Turn on + QR), **Network
  printer (IPP)** row (URL + copy + QR), **RAW printer port** row
  with a "How to add" hint, and a step-by-step add-printer hint under
  the card. `/qr?kind=ipp` renders the printer URL as a QR. New
  **Print destination** card picks default / any installed printer /
  IP printer (with IP/port/protocol + Test button).
- Tests: 35 new tests - 14 for the network printer (phone auth in both
  token modes, IPP attribute response, IPP Print-Job pdf/jpeg/zpl,
  validate/garbage/unknown-op, payload sniffing, size guard, ipp off,
  QR kinds, health fields, version single-source, tray threading,
  firewall RAW port) + 21 destination-routing tests (resolve_dest
  modes/legacy/override, IPP client framing incl. copies + error
  propagation, /config validation, /health destination fields,
  /ip-printer/test reachable + refused, ip_printer_mode flag,
  worker -> JetDirect sink END-TO-END, hold while the IP printer is
  down, raw routing to the sink, selected/default regression).
  Live self-check: 73/73 (9 new destination checks incl. the full
  /print -> queue -> worker -> JetDirect sink print). Version bumped
  across hub, setup.nsi (VI 2.9.0.0), extension manifest, docs.

## v2.8.2 - LAN SHARING APPLIES LIVE + WINDOWS FIREWALL ONE-CLICK (2026-11-04)

Fixes the field report "LAN sharing ON but http://<lan-ip>:9235 does not answer - only 127.0.0.1 works".

- **Live LAN rebind - the share switch now works instantly.** The hub keeps its loopback listener (127.0.0.1) up at all times and runs LAN sharing on a SECOND listener bound to the PC's specific LAN IP. Toggling LAN sharing (dashboard, extension Options or `POST /config`) starts/stops that listener inside the same HTTP request - no hub restart, zero downtime, and a failed LAN bind can never take local printing down. New internals: `lan_listen_start/stop/ensure` (`lan_active` in `/health` now reflects the real bind).
- **DHCP-proof.** A 3 s watcher follows LAN IP changes automatically: if the router hands the PC a new address, the LAN listener rebinds itself and logs `[LAN] LAN IP changed ... - rebinding`.
- **Windows firewall: detected and one-click fixed.** `/health` reports `firewall_ok` (netsh rule query, cached 30 s). The dashboard LAN card shows ALLOWED / BLOCKED / unknown plus an **Allow in firewall** button (single UAC prompt, rule for the current port); the tray menu gains **Allow LAN in firewall**. `POST /firewall/allow` is loopback-only by design.
- **Test LAN.** New `GET /lan/selftest`: the hub connects to its own LAN URL and reports PASS/FAIL with the exact reason - PASS + another PC still failing = firewall; FAIL = listener problem (hub.log explains).
- **Dashboard copy rewritten** - no more "RESTART the hub to apply"; the LAN card now shows the firewall row, the Test LAN button and honest error text when a bind fails.
- Docs page (`/docs`), START-HERE, README, API.md and the Full Guide updated for the new behaviour. Version bumped to 2.8.2 across hub, tray, setup.nsi (VI 2.8.2.0), extension manifest.

## v2.8.1 - SEND-PORTAL QR CODE + ONE-CLICK LAN INVITE (2026-11-03)

Two additions to the dashboard's LAN sharing card, both requested as
"share ip port with token, so any phone can send and another PC
auto-connects". Nothing removed.

### New: Send-portal QR code (phones print without any install)
- Dashboard > LAN card gets a **Send portal (phones)** row when LAN
  sharing is ON: **Copy send URL** copies
  `http://<this-PC-ip>:9235/send?token=...`, **QR code** shows the same
  URL as a scannable QR (toggles a row with the QR, the URL and a copy
  button). A phone on the same Wi-Fi scans it, opens the Send portal,
  picks a PDF - it prints on the hub's default printer.
- The QR is generated **inside the hub** by a vendored pure-stdlib
  encoder (byte mode, ECC M, versions 1-40, auto mask, ported from the
  MIT-licensed Nayuki reference design) and verified **bit-exact**
  against an independent implementation for every mask 0-7 - no
  internet, no CDN, no tracking, no new dependencies.
- New endpoint: `GET /qr?token=...&kind=send|invite` -> SVG image
  (`image/svg+xml`, no-store). `kind=send` encodes the phone upload
  URL, `kind=invite` the PC invite link below.
- `/health` now also reports `"hostname"` so the dashboard can build
  the invite link client-side without a second round-trip.

### New: one-click LAN invite (connect another PC in 10 seconds)
- Dashboard > LAN card gets a **Connect another PC** row: **Copy invite
  link** copies `http://<this-PC-ip>:9235/connect?t=<token>&n=<PC-name>`
  (a QR of it is available too). Opened in a browser on the OTHER PC it
  shows a confirmation page (new `GET /connect`, no hub auth - it
  validates its own `t=` token, wrong/stale t -> readable error page)
  with an **Add "<PC-name>" as a LAN print peer** button.
- The button form-POSTs to the OTHER PC's OWN hub
  (`http://127.0.0.1:9235/peer-connect`), which saves this hub into its
  `peer_hubs` (dedupe by URL), live-checks `/health`, shows the peer's
  version + a warning when LAN sharing is off there, and links straight
  to its dashboard. config.json editing and IP retyping are gone.
- **Security model** of `POST /peer-connect` (it must work without the
  receiving hub's token): loopback only; browser `Origin` must equal the
  peer URL being added (a random website cannot forge it - drive-by
  CSRF cannot inject a peer); peer URL must be a private-LAN http(s)
  address (localhost / 10.x / 172.16-31.x / 192.168.x / 169.254.x);
  GET never changes anything; every accept is audited
  (`peer.connected`) and denials are audited too
  (`peer.connect.denied`).
- Audit events: `peer.invite` (invite page opened),
  `peer.connected` (peer saved), `peer.connect.denied` (CSRF blocked).
- Dashboard LAN card polish: `Copy URL` now anchors to the first row
  explicitly (the new rows also use .mono cells); the no-peers tip
  points at the invite link; the QR row survives the 15 s LAN refresh
  (state kept in JS, re-rendered, not collapsed).

### Docs / packaging
- Hub docs page (/docs): new "QR code" + "One-click invite" sections
  with the security notes. API.md lists /qr, /connect, /peer-connect.
- Version bumped to 2.8.1 across hub, tool, setup.nsi (VI 2.8.1.0),
  deb control (baked at build), extension manifest, tests, README,
  START-HERE.

## v2.8.0 - TWO HUB PROFILES + DROPZONE + BULLET-PROOF UNINSTALL (2026-11-03)

Ten requested features on the working v2.7.0 baseline. Nothing removed.

### New: two hub profiles - Self PC + LAN PC (share-send routing)
- The extension keeps TWO full profiles: **Self PC** (hubUrl + token,
  Options > Connection 1) and **LAN PC** (hubUrlLan + hubTokenLan,
  Options > Connection 2 - share-send target).
- The popup **Share Send Mode** toggle is now the print ROUTE:
  ON -> every print job goes to the LAN PC hub; OFF -> jobs print on
  this PC's own hub. The popup status line names the active target;
  Recent jobs + Pause/Resume follow it; the popup test page prints on
  the active target; retry-parked jobs flush to the active target.
- Turning Share Send ON without a LAN PC opens Options at the LAN PC
  section (options.html#lan-settings) instead of failing silently.
- **Connect** on the LAN PC profile verifies reachability AND the
  token; **Clear** forgets the profile. hubFetch gained explicit
  targets ("self" | "lan"); LAN 401s never trigger the loopback
  token auto-heal (that would overwrite the LAN token with this
  PC's token).

### New: DropZone + Send portal - print WITHOUT the extension
- **DropZone** (dashboard card + GET /dropzone): the hub watches a
  folder (default <data>\DropZone; drop_dir / drop_delete settings,
  live on/off - the watcher re-reads the config every poll). Any PDF
  saved into the folder is printed and moved to done\ (or deleted) -
  print from Word/Excel/ANY app via "Microsoft Print to PDF".
  POST /dropzone/open opens the folder on the hub PC (loopback only).
- **Send portal** (GET /send + POST /send): upload a PDF from any
  phone / tablet / PC on the LAN; same token auth as every endpoint;
  multipart (curl -F), raw application/pdf body or pdf_base64 JSON;
  PDF-magic check, 25 MB cap, audited, source "send".

### New: Restart hub (tray + tool + dashboard + API)
- Tray menu **Restart hub**, AdvPrint Tool **[14] Restart AdvPrint**
  (+ CLI `tool.py restart`), dashboard **Restart hub** button and
  POST /restart: the hub relaunches ITSELF as a new process. The new
  process (ADVPRINT_RESTART=1) skips the single-instance pre-check
  and waits up to 12 s for the old listener to release the port.
  Queued jobs, settings and history are kept; hub.restart is audited.

### Fixed: bullet-proof upgrade + uninstall ("some file abort install")
- Setup now runs **hub-stop.ps1** BEFORE copying any file: stops the
  optional AdvPrint service (polite stop -> wait -> PID kill),
  DELETES the service registration (sc delete), kills every process
  under the install folder + anything on TCP 9235 + renamed hub
  images. Old hub/install/extension/docs/runtime folders are wiped
  so no stale file can abort or shadow the new install.
- .onInit pre-ticks the service section when a service exists, so
  upgrades reinstall the service fresh automatically.
- Uninstaller: same stop script, firewall rule removed, 3x folder
  sweep retry, honest leftover report (silent-mode safe).
- service-remove.ps1 verifies + force-removes; portable
  UNINSTALL-WINDOWS.bat stops/removes the service + firewall rule.
- Setup adds the LAN firewall rule (TCP 9235) automatically.

### New: silent install on any PC
- `AdvPrint-Pro-Setup-2.8.0.exe /S`: elevation is requested by the
  exe manifest itself (UAC once), the hub auto-starts after a silent
  install, no interactive popup can block it (silent-safe uninstall
  included).

### New: popup window.print() on/off + close-tab default OFF
- Popup **window.print() hook** switch (same setting as Options >
  Behavior) - one click turns silent interception on/off; the hook
  refused-call message points to the popup switch.
- **closeAfterPrint now defaults to false** - auto-printed URLs keep
  their tabs open unless the user opts in.

### New: dashboard / audit log for Self PC and LAN PC separately
- Options > Settings: Open dashboard - Self PC / Open audit log -
  Self PC / Open dashboard - LAN PC / Open audit log - LAN PC (each
  with the right token). Popup footer Dashboard link opens the
  ACTIVE target. background gained openHubPage {target}.

### New: A + printer logo
- The letter A drawn as a printer: the crossbar is the output slot
  and a printed page slides out of it. New crisp assets: extension
  icons 16/32/48/128, tray + installer ICO (16..256), dashboard +
  popup inline SVG, 440x280 promo tile, docs/logo-512.png.

### Tests
(- 13 new hub tests (dropzone watcher/pickup/move, /send variants,
  /restart auth, /dropzone/open loopback guard, config round-trip of
  the new keys, send portal HTML). Suite: 130/130.

## v2.7.0 - HISTORY MANAGER + SHARE MODES + LAYOUT FIX (2026-11-01)

### New: the Job history is a real manager now (dashboard + extension)
- **Filter** by any status (printed / queued / printing / held /
  scheduled / failed / dead / canceled / saved / forwarded) plus a
  one-click **"Not printed"** view; **search** by title, printer or
  #id; load 50/100/300/1000 rows; 50-per-page paging with
  newer/older; every row gets a **checkbox** with check/uncheck-ALL
  (master checkbox with the indeterminate state) and a live
  "N selected" counter.
- **Reprint selected** - POST /jobs/bulk-reprint {"ids":[...]}.
- **Reprint all non-printed** - POST /jobs/bulk-reprint
  {"scope":"not_printed"} re-queues every failed/dead/canceled job
  (jobs whose original file is gone are skipped and counted).
- **Clear ALL history** - POST /history/clear deletes every FINISHED
  job (printed / failed / dead / canceled / forwarded / saved).
  Active jobs (queued / printing / held / scheduled) are never
  touched, so clearing can not cancel a waiting print. Audited as
  history.cleared.
- The dashboard's old "Recent jobs" table became the **Job history**
  manager; the extension Options > History tab got the same filter /
  search / tick / bulk-reprint / clear-hub-history toolbar (the old
  "Clear extension copy" button stays).

### New: Share Receive Mode + Share Send Mode in the POPUP
- **Share Receive Mode** = hub share_lan (this PC accepts jobs from
  other PCs). One toggle in the popup; saved via POST /config; the
  usual "restart the hub to apply" note appears.
- **Share Send Mode** = extension-side switch (config key lanSend).
  OFF = the background refuses every queue/shift send-to-peer request
  ("nothing leaves this machine"); ON = shift buttons work again.
  Both switches show live state (Receive from /health, Send from the
  saved config) and turn gray/disabled while the hub is offline.
- New en + Bangla strings for every new control; nothing removed.

### Fixed: dashboard layout (the "broken design" below the page)
- The "Live debug & test tool" section and the SumatraPDF
  "Hub settings" box used to sit AFTER </main> - full-width,
  unstyled, below the page. They are now proper panels INSIDE the
  main column (Live test right under the Debug card).
- Dashboard header shows a v2.7.0 version badge; inputs/selects/
  checkboxes are styled; .forwarded status chips got their color.

### Professional polish
- Extension About panel shows the REAL manifest version (it used to
  stay on the hardcoded 2.6.4); popup version badge follows the
  manifest too.
- LAN tab cross-references the new popup switches; About panel got a
  v2.7.0 highlights line; setup.nsi / VERSION.txt / START-HERE /
  README / API docs all speak 2.7.0.

### Tests
- +6 v2.7.0 tests: bulk-reprint by ids, bulk-reprint
  scope=not_printed, history/clear (finished only - active rows
  survive), reprint single still works via the shared core, bad
  bulk payload -> 400, audit entries written. Full suite 117/117.

## v2.6.9 - DOUBLE-PRINT FIX (2026-11-01)

### Fixed: every page printed TWICE with Queue Mode OFF ("after print it
### extra again auto print")
- Live case (Debug tab, v2.6.8): each print produced TWO SumatraPDF
  runs, two "[OK] job #N printed" lines with different timings and two
  sheets of paper. Root cause: with Queue Mode OFF the job row was
  born 'queued' and only flipped to 'printing' AFTER the slow
  printer-status probe (hundreds of ms on Windows). The FIFO worker
  polls every 0.35 s and claimed the job inside that window - so BOTH
  the direct thread and the worker sent the same job to the printer.
- The execution path is now decided BEFORE the DB row exists and the
  row is BORN in its final state ('printing' for direct jobs). The
  worker, which only claims 'queued' rows, can never see a direct job:
  one job = one sheet. Proven by a race regression test that fails on
  v2.6.8 and passes on v2.6.9 (printer-status probe slowed to 0.6 s).
- Also fixed: a direct-mode job that fails now KEEPS its PDF file for
  the automatic retry (the direct thread used to delete the file even
  when the job was requeued, so the retry died on a missing file).

- Tests: +2 v2.6.9 regressions (race: exactly-one-execution; retry
  keeps file). Full suite 111/111.

## v2.6.8 - PRINTER-NAME SELF-HEAL + EXTENSION MENU FIX (2026-11-01)

### Fixed: job died with "printer 'XxX' not found" when a stored printer
### name was the same text twice in a row
- Live case (Debug tab, job #2): the submitted printer was
  "Canon LBP6230/6240Canon LBP6230/6240" - the real name concatenated
  with itself (typed/pasted twice into a stored setting). The v2.6.7
  guard correctly refused the bogus name, but the job stayed dead.
- **fix_printer_name() self-heal** in the print path: a doubled name
  (x + x) collapses to x; names differing only by case or whitespace
  match the installed printer exactly. The job prints on the REAL
  printer, the history row is corrected and a printer.corrected audit
  entry records the original value.
- The extension now collapses a doubled name in hubPrint BEFORE sending
  (second safety net).
- Retry of the old dead job now simply works.

### Fixed: extension error spam "Cannot access contents of url
### chrome-extension://... Extension manifest must request permission"
- Right-click "Print this page" on the extension's own options page (or
  any chrome://, edge://, about: or Web Store page) tried to inject into
  a page Chrome forbids and reported an error to the hub Debug tab.
- Context menus now carry documentUrlPatterns (http/https/file only) so
  they never appear on browser-internal pages, and the click handlers +
  Alt+P shortcut show a friendly notification instead of an error.

- Tests: +6 v2.6.8 regressions (doubled-name heal, case/space match,
  heal leaves exact names alone, heal missed -> clear error kept, NSIS
  version bump, extension source carries healPrinterName +
  documentUrlPatterns). Suite: 109 passed.

## v2.6.7 - PRINT RELIABILITY FIX (2026-11-01)

### Fixed
- **"save-as-PDF failed: [Errno 13] Permission denied" (job lost).**
  Right after the hub writes the PDF into its jobs folder, a real-time
  antivirus / search indexer / sync filter can hold the fresh file
  EXCLUSIVELY for a few hundred ms; the save-as-PDF step read the file
  exactly once, hit that window and the job failed with no retry.
  Now: retry-read with backoff (~4 s, `_read_locked`), atomic part-file
  write + `os.replace` (`_write_atomic`), and a readability probe
  (`_wait_readable`) before ANY print backend is spawned so SumatraPDF /
  lp cannot hit the same lock. The error text now names the cause and
  the fix (Retry from history / antivirus exclusion) if a lock persists.
- **"print backend exit 1: " (dead letter) for queued "File (PDF)"
  jobs.** "File (PDF)" - the hub's own save-as-PDF destination - was
  missing from `VIRTUAL_PDF_PRINTERS`, so the worker handed the job to
  SumatraPDF as `-print-to "File (PDF)"` (a Windows printer that does
  not exist) and Sumatra exited 1 silently. "File (PDF)" now routes to
  the save path (status "saved", PDF in Downloads\AdvPrint) in the FIFO
  worker AND in the Queue-Mode-OFF direct path (`_print_now`).
- **Silent backend errors explained.** The backend's stdout is captured
  together with stderr (SumatraPDF reports on stdout); when both are
  empty the error says so ("usually the printer name does not exist or
  the file was locked") instead of ending with a bare colon.
- **Printer-not-found guard.** Before spawning the backend, non-virtual
  targets are checked against the OS printer list; a wrong name now
  fails fast with "printer 'X' not found on this PC (installed: ...)".
- **Debug tab: stuck service surfaced.** The optional Windows service
  sitting in "start pending" (stale SCM state from a pre-upgrade service
  process - the real hub runs from the Startup app) is now listed under
  Problems with the one-line fix (services.msc > AdvPrint > Restart, or
  service-remove; keep only ONE of service / Startup app active).
- Atomic writes for the destination:"file" path as well (antivirus /
  OneDrive lock windows on Downloads\AdvPrint).

### Unchanged
- Full v2.6.4 feature set kept 1:1 (baseline restored in v2.6.5,
  glitch fix from v2.6.6): TUI menu [0-13], tray icon + auto-start,
  all endpoints, six extension tabs, service, installers, Bangla +
  English UI.

## v2.6.6 - SCREEN GLITCH FIX (NO MORE CONSOLE FLASHES) (2026-10-31)

### Fixed
- **The periodic Windows "screen glitch" is gone.** The windowless hub
  (`AdvPrintPro.exe`) queried the optional Windows service state with
  `sc query` WITHOUT the `CREATE_NO_WINDOW` flag, so Windows allocated a
  brand-new console window for `sc.exe` every ~10 seconds (the service
  state cache TTL) for as long as the hub ran - the health refresher
  thread pulls the service state every 3 s through
  `build_health_snapshot()`. Users saw a black window / screen flash
  appear "after some time" and stop only when the tool or hub was
  closed. `creationflags=HIDE` is now set - zero flashes, verified.
- **Tool hardened the same way**: every Windows console child of the
  Control Tool (`tasklist`, `taskkill` x2, PowerShell port-kill x2) now
  also runs with `CREATE_NO_WINDOW`, so no black window can appear even
  when the tool itself runs hidden (VBS / service context).
- Audited ALL remaining `subprocess` call sites in hub + tool: every
  one is either flagged, POSIX-only (`lpstat` / `lp` / `lpoptions` /
  `fuser` / `pkill`), a GUI-subsystem process, or the intentional UAC
  elevation prompt. Nothing else can flash a console window.

### Unchanged
- Full v2.6.4 feature set kept 1:1 (baseline restore from v2.6.5):
  TUI menu [0-13], tray icon + auto-start, all endpoints, six extension
  tabs, service, installers, Bangla + English UI.

## v2.6.5 - BASELINE RESTORE (FULL v2.6.4 FEATURE SET) + SERVICE & SUMATRA FIXES + EXTENSION UI REFRESH (2026-10-31)

### Why this release exists
- An intermediate build had accidentally started from the old **1.5.0**
  tree instead of the real 2.6.4 source, so it shipped with FEWER
  features (missing tray icon, missing TUI menu items, reduced
  dashboard/extension). Users correctly refused that update.
- **v2.6.5 is built directly from the v2.6.4 tree - every feature is
  kept 1:1, nothing was reduced.** Verified against the published
  v2.6.4 source tag: TUI menu [0-13] (start/stop/status, test page,
  service install/remove, auto-run, update check, history, uninstall,
  LIVE TEST, dashboard, Diagnose & fix), tray icon module + auto-start,
  all endpoints (/health /audit /debug /diagnostics /dashboard
  /token/current /config /jobs ...), all six extension tabs (Queue /
  History / Settings / Debug / LAN / About) with the full Hub settings
  (advanced) block, master switch, queue mode, retry-offline, alarms,
  managed policy, LAN sharing, ESC/POS + ZPL, profiles, scheduler -
  all present.

### Fixed
- **Missing `import glob`** (same bug family as the v2.6.4 winreg
  fix): the SumatraPDF folder scans and the ALL-USERS profile scan
  (`C:\Users\*\AppData\Local\SumatraPDF\SumatraPDF.exe`) raised
  NameError that `find_sumatra()` swallowed as "not found". Service-mode
  PDF printing lost its last-resort detection. The scan now really runs.
- **SumatraPDF per-user detection widened**: new candidate
  `%LOCALAPPDATA%\Programs\SumatraPDF\SumatraPDF.exe` (newest
  installers) on top of the existing per-user / per-machine / registry
  / PATH / all-users scans. Still zero hardcoded user names.
- **Windows service can no longer hang in START_PENDING**: the service
  now imports + binds synchronously with SCM checkpoints every 2 s and
  reports RUNNING only after a real bind. Port busy (the normal
  Startup copy already owns 9235) or any error => clean STOPPED with
  the reason in hub.log instead of an eternal "Starting".
- **GitHub URLs corrected** to `github.com/bitdreamit/AdvPrint-Pro`
  (hub update check, extension manifest homepage, Options update
  check + releases link, docs).

### Improved
- **/health now carries `token_hint`** (last 4 characters of the
  active token) so a token mismatch between hub and extension can be
  VERIFIED in seconds - no more silent 401 / auth.failed loops.
- **Extension Options UI refresh**: live hub status pill in the header
  (online / token problem / starting / offline), hover states on the
  tab bar, and saving with an EMPTY token field now keeps the stored
  token instead of quietly writing the legacy default.
- **Tool menu [13] Diagnose & fix unblocks more**: the install folder
  PLUS per-user locations (legacy `%LOCALAPPDATA%\AdvPrintPro`,
  per-user SumatraPDF folders) - a blocked per-user exe can no longer
  hold print jobs in "queued" silently. Step [1/5] also prints the
  detected SumatraPDF path up front.

### Removed
- Stale prebuilt binaries (2.6.4 Setup exe + deb) from the package;
  build fresh ones from `installer/setup.nsi` (NSIS 3) so every
  release ships binaries that match its own version exactly.

## v2.6.4 - WINREG FIX + NEVER-EMPTY-RESPONSE + TOKEN AUTO-REPAIR (2026-10-31)

### Fixed: /health stuck on "starting": true and /debug + /diagnostics
### dying with ERR_EMPTY_RESPONSE (the v2.6.3 field incident)
- **ROOT CAUSE: missing `import winreg`.** v2.6.3 read the Windows
  registry in `_winreg_lookup_sumatra()` without ever importing the
  module. On Windows every call raised `NameError` inside
  `find_sumatra()` - which sits on the /health snapshot path (so /health
  answered the tiny `"starting": true` fallback forever), on /debug and
  /diagnostics (both requests crashed before sending a single byte =
  Chrome's ERR_EMPTY_RESPONSE) and on the PDF PRINT PATH ITSELF (every
  print job would fail). Linux/macOS never execute that code, which is
  why the v2.6.3 smoke tests were green while the user's Windows PC was
  broken. The import is now guarded (`winreg = None` off-Windows) and
  `find_sumatra()` is fully crash-proof on top.
- **Never-empty-response guarantee**: `do_GET` / `do_POST` are wrapped -
  an unexpected handler crash now answers a readable JSON 500 (browsers
  get an HTML error page) and the full traceback lands in hub.log and
  the audit trail. A hub bug can never again look like "connection
  reset" to the user.
- **Stale-token 302 auto-repair**: a browser opening /dashboard, /docs
  or any page with an OLD token from the hub PC is redirected (302) to
  the SAME page with the CURRENT token - old bookmarks and old popup
  links simply work again. Remote IPs and API clients keep the strict
  401 + lockout rules (the redirect is loopback + browser-only).
- **Installer zombie sweep**: the Setup exe now stops a running hub by
  IMAGE NAME (AdvPrintPro.exe / legacy PrintHubPro.exe) in addition to
  the port-9235 kill - a hub on a non-default port can no longer
  survive an upgrade with its old token in memory.
- Tests: +8 v2.6.4 regressions (winreg guard, find_sumatra never
  raises, health snapshot survives Sumatra crashes, crashed endpoint
  answers 500, loopback 302 with Location check, extension auto-heal
  anchor, setup.exe zombie kill). Lockout test now simulates a REMOTE
  IP. Suite: 100 passed.

## v2.6.1 - HUB START + TRAY FIX RELEASE (2026-10-31)

### Fixed: "hub always offline" on Windows (the big one)
- **Tool menu [13] "Diagnose & fix"** - finds and repairs the usual
  causes without console knowledge: install-folder pre-flight,
  **Unblock-File over the whole folder** (Mark-of-the-Web from
  downloaded zips silently blocks the hub exe), zombie port cleanup
  (offers to kill whatever holds 9235), then a **visible console
  start test** - the hub's own output shows any remaining error as
  readable text right in the tool. Ends with the hub.log tail and a
  copy/paste manual start command using the REAL full path.
- Failed starts now print WHY in the tool window itself: port
  state, process state (AdvPrintPro.exe alive or blocked/shot),
  the last 20 lines of hub.log, manual command, AV hint.
- Start polling extended 10 s -> 20 s with progress beats (first
  start can be slow while the antivirus scans the fresh runtime).
- Pre-flight check: a missing advprint.py/runtime now gives a clear
  "install folder is incomplete" message instead of silence.
- The hub logs **[BOOT]** lines for every start (python version +
  path, data dir, log path) and **any crash is written to hub.log**
  (previously a pythonw crash was completely silent).
- CLI hints in logs/messages now carry the full real path
  (`cli_cmd()`), so "python advprint.py serve"-style hints can never
  fail with "can't open file" from the wrong working directory.

### Fixed: tray icon missing
- Root cause: the bundled embedded runtime (pythonw + ._pth) runs
  in isolated mode and never adds the script folder to sys.path, so
  `import tray_windows` failed in the portable layout (hub served,
  icon never appeared). advprint.py now inserts its own folder into
  sys.path at boot (idempotent, works in every layout).
- Successful tray start is confirmed in hub.log ("[TRAY] icon
  active next to the clock").

### Fixed: dashboard (the REAL cause of "buttons do nothing")
- **The whole dashboard JavaScript never parsed** since v2.2: the
  LAN card's printer-status-hold button had a stray quote
  (`toggleHold(+(!HOLD_OFF)+")` -> `SyntaxError: Unexpected token ')'`),
  which killed the ENTIRE `<script>` block - queue, jobs, printers,
  audit table (Time/Event/Job/Site-IP/Printer/Reason) stayed as
  placeholder dashes and the live test tool sat at "idle - click the
  button above" no matter what was clicked. Fixed (and the dashboard
  script is now node-syntax-checked on every build + smoke run).
- Live debug & test tool header shows the real version
  (`(v@@VERSION@@)`, was hardcoded "v2.5").
- Every live-test button now says plainly "Hub is OFFLINE - start
  AdvPrint Pro first ..." instead of an idle/error line, including
  when the hub goes away in the middle of a watch.

### Packaging
- Version 2.6.1 in one place everywhere: hub VERSION, manifest,
  popup, options (chip + About), i18n brandLine (en + bn), page API,
  Setup exe (product/file/display version + uninstall entry), deb,
  docs, tests. Extension About/manifest/popup all show 2.6.1.

## v2.6.0 - REBRAND + ONE-CLICK TOKEN FIX + ENTERPRISE POLISH (2026-10-31)

### Branding (no old name anywhere)
- The whole product is now **AdvPrint Pro (Advanced Printer) by
  Bit Dream IT - Innovative Healthcare Solutions**: hub, dashboard,
  extension (manifest, popup, options, page API `window.advprint`),
  tray icon, desktop tool, service name ("AdvPrint"), deb package
  (`advprint-pro`), installers, docs, i18n (English + Bangla).
- Data folder `~/.printhub` -> `~/.advprint` with **automatic
  migration** on first start (old folder kept as backup).
- Env vars `ADVPRINT_*` (legacy `PRINTHUB_*` still honored).
- Header `X-AdvPrint-Token` (legacy `X-PrintHub-Token` accepted).
- Old `python printhub.py ...` muscle memory keeps working via the
  shipped `printhub.py` shim. GitHub repo URL unchanged (real).

### Token UX (the "dashboard needs the current token" era is over)
- **One-click fix on the dashboard error page itself**: a wrong/stale
  bookmark shows a green "Fix it now - open the dashboard with the
  current token" button + "Copy current token". Powered by the new
  `GET /token/current` endpoint - **loopback only** (the hub PC);
  remote IPs get 403 so the token never leaves the machine.
- Tray menu "Open dashboard" (renamed from "Open status page") always
  opens WITH the current token; double-click does the same.
- Extension Options -> **Detect token** button asks the local hub and
  fills+saves the token automatically (background `tokenDetect`).

### Live test / debug tool
- New **full A-to-Z self-test** (`run_livetest`): Python, data dir,
  token, print engine (SumatraPDF/lp), browser, port, queue DB
  mechanics, printers - `[OK]/[!!]` lines + exit code, shared by:
  `python advprint.py livetest [print]`, desktop tool menu [11],
  dashboard "Full self-test" button, extension Debug tab
  "Run full self-test (A-to-Z)" (new `POST /livetest`).
- The dashboard Live test section keeps test-print-and-watch + release.

### Extension (tab-wise + more settings)
- Options page tabs (Queue/History/Settings/Debug/LAN-PCs/About) kept
  and **enhanced**: new "Hub settings (advanced)" section edits the
  hub's config live (retries, dedupe, holds, instant fallback, auth
  lockout policy, header-only, allowed origins, reprint watermark +
  reason, audit, thermal engine + codepage, save-as-PDF dir,
  keep-files, SumatraPDF path) via `hubConfigGet` (GET /config).
- Debug tab gained the self-test button + output console.

### Installers (complete + automatic, no manual Security-tab work)
- `AdvPrint-Pro-Setup-2.6.0.exe` (NSIS, ~9.6 MB): **complete** payload -
  hub + shim + tool + tray + service files + full 34-file Python 3.11.9
  runtime (incl. python311.zip) + extension files + docs. Components:
  optional headless Windows service + extension files. Per-user, no
  UAC; auto-run = visible Startup app "AdvPrint Pro"; **removes all
  pre-2.6 PrintHub Pro auto-run/task/service/registry leftovers**;
  silent install `/S` for enterprise rollout.
- `advprint-pro_2.6.0_all.deb`: hub + tool + extension + docs +
  systemd --user unit + XDG autostart + CLI (`advprint`,
  `advprint-start`, `advprint-tool`); Conflicts/Replaces
  printhub-pro. Desktop tool menu gained LIVE TEST [11] and
  Open dashboard [12].

### Docs
- New **AdvPrint-Pro-Full-Guide.html / .pdf** (A to Z: setup,
  token one-click fix, every extension tab, every dashboard card,
  LAN/IP + shifting, queue/history/audit, full settings table,
  debug & live test, enterprise GPO/silent/service, API, A-to-Z
  troubleshooting, files & folders).

### Compatibility
- 2.5.3 -> 2.6.0 upgrade: config/history/log preserved (auto-migrated),
  old token still valid, old header accepted, old env names accepted,
  `python printhub.py ...` still works (shim).

## v2.5.3 — the COMPLETE RUNTIME fix (2026-10-30)

### Fixed
- **Setup 2.5.2 could not install on PCs without Python** ("Setup could
  not prepare the bundled Python runtime and found no system Python").
  Its bundled `runtime/` carried only the DLLs + .pyd modules (30
  files) and was missing the four files that make it runnable:
  `python.exe`, `pythonw.exe`, `AdvPrintPro.exe` (pythonw renamed so
  Task Manager shows "AdvPrintPro") and `python311.zip` (the standard
  library). v2.5.3 ships the COMPLETE Python 3.11.9 runtime - 34 files,
  byte-identical to the proven 2.5.0 installer (verified with a
  per-file `cmp` against the payload extracted from the 9.5 MB
  Setup-2.5.0.exe). No system Python, no internet needed.
- **Launchers only knew the portable layout.** `install-windows.bat`,
  `START-PRINT-HUB.vbs` and `service-install.ps1`/`service-remove.ps1`
  looked for the runtime under `installer\runtime\` only; the NSIS
  installer puts it under `runtime\`. All four now resolve BOTH
  layouts (installed: `runtime\` - portable: `installer\runtime\`),
  so every entry point works after setup AND from the portable zip.

### Verified
- Payload of the rebuilt `AdvPrint-Pro-Setup-2.5.3.exe` enumerated with
  7-Zip: full runtime (34 files) + hub (advprint.py, tool.py,
  tray_windows.py, service_main.py, service/) + install helpers
  (INSTALL/REMOVE-WINDOWS-SERVICE, service ps1, install/uninstall bat,
  START-PRINT-HUB.vbs) + the complete 15-file extension + docs +
  START-HERE/VERSION + uninstaller with Add/Remove Programs entry.
- `advprint-pro_2.5.3_all.deb` installs the extension to
  `/opt/advprint/extension` next to the hub, CLI (`advprint`,
  `advprint-start`), the SYSTEM service unit
  (`/usr/lib/systemd/system/advprint.service`, data in
  `/var/lib/advprint`, enabled at boot) and the user unit + XDG
  autostart fallback.
- 78-test pytest suite + 48-item live smoke: /debug 2.5.3,
  /capabilities, dashboard, quality draft+dpi, instant, queue
  shift/pause/resume, release_all, testprint.

## v2.5.2 — installers rebuilt: full payload + run-as-service on both platforms (2026-10-30)

### Fixed
- **The Windows Setup exe shipped a 1.5.0-era payload.** It copied only
  `advprint.py` + a VBS launcher - no `extension/`, no `tool.py` control
  menu, no tray, no service files. Rebuilt from this tree (NSIS 3.11):
  the v2.5.2 extension (all 15 files), `hub/advprint.py` + `tool.py` +
  `tray_windows.py` + `service_main.py` + `service/AdvPrintProService.cs`,
  every `install/*.bat|ps1|vbs` helper, docs (API, extension API,
  privacy), START-HERE, VERSION - plus the bundled Python 3.11 runtime
  (unchanged, pure-stdlib service needs no pywin32).
- **`service-install.ps1` / `service-remove.ps1` never worked.** They
  called the hub with `service install` (space form) but the CLI only
  dispatched `service-install`. The hub now accepts BOTH
  (`advprint.py service <install|remove|status>` alias) and the ps1
  helpers use the dash form.
- **The .deb had no real run-as-service story.** It now ships
  `/usr/lib/systemd/system/advprint.service` (system service, data in
  `/var/lib/advprint`) next to the user unit + XDG autostart; postinst
  enables + starts the system service on real systemd hosts (user-unit
  path stays the no-root fallback), prerm stops/disables both.
  `tool/unix/advprint.service.system` is versioned in the repo and
  `install-unix.sh` gained `sudo bash install-unix.sh --service` for
  portable system installs.
- Version anchors updated to 2.5.2 (hub x2, manifest, api.js, popup,
  tests).

### Verified
- pytest 78/78; live smoke 48/48 against the hub extracted from the
  delivered zip; the hub inside the .deb answers /health 2.5.2;
  `systemd-analyze verify` clean on both units; NSIS build log lists
  the full payload (extension/, install/, hub/service).

## v2.5.1 — extension restore release (2026-10-30)

### Fixed
- **The 2.5.0 merge had gutted the EXTENSION.** The hub came over complete,
  but `extension/` was accidentally replaced by a stripped rewrite
  (background 1,253→714 lines, options 761→280, popup 281→108). Everything
  that existed in v2.3.0 is back, taken verbatim from the v2.3.0 tag and
  only re-versioned:
  - Bangla/English UI fully wired again (`i18n.js` loaded by popup +
    options, `data-i18n` labels, Language selector auto/en/bn in Options).
  - Master switch, Queue Mode (FIFO vs instant bypass), Retry-when-offline
    buffer, per-rule `enabled` + `type` (glob/regex) + `title` matching.
  - `alarms` permission restored (minute-interval retry + keep-alive).
  - `managed.json` enterprise policy schema back to the full v2.3.0 set.
  - v2.3.0 `background.js` error reporter (`reportDebug` → POST
    `/debug/report`) - the hub keeps `/client/report` as its alias, so
    nothing is lost from 2.5.0's side.
- Version anchors updated to 2.5.1 (hub, manifest, api.js, popup, tests).

### Verified
- Hub unchanged from 2.5.0 except VERSION: still a strict superset of
  v2.3.0 (routes, config keys, functions - diff-verified, zero losses).
- pytest 78/78; live smoke 48/48 (fake-lp end-to-end incl. /debug,
  capabilities, config sumatra_path round-trip, release_all, dashboard).

## v2.5.0 — the merge release (2026-10-30)

### Fixed
- **Feature regression in 2.4.0/2.4.1** — those builds were assembled from a
  stale 1.5.0 tree (dev-machine reset) and silently dropped the v2.0–v2.3
  feature set. v2.5.0 is built on the REAL 2.3.0 source (recovered from
  github.com/bitdreamit/AdvPrint-Pro) and re-unites everything: LAN sharing
  (`share_lan` 0.0.0.0 bind + `/peers` + peer forwarding), ESC/POS + ZPL raw
  printing (cut/drawer/barcode/QR, `escpos_codepage`, Bangla auto-routed via
  headless Chrome), scheduled prints (`run_at` + promotion), printer groups,
  profiles, priority queue, dedupe, exponential retry, `/capabilities`,
  `/stats`, `/diagnostics`, in-hub `/docs` guide, Windows service wrapper
  (`service_main.py` + AdvPrintProService.cs) and `tool.py` control menu.
- **SumatraPDF under Windows services** — new all-users profile scan
  (`C:\Users\*\AppData\Local\SumatraPDF`) + HKLM registry views: found even
  when the hub's service account is not the logged-in user (user name stays
  dynamic). `/debug` now reports `sumatra_path` + the full `sumatra_searched`
  list; `sumatra_path` is a first-class config key (dashboard Settings box,
  POST /config, ADVPRINT_SUMATRA env).
- **Folder churn ended at the git level** — the package tree is now 1:1 with
  the repo (`tool/`, `extension/`, `docs/`, `tests/`, `pytest.ini`,
  `.gitignore`); full.zip extracts over the repo working copy cleanly.
  `tests/conftest.py` path fixed (hub lives at `tool/windows/portable/hub`).

### Added
- Virtual-PDF direct save ported onto the 2.3.0 worker (`_save_virtual_pdf`,
  status `saved`, `print.saved` audit) — "Microsoft Print to PDF" works
  without a physical printer and without SumatraPDF.
- `POST /jobs/{id}/release` + `POST /jobs/release_all` (print-now aliases)
  and `POST /client/report` (alias of `/debug/report`).
- Dashboard "Live debug & test tool" panel: Send test print & watch live
  (verdict REAL PRINTER HIT / SAVED / HELD / FAILED+reason), Release ALL
  held jobs, Settings → sumatra_path; token injected via `@@TOKEN@@`.
- `{"instant": true}` accepted as alias of `mode:"instant"`.
- Repo parity files restored into the package: `i18n.js` (Bangla UI strings),
  service bats/ps1, AdvPrint-Tool.bat, RELEASE-NOTES-*.md, HOW-TO-*, sample
  report, store assets.

### Tests
- pytest: 78/78 (repo suite; version anchors updated to 2.5.0, layout-aware
  manifest check). Smoke: 64/64 (fake-lp end-to-end incl. virtual-PDF save,
  release_all, dashboard token injection, sumatra_path round-trip).

## v2.4.1 — packaging & docs release (2026-10-30)

### Fixed
- **Folder churn between releases** ("why does every folder change?") —
  packaging is now a frozen contract: every zip (full.zip, portable zip,
  extension zip) unpacks to the SAME root folder `AdvPrintPro/` with no
  version in the name. Updates = extract over the old folder. The v1.x loose
  layout and the per-version root folders (`AdvPrintPro-2.4.0/…`) are gone
  for good; old folders are safe to delete (data lives in
  `%USERPROFILE%\.advprint`, never inside the program folder).
- Version strings synced in every surface: hub `VERSION`, extension
  `manifest.json` + `window.advprint.version` + popup header, installer
  metadata (NSIS `DisplayVersion` / `FileVersion` / `ProductVersion`), deb
  `control`, smoke-test version anchor.

### Added
- `docs/EXTENSION-TEST.md` — step-by-step extension tool test (hub → token →
  debug mode → popup test page → live dashboard verdict → physical proof),
  status-meaning table, troubleshooting table (symptom → where → fix), pass
  checklist. Answers "did the REAL printer get hit?" with evidence.
- `docs/FOLDER-MAP.md` — why layouts differed before, the frozen layout with
  a one-line purpose for every folder/file, where user data lives, and the
  2-minute migration from old per-version folders.
- START-HERE.txt rewritten around the folder promise + the live test.

## v2.4.0 — debug & reliability release (2026-10-30)

### Fixed
- **SumatraPDF "not found" although installed** — detection is rebuilt and
  fully dynamic: per-user install folder `%LOCALAPPDATA%\SumatraPDF` (resolves
  to the CURRENT Windows user — the user name is never hardcoded), both
  Program Files folders, Windows registry (App Paths + Uninstall for HKCU and
  HKLM, 32/64-bit views), `PATH`, and a folder scan fallback. A manual
  override (`sumatra_path` in Settings / `config.json` / `ADVPRINT_SUMATRA`
  env var) always wins. `/debug` and `doctor` print the exact list of paths
  searched, so a miss is instantly explainable.
- **Stale detection / restart required** — SumatraPDF and printer status are
  re-checked fresh on EVERY job. Installing SumatraPDF takes effect on the
  next print; no hub restart. Failed jobs auto-retry 2× (60 s apart) with
  `retry N/2 in 60s: <reason>` shown in history, then `failed` with the
  reason.

### Added
- **Live debug & test tool**: `GET /dashboard?token=...` — send a real test
  print to any printer and watch every status change live with a final
  verdict (REAL PRINTER HIT / saved as PDF / held / failed+fix hint);
  Release held jobs, pause/resume, settings toggles, problems list.
- **`GET /debug`** — full diagnostics JSON (same shape as the dashboard):
  version, uptime, worker alive, paused, hold_offline, instant_auto_queue,
  masked token, printers with ready/offline status, default printer,
  sumatra_found + sumatra_path + sumatra_searched[], browser found,
  db stats (by_status, queue_size, jobs_today, success_rate, printed_7d,
  failed_7d), recent_jobs, problems[] with fixes, client_reports[].
- **`GET /audit`** — persistent audit trail in SQLite (survives restarts):
  print.submitted (actor/site/ip/doc_hash), print.held, print.requeued,
  print.saved, auth.failed (attempt counter), config.changed,
  queue.paused/resumed.
- **Instant / direct print mode** — `POST /print` with `instant:true` or
  `mode:"instant"` (extension toggle: "Instant / direct print mode") jumps
  the queue (priority dispatch). If no printer is ready, the job
  auto-falls back to the normal queue (`instant_auto_queue`, default on) —
  the job is never lost.
- **Held jobs** — with `hold_offline` (default on) a job for an offline
  printer is parked as `held` with a reason; a watcher auto-releases it
  when the printer is ready again; `POST /jobs/{id}/release` ("Print now")
  and `POST /jobs/release_all` force it.
- **Virtual PDF printers** — targeting "Microsoft Print to PDF" now saves
  the PDF directly to the Downloads/AdvPrint folder (status `saved`, path in
  dashboard/`/debug`) instead of popping a Save-As dialog. Printing works
  even with no physical printer installed.
- **Debug on/off switch** — dashboard Settings card + extension options.
  When on, the extension reports browser-side JS errors via
  `POST /client/report`; `/debug` lists them next to desktop-side errors.
  Toggling is audit-logged (`config.changed: debug`).
- **`GET/POST /config`** — live settings (debug, hold_offline,
  instant_auto_queue, token_header_only, sumatra_path, file_dir, printer,
  token) persisted to `<data dir>/config.json`.
- **`GET /jobs/{id}`** — single-job fetch (used by the live watcher).

### Notes
- Auth rules unchanged: GET accepts `?token=` or header; POST is
  header-only (`token_header_only`). Loopback is exempt from lockout;
  remote IPs: 10 wrong-token attempts / 5 min → 5 min lock.
- Extension bumped to 2.4.0 (instant + debug toggles, error reporting,
  live-dashboard shortcuts). Reload the unpacked extension after update.
