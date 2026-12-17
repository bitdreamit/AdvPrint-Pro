#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.35 THE DEAD-HISTORY FIX - release bump.

Targeted version-bump + release-note placement for the v3.5.35
release ("in history it show Dead" - the hub history showed Sample
label / Sample label-reprint jobs as DEAD while the label workflow
kept printing). Run from the tree root:

    python3 scripts/bump_3535.py

Idempotent: every replace asserts its expected hit count, so a
second run fails loudly instead of silently corrupting the notes.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIX_HEAD = (
    '("v3.5.35 (THE DEAD-HISTORY FIX - LABELS THAT FAILED IN A BUSY '
    'MOMENT NOW RETRY INSTEAD OF DYING - + THE REAL REASON ON EVERY '
    'DEAD ROW - fresh clean base carried from the 3.5.34 release, the '
    'owner: \\"in history it show Dead\\" - the hub history showed '
    '#19/#20/#21 as DEAD (Sample label / Sample label-reprint jobs to '
    'the ZDesigner ZD230) while the label workflow kept printing - '
    'WHAT SHIPPED IN v3.5.35 - (1) THE SETUP-PHASE AUTO-RETRY: a RAW '
    'send that the Windows print spooler refused in the SETUP phase '
    '(printer not reachable / StartDocPrinter / StartPagePrinter) '
    'never handed ONE byte to the printer, so auto-retrying cannot '
    'duplicate a label - these failures now raise RawSpoolSetupError '
    'and get the normal exponential backoff (retry_base_seconds: '
    '10 s / 20 s) instead of dead-lettering on the first hiccup; a '
    'busy spooler or driver moment self-heals and the history shows '
    'PRINTED. (2) THE REAL REASON ON EVERY ROW: the ONE-UI history '
    'table shows the stored error text right under the status chip '
    '(dead / failed / held / retrying rows) and the classic console '
    'history shows it next to the status - \\"Dead\\" never arrives '
    'without its reason again (the exact winspool error code says WHY '
    'the send was refused). (3) THE SHORT-WRITE GUARD: WritePrinter '
    'now verifies the spooler accepted EVERY byte (a short write '
    'fails loudly with \\"accepted only N of M bytes\\" instead of '
    'silently reporting a printed label). (4) MID-STREAM FAILURES '
    'KEEP THE NO-AUTO-RETRY RULE: a WritePrinter failure or a '
    'no-answer timeout may already hold part of the label, so those '
    'keep landing in the dead-letter list (one Reprint click reprints '
    'on purpose) - now WITH the reason visible on the row. '
    'CARRIED: "')
CARRIED_HEAD = 'v3.5.34 (CENTER STATUS FIX - THE POPUP SAID HUB OFFLINE'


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
        sub(p, 'VERSION = "3.5.34"', 'VERSION = "3.5.35"')
        sub(p, 'VERSION_NAME = ("' + CARRIED_HEAD,
            'VERSION_NAME = ' + FIX_HEAD + '"' + CARRIED_HEAD)
        sub(p, '<div class="v">v3.5.34</div>',
            '<div class="v">v3.5.35</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.34.zip',
            'AdvPrint-Pro-Extension-v3.5.35.zip')
        sub(p, '(BOOT.version || "3.5.34")', '(BOOT.version || "3.5.35")',
            count=3)

    for p in guis:
        sub(p, 'VERSION = "3.5.34"', 'VERSION = "3.5.35"')

    for p in consoles:
        sub(p, '<div class="v">v3.5.34</div>',
            '<div class="v">v3.5.35</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.34.zip',
            'AdvPrint-Pro-Extension-v3.5.35.zip')
        sub(p, '(BOOT.version || "3.5.34")', '(BOOT.version || "3.5.35")',
            count=3)

    for name in ("run_hub.bat", "run_hub.sh", "FIX-FIREWALL.bat"):
        p = os.path.join(ROOT, name)
        sub(p, "3.5.34", "3.5.35",
            count={"run_hub.bat": 3, "run_hub.sh": 2,
                   "FIX-FIREWALL.bat": 1}[name])

    nsi = os.path.join(ROOT, "installer", "setup.nsi")
    sub(nsi, "3.5.34", "3.5.35", count=7)

    # ---- the extension version surface (5 code surfaces + branding) ----
    ext = os.path.join(ROOT, "extension")
    sub(os.path.join(ext, "manifest.json"),
        '"version": "3.5.34",', '"version": "3.5.35",')
    sub(os.path.join(ext, "popup.html"), 'id="ver">v3.5.34<',
        'id="ver">v3.5.35<')
    sub(os.path.join(ext, "options.html"), '\u00b7 v3.5.34<',
        '\u00b7 v3.5.35<')
    sub(os.path.join(ext, "content", "api.js"),
        '_apVerFallback = "3.5.34"', '_apVerFallback = "3.5.35"')
    sub(os.path.join(ext, "background.js"), 'version: "3.5.34" })',
        'version: "3.5.35" })')
    i18n = os.path.join(ext, "i18n.js")
    sub(i18n, "Version 3.5.34 - AdvPrint Pro",
        "Version 3.5.35 - AdvPrint Pro")
    sub(i18n, "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.34 - AdvPrint Pro",
        "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.35 - AdvPrint Pro")
    sub(i18n, "/* AdvPrint Pro v3.5.34 - UI language",
        "/* AdvPrint Pro v3.5.35 - UI language")
    sub(os.path.join(ext, "options.js"),
        "/* AdvPrint Pro v3.5.34 - Options",
        "/* AdvPrint Pro v3.5.35 - Options")

    # VERSION.txt
    vt = os.path.join(ROOT, "VERSION.txt")
    with open(vt, "w", encoding="utf-8") as fh:
        fh.write("AdvPrint Pro (Advanced Printer) 3.5.35 - built 2026-12-17\n"
                 "by Bit Dream IT - Innovative Healthcare Solutions\n")
    print("wrote VERSION.txt (3.5.35)")

    # START-HERE.txt - new quick note on top, v3.5.34 note kept below
    sh = os.path.join(ROOT, "START-HERE.txt")
    with open(sh, encoding="utf-8") as fh:
        start = fh.read()
    old_head = ("AdvPrint Pro (Advanced Printer) v3.5.34 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n")
    new_head = ("AdvPrint Pro (Advanced Printer) v3.5.35 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n"
                "\n"
                "QUICK NOTE ON v3.5.35 - THE DEAD-HISTORY FIX (\"in\n"
                "history it show Dead\")\n"
                "The hub history showed Sample label / Sample\n"
                "label-reprint jobs as DEAD while the labels kept\n"
                "printing: a RAW send that the Windows print spooler\n"
                "refused in the SETUP phase (printer not reachable /\n"
                "StartDocPrinter / StartPagePrinter) never handed ONE\n"
                "byte to the printer - so auto-retrying cannot duplicate\n"
                "a label - but the hub dead-lettered RAW jobs on the\n"
                "FIRST hiccup anyway, and the row never said WHY.\n"
                "What changed: setup-phase RAW failures now retry with\n"
                "the normal backoff (10 s / 20 s) and the history shows\n"
                "PRINTED; the ONE-UI + classic history rows show the\n"
                "stored error text right under the status (\"Dead\" never\n"
                "arrives without its reason again); WritePrinter verifies\n"
                "every byte (short writes fail loudly). Mid-stream\n"
                "failures (bytes already flowing) keep the no-auto-retry\n"
                "rule - one Reprint click reprints them on purpose.\n"
                "HUB-SIDE FIX: replace advprint.py on the hub PC (start\n"
                "it again) - the extension only picked up the version.\n")
    if old_head not in start:
        sys.exit("START-HERE.txt: header block not found")
    start = start.replace(old_head, new_head, 1)
    start = start.replace(
        "QUICK NOTE ON v3.5.34 - THE CENTER STATUS FIX (\"hub",
        "QUICK NOTE ON v3.5.34 (CARRIED) - THE CENTER STATUS FIX (\"hub",
        1)
    start = start.replace("AdvPrint-Pro-Setup-3.5.34.exe",
                          "AdvPrint-Pro-Setup-3.5.35.exe")
    with open(sh, "w", encoding="utf-8") as fh:
        fh.write(start)
    print("bumped START-HERE.txt (new v3.5.35 note on top)")

    # README.md - insert the v3.5.35 section before the 3.5.34 one
    rm = os.path.join(ROOT, "README.md")
    with open(rm, encoding="utf-8") as fh:
        readme = fh.read()
    anchor = "## What's new in v3.5.34 (THE CENTER STATUS FIX"
    if anchor not in readme:
        sys.exit("README.md: v3.5.34 section anchor not found")
    new_sec = (
        "## What's new in v3.5.35 (THE DEAD-HISTORY FIX - labels that\n"
        "failed in a busy moment now retry instead of dying)\n"
        "\n"
        "The hub history showed Sample label / Sample label-reprint\n"
        "jobs as DEAD while the label workflow kept printing. Root\n"
        "cause: RAW (ZPL/ESC/POS) jobs never auto-retried - by design\n"
        "for MID-STREAM failures (the label may be half-printed), but\n"
        "the rule also caught SETUP-PHASE failures (printer not\n"
        "reachable / StartDocPrinter / StartPagePrinter) where NOT ONE\n"
        "byte reached the printer, so a busy spooler or driver moment\n"
        "dead-lettered three labels in a row - and the row never said\n"
        "why. What changed:\n"
        "\n"
        "- SETUP-PHASE RAW failures raise RawSpoolSetupError and get\n"
        "  the normal exponential backoff (10 s / 20 s) - the job\n"
        "  self-heals and the history shows PRINTED. Nothing was ever\n"
        "  sent, so retrying cannot duplicate a label.\n"
        "- MID-STREAM failures (WritePrinter errors, no-answer\n"
        "  timeouts) keep the no-auto-retry dead-letter rule - one\n"
        "  Reprint click reprints them on purpose.\n"
        "- THE REASON ON EVERY ROW: the ONE-UI history table shows the\n"
        "  stored error text under the status chip (dead / failed /\n"
        "  held / retrying rows); the classic console history shows it\n"
        "  next to the status. \"Dead\" never arrives without its\n"
        "  reason again.\n"
        "- SHORT-WRITE GUARD: WritePrinter verifies the spooler\n"
        "  accepted every byte; a short write fails loudly.\n"
        "- The extension version moves to 3.5.35 with the hub (the\n"
        "  fix itself is hub-side).\n"
        "\n"
        "- Details: RELEASE-NOTES-v3.5.35.md.\n"
        "\n")
    readme = readme.replace(anchor, new_sec + anchor, 1)
    with open(rm, "w", encoding="utf-8") as fh:
        fh.write(readme)
    print("bumped README.md (v3.5.35 section on top)")

    # docs/API.md - the example payload version
    sub(os.path.join(ROOT, "docs", "API.md"),
        '"version": "3.5.34"', '"version": "3.5.35"')

    print("bump_3535: DONE")


if __name__ == "__main__":
    main()
