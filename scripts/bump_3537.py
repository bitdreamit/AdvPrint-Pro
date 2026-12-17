#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.37 THE URL-PRINT RELEASE - release bump.

    python3 scripts/bump_3537.py

v3.5.37 - THE URL-PRINT RELEASE:
  (1) GET /print/zpl - print a ZPL label by hitting ONE hub URL from any
      web page / Laravel route / QR code (?text= or ?url= + ?token=).
  (2) POST /print/combo - lab receipt PDF + ZPL label, ONE request, both
      printers printing at the SAME TIME (queue mode off, own threads).
  (3) THE ZEBRA 9100 FIX - Zebra Browser Print listens on 9100 too; the
      hub's JetDirect listener now auto-moves to 9101/9102 instead of
      fighting for the port, /health + console show the ACTUAL port, and
      the firewall helper opens the fallback ports as well.
  (4) THE LARAVEL KIT - config, routes, AdvPrintController, ZPL builder,
      browser JS helper + a full docs/LARAVEL-ZPL-PRINTING.md guide.

Idempotent: every replace asserts its expected hit count, so a second
run fails loudly instead of silently corrupting the notes.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIX_HEAD = '("v3.5.37 (THE URL-PRINT RELEASE - ONE URL PRINTS THE LABEL, THE RECEIPT AND THE LABEL PRINT AT THE SAME TIME, AND ZEBRA BROWSER PRINT STOPS FIGHTING OVER PORT 9100 - the owner: \\"hor my any areare specific url to hit and print through zpl please jsujjext rule and js script laravel url and controller code how managed any where just click buton to print zpl through AdvPrintjpl on rule url pattern creating also, priview page work ,it needed my extra option any web button hit and generate zpl to print specific one or multiple lavel print, some so when lab receipt print using specific pdf same time zpl to another print lavel same time. how i managege those situations .zebra browser print driver not run same time 9100 prort used same time it create a probelm also also solvethis probelm\\" - after the 3.5.36 RAW-SPOOL FIX the labels really print (history shows PRINTED for #28-#31), so this release builds the URL layer on top of the WORKING base. WHAT SHIPPED IN v3.5.37 - (1) GET /print/zpl (+ /print/label, /api/print/zpl, /api/print/label): a plain <a href>, a window.open, a QR code or a Laravel redirect() now prints a ZPL label instantly - ?text=<urlencoded ^XA...^XZ> or ?url=<a .zpl / plain-text URL the hub downloads (the SAME SSRF guard as pdf_url, redirects re-guarded on every hop)> + &token= (every GET endpoint already accepts the token in the query string - browsers cannot send headers) + optional &printer= (validated against the installed list with a readable 400) / &title= / &copies=1..50 / &priority= / &queue=true (FIFO) / &dedupe=false; default = queue mode OFF, the label prints IMMEDIATELY in its own thread exactly like the page bridge. (2) POST /print/combo (+ /api/print/combo): the lab receipt PDF and the ZPL label ride ONE request and BOTH jobs print AT THE SAME TIME (queue mode off by default, each job in its own thread) - JSON {receipt: {pdf_base64 | pdf_url, printer, title, copies}, label: {text | raw_base64, printer, title, copies}} or multipart (Laravel Http::attach(pdf, $bytes) + the label_* text fields); both halves are validated BEFORE one job fires (a missing or broken half answers 400 with the exact fix, never a half-printed combo), the answer reports BOTH job ids, and the audit trail keeps one row for the pair. (3) THE ZEBRA 9100 FIX (zebra browser print driver not run same time, 9100 port used same time): Zebra Browser Print (Zebra\\\'s own driver companion) listens on localhost:9100 too - whichever app started second lost the bind; the hub\\\'s own RAW/ZPL label printing NEVER used that listener (labels go through the Windows spooler), so instead of fighting the JetDirect port now walks 9100 -> 9101 -> 9102 (raw_printer_fallback, default ON) and takes the first FREE port; the log + /health (raw_printer_port = the ACTUAL bound port, new raw_port_configured) + the LAN panel + the IPP guide all show the real port, the firewall helper opens 9101/9102 as well, and setting raw_printer_port 0 in config.json turns the listener off entirely - Zebra Browser Print and AdvPrint Pro then run side by side on the same PC. (4) THE LARAVEL KIT ships in the tree (laravel/): config/advprint.php (env ADVPRINT_HUB_URL / ADVPRINT_HUB_TOKEN), routes/advprint.php (the URL-pattern routes), AdvPrintController (label / labels multi / labelRedirect / zplFile / receiptAndLabel combo / printers), AdvPrintZpl (one ^XA...^XZ builder for the sample-collection tubes), advprint.js (browser helper: direct one-click + multi-label + combo through the page), a demo buttons blade and a README - plus docs/LARAVEL-ZPL-PRINTING.md with the full URL-pattern recipes (button -> print, server controller -> print, receipt + label same time, .zpl file URLs for GET /print/zpl?url=, and the extension rule patterns that auto-print matching lab URLs). CARRIED: "'

CARRIED_HEAD = 'v3.5.36 (THE RAW-SPOOL FIX - WINDOWS RAW/ZPL LABELS NOW REALLY '


def sub(path, old, new, count=1):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    n = text.count(old)
    if n == 0 and text.count(new) >= count:
        print("already %-48s (%s...)" % (os.path.relpath(path, ROOT),
                                         new[:36].replace("\n", "")))
        return
    if n != count:
        sys.exit("%s: expected %d hit(s) of %r, found %d"
                 % (path, count, old[:60], n))
    text = text.replace(old, new)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("bumped %-52s (%d x %s...)" % (os.path.relpath(path, ROOT),
                                         count, old[:36].replace("\n", "")))


def main():
    twins = [os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
             os.path.join(ROOT, "tool", "windows", "portable", "hub",
                          "advprint.py")]
    consoles = [os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
                os.path.join(ROOT, "tool", "windows", "portable", "hub",
                             "console.html")]
    guis = [os.path.join(ROOT, "tool", "unix", "hub", "gui_app.py"),
            os.path.join(ROOT, "tool", "windows", "portable", "hub",
                         "gui_app.py")]

    for p in twins:
        sub(p, 'VERSION = "3.5.36"', 'VERSION = "3.5.37"')
        sub(p, 'VERSION_NAME = ("' + CARRIED_HEAD,
            'VERSION_NAME = ' + FIX_HEAD + '"' + CARRIED_HEAD)

    for p in guis:
        sub(p, 'VERSION = "3.5.36"', 'VERSION = "3.5.37"')

    # console.html first (the ONE UI source) - the embedded copy inside
    # the twins is refreshed afterwards by scripts/embed_console.py
    for p in consoles:
        sub(p, '<div class="v">v3.5.36</div>', '<div class="v">v3.5.37</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.36.zip',
            'AdvPrint-Pro-Extension-v3.5.37.zip')
        sub(p, '(BOOT.version || "3.5.36")', '(BOOT.version || "3.5.37")',
            count=3)

    for name in ("run_hub.bat", "run_hub.sh", "FIX-FIREWALL.bat"):
        p = os.path.join(ROOT, name)
        sub(p, "3.5.36", "3.5.37",
            count={"run_hub.bat": 3, "run_hub.sh": 2,
                   "FIX-FIREWALL.bat": 1}[name])

    nsi = os.path.join(ROOT, "installer", "setup.nsi")
    sub(nsi, "3.5.36", "3.5.37", count=7)

    # ---- the extension version surface (5 code surfaces + branding) ----
    ext = os.path.join(ROOT, "extension")
    sub(os.path.join(ext, "manifest.json"),
        '"version": "3.5.36",', '"version": "3.5.37",')
    sub(os.path.join(ext, "popup.html"), 'id="ver">v3.5.36<',
        'id="ver">v3.5.37<')
    sub(os.path.join(ext, "options.html"), '\u00b7 v3.5.36<',
        '\u00b7 v3.5.37<')
    sub(os.path.join(ext, "content", "api.js"),
        '_apVerFallback = "3.5.36"', '_apVerFallback = "3.5.37"')
    sub(os.path.join(ext, "background.js"), 'version: "3.5.36" })',
        'version: "3.5.37" })')
    i18n = os.path.join(ext, "i18n.js")
    sub(i18n, "Version 3.5.36 - AdvPrint Pro",
        "Version 3.5.37 - AdvPrint Pro")
    sub(i18n, "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.36 - AdvPrint Pro",
        "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.37 - AdvPrint Pro")
    sub(i18n, "/* AdvPrint Pro v3.5.36 - UI language",
        "/* AdvPrint Pro v3.5.37 - UI language")
    sub(os.path.join(ext, "options.js"),
        "/* AdvPrint Pro v3.5.36 - Options",
        "/* AdvPrint Pro v3.5.37 - Options")

    # VERSION.txt
    vt = os.path.join(ROOT, "VERSION.txt")
    with open(vt, "w", encoding="utf-8") as fh:
        fh.write("AdvPrint Pro (Advanced Printer) 3.5.37 - built 2026-12-17\n"
                 "by Bit Dream IT - Innovative Healthcare Solutions\n")
    print("wrote VERSION.txt (3.5.37)")

    # START-HERE.txt - new quick note on top, v3.5.36 note kept below
    sh = os.path.join(ROOT, "START-HERE.txt")
    with open(sh, encoding="utf-8") as fh:
        start = fh.read()
    old_head = ("AdvPrint Pro (Advanced Printer) v3.5.36 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n")
    new_head = ("AdvPrint Pro (Advanced Printer) v3.5.37 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n"
                "\n"
                "QUICK NOTE ON v3.5.37 - THE URL-PRINT RELEASE\n"
                "Print a ZPL label by hitting ONE URL, print the lab\n"
                "receipt PDF and the ZPL label AT THE SAME TIME, and stop\n"
                "fighting Zebra Browser Print over port 9100.\n"
                "1. ONE URL = one label:\n"
                "   http://<hub-ip>:9235/print/zpl?url=<your .zpl URL>\n"
    "   or ?text=<urlencoded ^XA...^XZ> - add &token=<hub token>.\n"
                "2. Receipt + label together: POST /print/combo with\n"
                "   {\"receipt\":{\"pdf_base64\":...},\"label\":{\"text\":...}}\n"
                "   - both printers start at the same moment.\n"
                "3. Zebra Browser Print keeps 9100: the hub's JetDirect\n"
                "   listener auto-moves to 9101/9102 (its own ZPL printing\n"
                "   goes through the spooler and never needed 9100).\n"
                "The complete Laravel routes + controller + JS live in\n"
                "laravel/ and docs/LARAVEL-ZPL-PRINTING.md.\n"
                "Install the new advprint.py on the HUB PC and print.\n")
    if old_head not in start:
        if "QUICK NOTE ON v3.5.37 - THE URL-PRINT RELEASE" not in start:
            sys.exit("START-HERE.txt: header block not found")
        print("already START-HERE.txt (v3.5.37 note on top)")
    else:
      start = start.replace(old_head, new_head, 1)
    start = start.replace(
        "QUICK NOTE ON v3.5.36 - THE RAW-SPOOL FIX (\"argument 3:",
        "QUICK NOTE ON v3.5.36 (CARRIED) - THE RAW-SPOOL FIX (\"argument 3:",
        1)
    start = start.replace("AdvPrint-Pro-Setup-3.5.36.exe",
                          "AdvPrint-Pro-Setup-3.5.37.exe")
    with open(sh, "w", encoding="utf-8") as fh:
        fh.write(start)
    print("refreshed START-HERE.txt (v3.5.37 note on top)")

    # README.md - insert the v3.5.37 section before the 3.5.36 one
    rm = os.path.join(ROOT, "README.md")
    with open(rm, encoding="utf-8") as fh:
        readme = fh.read()
    anchor = "## What's new in v3.5.36 (THE RAW-SPOOL FIX"
    readme_done = anchor in readme or \
        "## What's new in v3.5.37 (THE URL-PRINT RELEASE" in readme
    if anchor not in readme and not readme_done:
        sys.exit("README.md: v3.5.36 section anchor not found")
    new_sec = None if readme_done else (
        "## What's new in v3.5.37 (THE URL-PRINT RELEASE - one URL prints\n"
        "a label, receipt + label print at the same time, Zebra Browser\n"
        "Print stops fighting over port 9100)\n"
        "\n"
        "With v3.5.36 the labels really print again (history shows\n"
        "PRINTED), so v3.5.37 builds the URL layer on top of the working\n"
        "base:\n"
        "\n"
        "- GET /print/zpl - ONE URL prints ONE label: hit\n"
        "  `http://<hub>:9235/print/zpl?text=<urlencoded ZPL>&token=...`\n"
        "  or `.../print/zpl?url=<a .zpl URL>&token=...` from a button,\n"
        "  a QR code, a Laravel redirect() or any web page. Instant by\n"
        "  default; `&printer=`, `&copies=`, `&queue=true`,\n"
        "  `&dedupe=false` supported; unknown printers answer 400 with\n"
        "  the installed list; the ?url= fetch reuses the pdf_url SSRF\n"
        "  guard (redirects re-guarded).\n"
        "- POST /print/combo - the lab receipt PDF and the ZPL label in\n"
        "  ONE request; both jobs print AT THE SAME TIME (each in its\n"
        "  own thread, queue mode off by default). JSON or multipart\n"
        "  (Laravel Http::attach). Both halves validated before one job\n"
        "  fires; the answer reports both job ids.\n"
        "- THE ZEBRA 9100 FIX - Zebra Browser Print listens on 9100 too;\n"
        "  the hub's JetDirect listener now auto-moves to 9101/9102\n"
        "  (raw_printer_fallback, default ON) instead of dying, /health\n"
        "  + the console show the ACTUAL port (raw_port_configured keeps\n"
        "  the configured one), the firewall helper opens the fallback\n"
        "  ports, and raw_printer_port 0 turns the listener off - the\n"
        "  hub's own label printing goes through the Windows spooler and\n"
        "  never needed 9100.\n"
        "- THE LARAVEL KIT - laravel/ ships config, routes,\n"
        "  AdvPrintController, a ZPL label builder, a browser JS helper\n"
        "  and a demo page; docs/LARAVEL-ZPL-PRINTING.md is the full\n"
        "  recipe book (button -> print, controller -> print, receipt +\n"
        "  label same time, .zpl file URLs, extension rule patterns).\n"
        "\n"
        "- Details: RELEASE-NOTES-v3.5.37.md.\n"
        "\n")
    if new_sec is not None:
        readme = readme.replace(anchor, new_sec + anchor, 1)
        with open(rm, "w", encoding="utf-8") as fh:
            fh.write(readme)
        print("bumped README.md (v3.5.37 section on top)")

    # docs/API.md - the example payload version
    sub(os.path.join(ROOT, "docs", "API.md"),
        '"version": "3.5.36"', '"version": "3.5.37"')

    # CHANGELOG.md - the v3.5.37 section on top
    cl = os.path.join(ROOT, "CHANGELOG.md")
    with open(cl, encoding="utf-8") as fh:
        changelog = fh.read()
    anchor = "## v3.5.36 - THE RAW-SPOOL FIX (2026-12-17)"
    cl_done = anchor in changelog or \
        "## v3.5.37 - THE URL-PRINT RELEASE (2026-12-17)" in changelog
    if anchor not in changelog and not cl_done:
        sys.exit("CHANGELOG.md: v3.5.36 anchor not found")
    new_sec = None if cl_done else (
        "## v3.5.37 - THE URL-PRINT RELEASE (2026-12-17)\n"
        "\n"
        "The owner: \"hor my any areare specific url to hit and print\n"
        "through zpl please jsujjext rule and js script laravel url and\n"
        "controller code how managed any where just click buton to print\n"
        "zpl ... some so when lab receipt print using specific pdf same\n"
        "time zpl to another print lavel same time ... zebra browser\n"
        "print driver not run same time 9100 prort used same time it\n"
        "create a probelm also also solvethis probelm\".\n"
        "\n"
        "After the 3.5.36 RAW-SPOOL FIX the labels really print (history\n"
        "shows PRINTED for #28-#31), so this release builds the URL\n"
        "layer on top of the WORKING base:\n"
        "\n"
        "- GET /print/zpl (+ /print/label, /api/print/zpl,\n"
        "  /api/print/label): ONE URL prints ONE ZPL label - ?text=\n"
        "  (urlencoded ^XA...^XZ) or ?url= (a .zpl / plain-text URL the\n"
        "  hub downloads, SAME SSRF guard as pdf_url, redirects\n"
        "  re-guarded) + &token= (query token - every GET endpoint\n"
        "  already accepts it) + &printer= / &title= / &copies= /\n"
        "  &priority= / &queue=true / &dedupe=false. Instant by default\n"
        "  (queue mode off, own thread); an unknown printer answers 400\n"
        "  with the installed list.\n"
        "- POST /print/combo (+ /api/print/combo): receipt PDF + ZPL\n"
        "  label in ONE request, BOTH printers at the SAME TIME (queue\n"
        "  mode off, own threads). JSON {receipt,label} or multipart\n"
        "  (Http::attach('pdf', $bytes) + label_* fields). Both halves\n"
        "  validated BEFORE one job fires; the answer carries both job\n"
        "  ids; one audit row keeps the pair together.\n"
        "- THE ZEBRA 9100 FIX: Zebra Browser Print listens on 9100 too -\n"
        "  whichever app started second lost the bind. The hub's\n"
        "  JetDirect listener now walks 9100 -> 9101 -> 9102\n"
        "  (raw_printer_fallback, default ON), /health reports the\n"
        "  ACTUAL port (raw_printer_port) next to the configured one\n"
        "  (raw_port_configured), the firewall helper opens the fallback\n"
        "  ports as well, and raw_printer_port 0 disables the listener -\n"
        "  the hub's own RAW/ZPL printing goes through the Windows\n"
        "  spooler and never used 9100.\n"
        "- THE LARAVEL KIT: laravel/ ships config/advprint.php,\n"
        "  routes/advprint.php, AdvPrintController, AdvPrintZpl (tube\n"
        "  label builder), advprint.js (browser helper), a demo blade\n"
        "  and README; docs/LARAVEL-ZPL-PRINTING.md is the full recipe\n"
        "  book. The extension version moves to 3.5.37 with the hub\n"
        "  (the features themselves are hub-side; the embedded\n"
        "  EXT_ZIP_B64 + signed CRX are rebuilt so the hub serves the\n"
        "  matching extension).\n\n")
    if new_sec is not None:
        changelog = changelog.replace(anchor, new_sec + anchor, 1)
        with open(cl, "w", encoding="utf-8") as fh:
            fh.write(changelog)
        print("bumped CHANGELOG.md (v3.5.37 section on top)")

    print("v3.5.37 bump complete")


if __name__ == "__main__":
    main()
