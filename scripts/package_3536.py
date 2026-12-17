#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.36 release packaging.

    python3 scripts/package_3536.py

1. writes MANIFEST-3.5.36.txt (every file of the source tree with its
   size - build intermediates excluded, the manifest itself excluded
   from the count),
2. packs AdvPrint-Pro-3.5.36-src.zip (top folder AdvPrint-Pro-3.5.36/,
   same composition as the 3.5.35 source zip: no dist/, no installer
   staging, no caches, the CURRENT release manifest only),
3. packs AdvPrint-Pro-Extension-3.5.36.zip (the unpacked extension,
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
V = "3.5.36"
TOP = "AdvPrint-Pro-" + V
MANIFEST = "MANIFEST-%s.txt" % V

SKIP_DIRS = {"dist", "stage", ".pytest_cache", "__pycache__",
             ".git", ".idea", ".vscode"}
SKIP_FILES = {MANIFEST, "MANIFEST-3.5.34.txt", "MANIFEST-3.5.35.txt"}

STORY = """AdvPrint Pro (Advanced Printer) v3.5.36 - COMPLETE SOURCE MANIFEST
by Bit Dream IT - Innovative Healthcare Solutions

This file lists EVERY file in the v3.5.36 source tree (the manifest
file itself ships in the zip on top of this count). After extracting
the source zip you can compare: the number of files and the total
size must match. If anything on this list is missing from your local
tree, the build will tell you its exact name - re-extract the full
source zip. (Build intermediates - dist/, installer/stage/, caches -
are excluded: build-all.py regenerates them.)

v3.5.36 - THE RAW-SPOOL FIX ("#23 ... Sample label ZDesigner ZD230
-203dpi ZPL RAW DEAD argument 3: TypeError: expected LP_c_void_p
instance instead of pointer to DOCINFO1"). WHAT SHIPPED:
(1) THE PROTOTYPE - StartDocPrinterW arg 3 is now POINTER(DOCINFO1)
and DOCINFO1 declares real LPCWSTR (c_wchar_p) members assigned as
Python strings so the struct owns its buffers. The old
POINTER(c_void_p) argtype rejected byref(DOCINFO1) AT CALL TIME with
exactly that ctypes.ArgumentError - every Windows RAW (ZPL / ESC/POS)
job died in the SETUP phase before ONE byte reached the printer,
while the hub had already answered ok:true / status:"printing" (that
only means ACCEPTED - the worker prints after the response).
(2) THE BELT-AND-BRACES GUARD - a winspool call rejected by ctypes in
the SETUP phase (any future prototype mismatch) raises
RawSpoolSetupError - retryable with the normal backoff, never a
silent DEAD row.
(3) UNCHANGED CONTRACT - setup-phase failures (printer not reachable
/ StartDocPrinter / StartPagePrinter) auto-retry 10 s / 20 s;
mid-stream failures (bytes already flowing) keep the no-auto-retry
dead-letter rule; WritePrinter verifies every byte.
(4) CARRIED - the whole 3.5.35 THE DEAD-HISTORY FIX release (the
setup-phase auto-retry + the reason on every row) and every older
feature, untouched. The hub twins are byte-identical.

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
    print("package_3536: DONE")


if __name__ == "__main__":
    main()
