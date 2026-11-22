#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - HUB PATCH 4 (both advprint.py twins)
# Name the REAL config keys in the VERSION_NAME lead so support
# transcripts can grep them: share_ip_lock / share_ip_history.
# ============================================================
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")

PAIRS = [
    ("(1) SHARE IP LOCK: pin this PC's static IP",
     "(1) SHARE IP LOCK (share_ip_lock): pin this PC's static IP"),
    ("(share_last_ip + a last-8 ring in config.json)",
     "(share_last_ip + the last-8 share_ip_history ring in config.json)"),
]


def main():
    src = open(UNIX, encoding="utf-8").read()
    for old, new in PAIRS:
        c = src.count(old)
        if c != 1:
            sys.exit("PATCH4 FAIL: anchor %d times (want 1): %.80s"
                     % (c, old))
        src = src.replace(old, new, 1)
    ast.parse(src)
    with open(UNIX, "w", encoding="utf-8") as fh:
        fh.write(src)
    with open(WIN, "w", encoding="utf-8") as fh:
        fh.write(src)
    a = open(UNIX, "rb").read()
    b = open(WIN, "rb").read()
    if a != b:
        sys.exit("PATCH4 FAIL: twins drifted")
    text = a.decode("utf-8")
    for probe in ("LOCK (share_ip_lock): pin",
                  "share_ip_history ring in config.json"):
        if probe not in text:
            sys.exit("PATCH4 FAIL: probe missing: %s" % probe)
    print("patch_3514_hub4: OK - both twins %d bytes identical" % len(a))


if __name__ == "__main__":
    main()
