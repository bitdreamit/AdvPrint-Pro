#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.34 THE CENTER STATUS FIX - release bump.

Targeted version-bump + release-note placement for the v3.5.34
release ("hub offline show but print work - it show status off
127.0.0.1 but it connected enterpchub, option not goes ceter pc
view"). Run from the tree root:

    python3 scripts/bump_3534.py

Idempotent: every replace asserts its expected hit count, so a
second run fails loudly instead of silently corrupting the notes.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIX_HEAD = (
    '("v3.5.34 (CENTER STATUS FIX - THE POPUP SAID HUB OFFLINE WHILE '
    'PRINTING WORKED THROUGH THE CENTER HUB - the owner: \\"hub offline '
    'show but print work, i think it show status off 127.0.0.1 but it '
    'connected enterpchub, option not goes ceter pc view\\" - WHAT '
    'SHIPPED IN v3.5.34 - (1) THE ACTIVE-HUB STATUS: hubStatus now '
    'probes the ACTIVE hub (the SAME self/center ladder the printing '
    'uses) instead of always probing 127.0.0.1:9235 - a child PC '
    'printing through the center hub shows CONNECTED (center hub) with '
    "the center's own version, and the offline banner + hint name the "
    'CENTER hub with the fix on THAT PC (start AdvPrint Pro there + '
    'FIX-FIREWALL.bat). (2) THE OPTIONS PAGE FOLLOWS THE ACTIVE HUB: '
    'the hub address row is always visible again (it was display:none '
    'forever), the page resolves the ACTIVE hub via hubState, Use this '
    'hub runs the SAME pairing handshake as the popup Setup panel '
    '(loopback = This PC hub, LAN address = the center + centerToken), '
    'the token lands in the RIGHT field (token vs centerToken) and the '
    "center hub's console opens in a new tab. (3) THE CACHE + SYNC "
    'FIX: config changes written from outside the background now '
    'invalidate the config cache + probe cache (a hub switch reaches '
    'the print path without a service-worker restart); the rules '
    'mirror, ext_prefs sync and extension update checks follow the '
    'ACTIVE hub; token auto-heal + tokenDetect heal the ACTIVE hub\'s '
    'own token field (loopback-guarded). (4) THE HUB-SERVED EXTENSION '
    'REBUILT: EXT_ZIP_B64 + the signed CRX (same extension ID) now '
    'carry 3.5.34, so child PCs pulling the extension from the center '
    'hub get the fix. CARRIED: "')
CARRIED_HEAD = 'v3.5.33 (THE COMPLETE BASE - THE WORKING 3.5.25 TREE'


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
        sub(p, 'VERSION = "3.5.33"', 'VERSION = "3.5.34"')
        sub(p, 'VERSION_NAME = ("' + CARRIED_HEAD,
            'VERSION_NAME = ' + FIX_HEAD + '"' + CARRIED_HEAD)
        sub(p, '<div class="v">v3.5.33</div>',
            '<div class="v">v3.5.34</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.33.zip',
            'AdvPrint-Pro-Extension-v3.5.34.zip')
        sub(p, '(BOOT.version || "3.5.33")', '(BOOT.version || "3.5.34")',
            count=3)

    for p in guis:
        sub(p, 'VERSION = "3.5.33"', 'VERSION = "3.5.34"')

    for p in consoles:
        sub(p, '<div class="v">v3.5.33</div>',
            '<div class="v">v3.5.34</div>')
        sub(p, 'AdvPrint-Pro-Extension-v3.5.33.zip',
            'AdvPrint-Pro-Extension-v3.5.34.zip')
        sub(p, '(BOOT.version || "3.5.33")', '(BOOT.version || "3.5.34")',
            count=3)

    for name in ("run_hub.bat", "run_hub.sh", "FIX-FIREWALL.bat"):
        p = os.path.join(ROOT, name)
        sub(p, "3.5.33", "3.5.34",
            count={"run_hub.bat": 3, "run_hub.sh": 2,
                   "FIX-FIREWALL.bat": 1}[name])

    nsi = os.path.join(ROOT, "installer", "setup.nsi")
    sub(nsi, "3.5.33", "3.5.34", count=7)

    # VERSION.txt
    vt = os.path.join(ROOT, "VERSION.txt")
    with open(vt, "w", encoding="utf-8") as fh:
        fh.write("AdvPrint Pro (Advanced Printer) 3.5.34 - built 2026-12-09\n"
                 "by Bit Dream IT - Innovative Healthcare Solutions\n")
    print("wrote VERSION.txt (3.5.34)")

    # START-HERE.txt - new quick note on top, v3.5.33 note kept below
    sh = os.path.join(ROOT, "START-HERE.txt")
    with open(sh, encoding="utf-8") as fh:
        start = fh.read()
    old_head = ("AdvPrint Pro (Advanced Printer) v3.5.33 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n")
    new_head = ("AdvPrint Pro (Advanced Printer) v3.5.34 - START HERE\n"
                "====================================================\n"
                "by Bit Dream IT - Innovative Healthcare Solutions\n"
                "\n"
                "QUICK NOTE ON v3.5.34 - THE CENTER STATUS FIX (\"hub\n"
                "offline show but print work\")\n"
                "The extension showed HUB OFFLINE in the popup while\n"
                "every job printed fine through the center hub: the\n"
                "status probe always asked 127.0.0.1:9235 (this PC's\n"
                "hub) instead of the hub the printing actually uses.\n"
                "What changed: the popup status follows the ACTIVE hub\n"
                "(this PC's hub OR the center), the offline banner\n"
                "names the CENTER hub with the fix on THAT PC (start\n"
                "AdvPrint Pro there + FIX-FIREWALL.bat on that PC), the\n"
                "Options page follows the active hub too (the hub\n"
                "address row is visible again, Use this hub runs the\n"
                "same pairing handshake as the popup, the center hub's\n"
                "console opens automatically), and the rules mirror /\n"
                "prefs sync / update checks follow the active hub.\n"
                "UPDATE BOTH SIDES: the hub zip here AND the extension\n"
                "on the child PCs (chrome://extensions > Load unpacked,\n"
                "or the ZIP way from the center hub's /extension page).\n")
    if old_head not in start:
        sys.exit("START-HERE.txt: header block not found")
    start = start.replace(old_head, new_head, 1)
    start = start.replace(
        "QUICK NOTE ON v3.5.33 - THE COMPLETE BASE + THE SIGNING KEY AGAIN",
        "QUICK NOTE ON v3.5.33 (CARRIED) - THE COMPLETE BASE + THE SIGNING KEY AGAIN",
        1)
    start = start.replace("AdvPrint-Pro-Setup-3.5.33.exe",
                          "AdvPrint-Pro-Setup-3.5.34.exe")
    with open(sh, "w", encoding="utf-8") as fh:
        fh.write(start)
    print("bumped START-HERE.txt (new v3.5.34 note on top)")

    # README.md - insert the v3.5.34 section before the 3.5.33 one
    rm = os.path.join(ROOT, "README.md")
    with open(rm, encoding="utf-8") as fh:
        readme = fh.read()
    anchor = "## What's new in v3.5.33 (THE COMPLETE BASE"
    if anchor not in readme:
        sys.exit("README.md: v3.5.33 section anchor not found")
    new_sec = (
        "## What's new in v3.5.34 (THE CENTER STATUS FIX - the popup said\n"
        "HUB OFFLINE while printing worked through the center hub)\n"
        "\n"
        "Root cause: the popup status probe always asked 127.0.0.1:9235\n"
        "(this PC's hub) and, with Share Send off, answered with that\n"
        "result alone - so a child PC printing through the CENTER hub\n"
        "showed \"Hub offline - jobs are saved and will retry\" while\n"
        "every job printed fine on the center. What changed:\n"
        "\n"
        "- `hubStatus` probes the ACTIVE hub (the same self/center ladder\n"
        "  the printing uses); the popup names the center hub when IT is\n"
        "  the offline one (start AdvPrint Pro on THAT PC +\n"
        "  FIX-FIREWALL.bat).\n"
        "- The Options page follows the ACTIVE hub: the hub address row\n"
        "  is always visible again (it was display:none), \"Use this\n"
        "  hub\" runs the same pairing handshake as the popup (loopback =\n"
        "  this PC's hub, LAN address = the center + centerToken), and\n"
        "  the center hub's console opens automatically.\n"
        "- Config changes written from the options page now invalidate\n"
        "  the background's config + probe caches instantly (a hub\n"
        "  switch reaches the print path without a browser restart).\n"
        "- Rules mirror, ext_prefs sync and extension update checks\n"
        "  follow the ACTIVE hub; token auto-heal + tokenDetect heal the\n"
        "  ACTIVE hub's own token field (loopback-guarded).\n"
        "- The hub-served extension ZIP + signed CRX are rebuilt from\n"
        "  this tree (same extension ID, version 3.5.34).\n"
        "\n"
        "- Details: RELEASE-NOTES-v3.5.34.md.\n"
        "\n")
    readme = readme.replace(anchor, new_sec + anchor, 1)
    with open(rm, "w", encoding="utf-8") as fh:
        fh.write(readme)
    print("bumped README.md (v3.5.34 section on top)")

    # docs/API.md - the example payload version
    sub(os.path.join(ROOT, "docs", "API.md"),
        '"version": "3.5.33"', '"version": "3.5.34"')

    print("bump_3534: DONE")


if __name__ == "__main__":
    main()
