#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.36 THE RAW-SPOOL FIX - release bump.

    python3 scripts/bump_3536.py

Idempotent: every replace asserts its expected hit count, so a
second run fails loudly instead of silently corrupting the notes.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIX_HEAD = (
    '("v3.5.36 (THE RAW-SPOOL FIX - WINDOWS RAW/ZPL LABELS NOW REALLY '
    'REACH THE SPOOLER - the owner: \\"#23 ... Sample label ZDesigner '
    'ZD230-203dpi ZPL RAW DEAD argument 3: TypeError: expected '
    'LP_c_void_p instance instead of pointer to DOCINFO1\\" - the '
    'reason column the 3.5.35 release put on every DEAD row exposed '
    'the REAL root cause: raw_print_windows declared '
    'StartDocPrinterW.argtypes = [c_void_p, DWORD, POINTER(c_void_p)] '
    'and then called StartDocPrinterW(h, 1, byref(DOCINFO1)) - ctypes '
    'rejects a byref(DOCINFO1) for an LP_c_void_p argtype AT CALL TIME '
    'with exactly that ArgumentError, so EVERY Windows RAW (ZPL / '
    'ESC/POS) job died in the SETUP phase before ONE byte reached the '
    'printer; the hub had already answered ok:true / status:\\"printing'
    '\\" (that only means the job was ACCEPTED - the worker prints '
    'after the response), so the labels never came out and the history '
    'showed DEAD. WHAT SHIPPED IN v3.5.36 - (1) THE PROTOTYPE: arg 3 '
    'is now POINTER(DOCINFO1) and DOCINFO1 declares real LPCWSTR '
    '(c_wchar_p) members assigned as Python strings so the struct owns '
    'its buffers (the old cast-to-c_void_p pattern stored raw '
    'addresses of TEMPORARY c_wchar_p objects - a use-after-free). '
    '(2) THE BELT-AND-BRACES GUARD: a winspool call rejected by ctypes '
    'in the SETUP phase (any future prototype mismatch) raises '
    'RawSpoolSetupError - retryable with the normal backoff, never a '
    'silent DEAD row. (3) THE REST OF THE 3.5.35 CONTRACT STANDS: '
    'setup-phase failures (printer not reachable / StartDocPrinter / '
    'StartPagePrinter) auto-retry 10 s / 20 s; mid-stream failures '
    '(bytes already flowing) keep the no-auto-retry dead-letter rule; '
    'WritePrinter verifies every byte. CARRIED: "')
CARRIED_HEAD = 'v3.5.35 (THE DEAD-HISTORY FIX - LABELS THAT FAILED IN A BUSY '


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
        sub(p, 'VERSION = "3.5.35"', 'VERSION = "3.5.36"')
        sub(p, 'VERSION_NAME = ("' + CARRIED_HEAD,
            'VERSION_NAME = ' + FIX_HEAD + '"' + CARRIED_HEAD)

    for p in guis:
        sub(p, 'VERSION = "3.5.35"', 'VERSION = "3.5.36"')

    # console.html first (the ONE UI source) - the embedded copy inside
    # the twins is refreshed afterwards by scripts/embed_console.py
    for p in consoles:
        sub(p, '<div class="v">v3.5.35</div>',
            '<div class="v">v3.5.36</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.35.zip',
            'AdvPrint-Pro-Extension-v3.5.36.zip')
        sub(p, '(BOOT.version || "3.5.35")', '(BOOT.version || "3.5.36")',
            count=3)

    for name in ("run_hub.bat", "run_hub.sh", "FIX-FIREWALL.bat"):
        p = os.path.join(ROOT, name)
        sub(p, "3.5.35", "3.5.36",
            count={"run_hub.bat": 3, "run_hub.sh": 2,
                   "FIX-FIREWALL.bat": 1}[name])

    nsi = os.path.join(ROOT, "installer", "setup.nsi")
    sub(nsi, "3.5.35", "3.5.36", count=7)

    # ---- the extension version surface (5 code surfaces + branding) ----
    ext = os.path.join(ROOT, "extension")
    sub(os.path.join(ext, "manifest.json"),
        '"version": "3.5.35",', '"version": "3.5.36",')
    sub(os.path.join(ext, "popup.html"), 'id="ver">v3.5.35<',
        'id="ver">v3.5.36<')
    sub(os.path.join(ext, "options.html"), '\u00b7 v3.5.35<',
        '\u00b7 v3.5.36<')
    sub(os.path.join(ext, "content", "api.js"),
        '_apVerFallback = "3.5.35"', '_apVerFallback = "3.5.36"')
    sub(os.path.join(ext, "background.js"), 'version: "3.5.35" })',
        'version: "3.5.36" })')
    i18n = os.path.join(ext, "i18n.js")
    sub(i18n, "Version 3.5.35 - AdvPrint Pro",
        "Version 3.5.36 - AdvPrint Pro")
    sub(i18n, "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.35 - AdvPrint Pro",
        "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.36 - AdvPrint Pro")
    sub(i18n, "/* AdvPrint Pro v3.5.35 - UI language",
        "/* AdvPrint Pro v3.5.36 - UI language")
    sub(os.path.join(ext, "options.js"),
        "/* AdvPrint Pro v3.5.35 - Options",
        "/* AdvPrint Pro v3.5.36 - Options")

    # VERSION.txt
    vt = os.path.join(ROOT, "VERSION.txt")
    with open(vt, "w", encoding="utf-8") as fh:
        fh.write("AdvPrint Pro (Advanced Printer) 3.5.36 - built 2026-12-17\n"
                 "by Bit Dream IT - Innovative Healthcare Solutions\n")
    print("wrote VERSION.txt (3.5.36)")

    # START-HERE.txt - new quick note on top, v3.5.35 note kept below
    sh = os.path.join(ROOT, "START-HERE.txt")
    with open(sh, encoding="utf-8") as fh:
        start = fh.read()
    old_head = ("AdvPrint Pro (Advanced Printer) v3.5.35 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n")
    new_head = ("AdvPrint Pro (Advanced Printer) v3.5.36 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n"
                "\n"
                "QUICK NOTE ON v3.5.36 - THE RAW-SPOOL FIX (\"argument 3:\n"
                "TypeError: expected LP_c_void_p instance instead of\n"
                "pointer to DOCINFO1\")\n"
                "The reason column we added in v3.5.35 exposed the REAL\n"
                "reason the ZPL labels showed DEAD: the hub's Windows RAW\n"
                "sender declared the StartDocPrinterW prototype with a\n"
                "generic void-pointer argument, so ctypes rejected the\n"
                "DOCINFO1 pointer AT CALL TIME - every RAW (ZPL / ESC/POS)\n"
                "job died BEFORE one byte reached the printer, while the\n"
                "hub had already answered ok:true (accepted). What\n"
                "changed: the prototype now takes a real DOCINFO1 pointer\n"
                "with proper wide-string members (the struct owns its\n"
                "buffers), and any future ctypes-rejected SETUP call is\n"
                "classified as setup-phase (auto-retry) instead of dying.\n"
                "Install the new advprint.py on the HUB PC and print -\n"
                "the labels come out and the history shows PRINTED.\n")
    if old_head not in start:
        sys.exit("START-HERE.txt: header block not found")
    start = start.replace(old_head, new_head, 1)
    start = start.replace(
        "QUICK NOTE ON v3.5.35 - THE DEAD-HISTORY FIX (\"in",
        "QUICK NOTE ON v3.5.35 (CARRIED) - THE DEAD-HISTORY FIX (\"in",
        1)
    start = start.replace("AdvPrint-Pro-Setup-3.5.35.exe",
                          "AdvPrint-Pro-Setup-3.5.36.exe")
    with open(sh, "w", encoding="utf-8") as fh:
        fh.write(start)
    print("bumped START-HERE.txt (new v3.5.36 note on top)")

    # README.md - insert the v3.5.36 section before the 3.5.35 one
    rm = os.path.join(ROOT, "README.md")
    with open(rm, encoding="utf-8") as fh:
        readme = fh.read()
    anchor = "## What's new in v3.5.35 (THE DEAD-HISTORY FIX"
    if anchor not in readme:
        sys.exit("README.md: v3.5.35 section anchor not found")
    new_sec = (
        "## What's new in v3.5.36 (THE RAW-SPOOL FIX - Windows RAW/ZPL\n"
        "labels now really reach the spooler)\n"
        "\n"
        "The reason column added in v3.5.35 finally showed WHY the\n"
        "labels died: \"argument 3: TypeError: expected LP_c_void_p\n"
        "instance instead of pointer to DOCINFO1\". The hub's Windows\n"
        "RAW sender called StartDocPrinterW with a generic void-pointer\n"
        "argument declaration, so ctypes rejected the DOCINFO1 pointer\n"
        "at call time - every RAW (ZPL / ESC/POS) job failed BEFORE one\n"
        "byte reached the printer, while the hub had already answered\n"
        "ok:true (that only means the job was ACCEPTED; the worker\n"
        "prints after the response). What changed:\n"
        "\n"
        "- THE PROTOTYPE: StartDocPrinterW arg 3 is now a real\n"
        "  POINTER(DOCINFO1) and DOCINFO1 carries real LPCWSTR members\n"
        "  assigned as Python strings - the struct owns its buffers\n"
        "  (the old cast-to-c_void_p pattern kept addresses of\n"
        "  TEMPORARY string objects: a use-after-free).\n"
        "- BELT-AND-BRACES: a winspool call rejected by ctypes in the\n"
        "  SETUP phase raises RawSpoolSetupError - retryable with the\n"
        "  normal backoff, never a silent DEAD row.\n"
        "- UNCHANGED: setup-phase failures auto-retry (10 s / 20 s);\n"
        "  mid-stream failures keep the no-auto-retry dead-letter rule;\n"
        "  WritePrinter verifies every byte.\n"
        "- The extension version moves to 3.5.36 with the hub (the fix\n"
        "  itself is hub-side).\n"
        "\n"
        "- Details: RELEASE-NOTES-v3.5.36.md.\n"
        "\n")
    readme = readme.replace(anchor, new_sec + anchor, 1)
    with open(rm, "w", encoding="utf-8") as fh:
        fh.write(readme)
    print("bumped README.md (v3.5.36 section on top)")

    # docs/API.md - the example payload version
    sub(os.path.join(ROOT, "docs", "API.md"),
        '"version": "3.5.35"', '"version": "3.5.36"')

    # CHANGELOG.md - the v3.5.36 section on top
    cl = os.path.join(ROOT, "CHANGELOG.md")
    with open(cl, encoding="utf-8") as fh:
        changelog = fh.read()
    anchor = "## v3.5.35 - THE DEAD-HISTORY FIX (2026-12-17)"
    if anchor not in changelog:
        sys.exit("CHANGELOG.md: v3.5.35 anchor not found")
    new_sec = (
        "## v3.5.36 - THE RAW-SPOOL FIX (2026-12-17)\n"
        "\n"
        "The owner: \"#23 2026-12-17 16:36:23 Sample label ZDesigner\n"
        "ZD230-203dpi ZPL RAW DEAD argument 3: TypeError: expected\n"
        "LP_c_void_p instance instead of pointer to DOCINFO1\".\n"
        "\n"
        "The reason column the v3.5.35 release put on every DEAD row\n"
        "exposed the REAL root cause: `raw_print_windows` declared\n"
        "`StartDocPrinterW.argtypes = [c_void_p, DWORD,\n"
        "POINTER(c_void_p)]` and then called `StartDocPrinterW(h, 1,\n"
        "byref(DOCINFO1))`. ctypes rejects a byref(DOCINFO1) for an\n"
        "LP_c_void_p argtype AT CALL TIME with exactly that\n"
        "ArgumentError - so EVERY Windows RAW (ZPL / ESC/POS) job died\n"
        "in the SETUP phase before ONE byte reached the printer. The\n"
        "hub had already answered ok:true / status:\"printing\" (that\n"
        "only means the job was ACCEPTED - the worker prints after the\n"
        "response), so the labels never came out and the history showed\n"
        "DEAD.\n"
        "\n"
        "- THE PROTOTYPE: arg 3 is now POINTER(DOCINFO1) and DOCINFO1\n"
        "  declares real LPCWSTR (c_wchar_p) members assigned as Python\n"
        "  strings so the struct owns its buffers (the old\n"
        "  cast-to-c_void_p pattern stored raw addresses of TEMPORARY\n"
        "  c_wchar_p objects - a use-after-free).\n"
        "- THE BELT-AND-BRACES GUARD: a winspool call rejected by\n"
        "  ctypes in the SETUP phase (any future prototype mismatch)\n"
        "  raises RawSpoolSetupError - retryable with the normal\n"
        "  backoff, never a silent DEAD row.\n"
        "- THE REST OF THE 3.5.35 CONTRACT STANDS: setup-phase failures\n"
        "  (printer not reachable / StartDocPrinter / StartPagePrinter)\n"
        "  auto-retry 10 s / 20 s; mid-stream failures (bytes already\n"
        "  flowing) keep the no-auto-retry dead-letter rule;\n"
        "  WritePrinter verifies every byte.\n"
        "- The extension version moves to 3.5.36 with the hub (the fix\n"
        "  itself is hub-side; the embedded EXT_ZIP_B64 + signed CRX\n"
        "  are rebuilt so the hub serves the matching extension).\n\n")
    changelog = changelog.replace(anchor, new_sec + anchor, 1)
    with open(cl, "w", encoding="utf-8") as fh:
        fh.write(changelog)
    print("bumped CHANGELOG.md (v3.5.36 section on top)")

    print("bump_3536: DONE")


if __name__ == "__main__":
    main()
