#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - de-pin part 2 for 3.5.29: the carried version
# SPOTS (the console hub-version tile + the extension zip name,
# the i18n brand lines, the popup header comment) ride the
# CURRENT release - the established "console blanket" pattern
# (fix_3527_pins.py did the same 3.5.26 -> 3.5.27 blanket).
# The embedded console + extension zip are re-embedded after.
# ============================================================
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V_OLD, V_NEW = "3.5.28", "3.5.29"


def blanket(path):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(V_OLD)
    assert n > 0, "%s: no %s stamps" % (path, V_OLD)
    t = t.replace(V_OLD, V_NEW)
    io.open(path, "w", encoding="utf-8").write(t)
    print("  %-44s ok (%d stamps)" % (os.path.relpath(path, ROOT), n))


def main():
    print("== de-pin 2: the carried version spots -> 3.5.29 ==")
    blanket(os.path.join(ROOT, "tool", "unix", "hub", "console.html"))
    blanket(os.path.join(ROOT, "extension", "i18n.js"))
    blanket(os.path.join(ROOT, "extension", "popup.html"))

    # the console changed -> re-embed the console + the extension zip
    r = subprocess.run([sys.executable,
                        os.path.join(HERE, "embed_console.py")],
                       check=True, capture_output=True, text=True)
    print("  embed_console.py: OK")

    # verify the exact carried pins
    con = io.open(os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
                  encoding="utf-8").read()
    assert ('<div class="stat"><div class="d">hub</div>'
            '<div class="v">v%s</div>' % V_NEW) in con
    assert ('<div class="v">v%s</div>' % V_NEW) in con
    assert ("AdvPrint-Pro-Extension-v%s.zip" % V_NEW) in con
    i18n = io.open(os.path.join(ROOT, "extension", "i18n.js"),
                   encoding="utf-8").read()
    assert ("Version %s - AdvPrint Pro" % V_NEW) in i18n
    assert ("সংস্করণ %s - AdvPrint Pro" % V_NEW) in i18n
    assert i18n.count("Version " + V_NEW) == 1
    assert i18n.count(V_NEW) >= 3
    ph = io.open(os.path.join(ROOT, "extension", "popup.html"),
                 encoding="utf-8").read()
    assert ("AdvPrint Pro v%s" % V_NEW) in ph
    print("  carried pins verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
