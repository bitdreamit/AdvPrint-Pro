#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.35 release packaging.

    python3 scripts/package_3535.py

1. writes MANIFEST-3.5.35.txt (every file of the source tree with its
   size - build intermediates excluded, the manifest itself excluded
   from the count),
2. packs AdvPrint-Pro-3.5.35-src.zip (top folder AdvPrint-Pro-3.5.35/,
   same composition as the 3.5.34 source zip: no dist/, no installer
   staging, no caches, the CURRENT release manifest only),
3. packs AdvPrint-Pro-Extension-3.5.35.zip (the unpacked extension,
   manifest.json at the zip root - the same shape the hub serves at
   /extension/advprint-pro-extension.zip).

Deliverables land in ../../download (sibling of the tree root).
"""
import io
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.normpath(os.path.join(ROOT, "..", "..", "download"))
V = "3.5.35"
TOP = "AdvPrint-Pro-" + V
MANIFEST = "MANIFEST-%s.txt" % V

SKIP_DIRS = {"dist", "stage", ".pytest_cache", "__pycache__",
             ".git", ".idea", ".vscode"}
SKIP_FILES = {MANIFEST, "MANIFEST-3.5.34.txt"}

STORY = """AdvPrint Pro (Advanced Printer) v3.5.35 - COMPLETE SOURCE MANIFEST
by Bit Dream IT - Innovative Healthcare Solutions

This file lists EVERY file in the v3.5.35 source tree (the manifest
file itself ships in the zip on top of this count). After extracting
the source zip you can compare: the number of files and the total
size must match. If anything on this list is missing from your local
tree, the build will tell you its exact name - re-extract the full
source zip. (Build intermediates - dist/, installer/stage/, caches -
are excluded: build-all.py regenerates them.)

v3.5.35 - THE DEAD-HISTORY FIX ("in history it show Dead" - #19/#20
Sample label, #21 Sample label-reprint to the ZDesigner ZD230 showed
DEAD while the label workflow kept printing). WHAT SHIPPED:
(1) THE SETUP-PHASE AUTO-RETRY - a RAW send the Windows print
spooler refused in the SETUP phase (printer not reachable /
StartDocPrinter / StartPagePrinter) never handed ONE byte to the
printer, so auto-retrying cannot duplicate a label - those failures
now raise RawSpoolSetupError and get the normal exponential backoff
(10 s / 20 s) instead of dead-lettering on the first hiccup; a busy
spooler or driver moment self-heals and the history shows PRINTED.
(2) THE REAL REASON ON EVERY ROW - the ONE-UI history table shows
the stored error text right under the status chip (dead / failed /
held / retrying rows) and the classic console history shows it next
to the status; "Dead" never arrives without its reason again.
(3) THE SHORT-WRITE GUARD - WritePrinter verifies the spooler
accepted EVERY byte; a short write fails loudly.
(4) MID-STREAM FAILURES KEEP THE NO-AUTO-RETRY RULE - WritePrinter
errors and no-answer timeouts still land in the dead-letter list
(one Reprint click reprints them on purpose), now with the reason
visible on the row.
(5) CARRIED - the whole 3.5.34 THE CENTER STATUS FIX release (the
popup + Options follow the ACTIVE hub) and every older feature,
untouched. The hub twins are byte-identical.

Files below: count, then every path with its size in bytes.
"""


def collect():
    files = []
    for root, dirs, names in os.walk(ROOT):
        rel_root = os.path.relpath(root, ROOT)
        parts = [] if rel_root == "." else rel_root.split(os.sep)
        dirs[:] = sorted(d for d in dirs
                         if not (set(parts) | {d}) & SKIP_DIRS
                         or d in ("stage",) and False)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(names):
            if name in SKIP_FILES or name == MANIFEST:
                continue
            full = os.path.join(root, name)
            if not os.path.isfile(full):
                continue
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            files.append((rel, os.path.getsize(full)))
    return files


def write_manifest(files):
    total = sum(sz for _, sz in files)
    buf = io.StringIO()
    buf.write(STORY)
    buf.write("\nFILE COUNT (without this manifest): %d\n" % len(files))
    buf.write("TOTAL SIZE: %d bytes\n\n" % total)
    for rel, sz in sorted(files):
        buf.write("%10d %s\n" % (sz, rel))
    with open(os.path.join(ROOT, MANIFEST), "w", encoding="utf-8") as fh:
        fh.write(buf.getvalue())
    print("wrote %s (%d files, %d bytes)" % (MANIFEST, len(files), total))


def deterministic_zip(path, entries):
    """entries: list of (arcname, fs_path). Fixed timestamps + sorted
    order so the zip is reproducible."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for arc, fs in sorted(entries):
            zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(fs, "rb") as fh:
                zf.writestr(zi, fh.read())
    print("packed %s (%d entries, %d bytes)"
          % (os.path.basename(path), len(entries), os.path.getsize(path)))


def main():
    os.makedirs(OUT, exist_ok=True)
    files = collect()
    write_manifest(files)
    files = collect()          # re-collect: manifest now exists on disk

    src_entries = [(TOP + "/" + rel, os.path.join(ROOT, rel))
                   for rel, _ in files]
    src_entries.append((TOP + "/" + MANIFEST,
                        os.path.join(ROOT, MANIFEST)))
    deterministic_zip(os.path.join(OUT, TOP + "-src.zip"), src_entries)

    ext_dir = os.path.join(ROOT, "extension")
    ext_entries = []
    for root, dirs, names in os.walk(ext_dir):
        dirs.sort()
        for name in sorted(names):
            full = os.path.join(root, name)
            arc = os.path.relpath(full, ext_dir).replace(os.sep, "/")
            ext_entries.append((arc, full))
    deterministic_zip(os.path.join(OUT, "AdvPrint-Pro-Extension-%s.zip" % V),
                      ext_entries)
    print("package_3535: DONE")


if __name__ == "__main__":
    main()
