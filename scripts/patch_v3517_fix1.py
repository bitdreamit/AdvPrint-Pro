#!/usr/bin/env python3
"""AdvPrint Pro v3.5.17 - fix-up pass 1 for the HIDE PRINTERS engine.

Two refinements found by the lock tests:

  1. printer_hide_preset() reported every MATCHING virtual printer
     even when the 64-name cap stopped it midway - now the report
     says exactly what THIS call hid (the cap wins over the report).
  2. the CLI printer-hide / printer-show branches now run
     db_init() + init_config() first (the cmd_port pattern): a bare
     CLI run starts with the DEFAULT config and writing it back
     would clobber the existing config.json (token, printer_groups
     and the already-hidden printers silently reset).

patch_v3517_hideprinters.py carries the same fixed code for fresh
replays; this script upgrades a tree that already ran the original.
"""
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADV_UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
ADV_WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                       "advprint.py")


def die(msg):
    sys.exit("patch_v3517_fix1: " + msg)


def patch(relpath, pairs):
    p = os.path.join(ROOT, *relpath.split("/"))
    text = io.open(p, encoding="utf-8").read()
    dirty = False
    for old, new in pairs:
        if new in text:
            continue
        n = text.count(old)
        if n != 1:
            die("%s: anchor must appear exactly once (%d found): %r..."
                % (relpath, n, old[:90]))
        text = text.replace(old, new, 1)
        dirty = True
    if dirty:
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-44s OK" % relpath)
    else:
        print("  %-44s already OK" % relpath)


ADV_FIXES = [
    # ---- 1. honest preset report ----
    ('''    Names that are already hidden are reported separately.
    Returns (hidden_now, already_hidden)."""
    hits, skipped = [], []
    try:
        names = list_printers()
    except Exception:
        names = []
    already = set(hidden_printers())
    for n in names:
        if re.search(r"pdf|xps|onenote|fax", str(n), re.I):
            (skipped if n in already else hits).append(n)
    for n in hits:
        cur = hidden_printers()
        if len(cur) >= PRINTERS_HIDDEN_MAX:
            break
        cur.append(n)
        CFG["printers_hidden"] = cur
    if hits:''',
     '''    Names that are already hidden are reported separately.
    Returns (hidden_now, already_hidden) - hidden_now reports
    EXACTLY what this call hid (the HARD cap 64 wins over the
    report, never the other way round)."""
    hits, skipped = [], []
    try:
        names = list_printers()
    except Exception:
        names = []
    already = set(hidden_printers())
    for n in names:
        if re.search(r"pdf|xps|onenote|fax", str(n), re.I):
            if n in already:
                skipped.append(n)
                continue
            cur = hidden_printers()
            if len(cur) >= PRINTERS_HIDDEN_MAX:
                break             # the HARD cap wins - report honestly
            cur.append(n)
            CFG["printers_hidden"] = cur
            hits.append(n)
    if hits:'''),

    # ---- 2. the CLI loads the EXISTING config first ----
    ('''        elif cmd == "printer-hide":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/hide
            if len(args) < 2:''',
     '''        elif cmd == "printer-hide":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/hide.
            # db_init() + init_config() FIRST (the cmd_port pattern) -
            # a bare CLI run starts with the DEFAULT config, and
            # writing it back would clobber the existing config.json
            # (the token, printer_groups and the already-hidden
            # printers would be silently reset).
            db_init()
            init_config()
            if len(args) < 2:'''),
    ('''        elif cmd == "printer-show":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/show
            if len(args) < 2:''',
     '''        elif cmd == "printer-show":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/show
            db_init()
            init_config()          # load the EXISTING config.json first
            if len(args) < 2:'''),
]


def main():
    print("== AdvPrint Pro v3.5.17 - HIDE PRINTERS fix pass 1 ==")
    patch("tool/unix/hub/advprint.py", ADV_FIXES)
    shutil.copyfile(ADV_UNIX, ADV_WIN)
    print("  twin mirrored (advprint.py)")
    # the console did not change - re-embed only re-syncs the copy
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")
    import ast
    import filecmp
    for f in (ADV_UNIX, ADV_WIN):
        ast.parse(io.open(f, encoding="utf-8").read())
    assert filecmp.cmp(ADV_UNIX, ADV_WIN, shallow=False), "twins drifted"
    print("== patch_v3517_fix1 OK ==")


if __name__ == "__main__":
    main()
