#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - HUB PATCH 3 (both advprint.py twins)
# The cumulative VERSION_NAME convention: every release keeps a
# one-line mention of the PREVIOUS release's features. The v3.5.14
# lead jumped straight to "KEEPS the v3.5.12" - insert the
# "KEEPS the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH" carry
# line (with the exact strings the v3.5.13 tests pin: ?raw=1,
# "view is locked", "Reprint button in the History tab").
# ============================================================
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")

CARRY = (
    'KEEPS the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH (GET '
    '/jobs/<id>/file?view=1 stays a LOCKED HTML viewer that can never '
    'feed paper by itself - ?raw=1 serves the original PDF inline '
    'without the lock, every print attempt answers \\"view is locked - '
    'this preview never prints. Use the Reprint button in the History '
    'tab.\\", and the History tab keeps its Refresh button) - ')


def main():
    src = open(UNIX, encoding="utf-8").read()
    anchor = ("the mDNS name and the re-copy path. KEEPS the v3.5.12 "
              "PAGE-TRIGGERED SILENT PRINT RATE LIMIT")
    c = src.count(anchor)
    if c != 1:
        sys.exit("PATCH3 FAIL: anchor %d times (want 1)" % c)
    out = src.replace(
        anchor,
        "the mDNS name and the re-copy path. " + CARRY +
        "KEEPS the v3.5.12 PAGE-TRIGGERED SILENT PRINT RATE LIMIT", 1)
    ast.parse(out)
    with open(UNIX, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(WIN, "w", encoding="utf-8") as fh:
        fh.write(out)
    a = open(UNIX, "rb").read()
    b = open(WIN, "rb").read()
    if a != b:
        sys.exit("PATCH3 FAIL: twins drifted")
    for probe in ("KEEPS the v3.5.13 HISTORY VIEW LOCK", "?raw=1",
                  "view is locked", "Reprint button in the History tab"):
        if probe not in out:
            sys.exit("PATCH3 FAIL: probe missing: %s" % probe)
    print("patch_3514_hub3: OK - both twins %d bytes identical" % len(a))


if __name__ == "__main__":
    main()
