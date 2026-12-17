#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.37 release packaging.

    python3 scripts/package_3537.py

1. writes MANIFEST-3.5.37.txt (every file of the source tree with its
   size - build intermediates excluded, the manifest itself excluded
   from the count),
2. packs AdvPrint-Pro-3.5.37-src.zip (top folder AdvPrint-Pro-3.5.37/,
   same composition as the 3.5.35 source zip: no dist/, no installer
   staging, no caches, the CURRENT release manifest only),
3. packs AdvPrint-Pro-Extension-3.5.37.zip (the unpacked extension,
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
V = "3.5.37"
TOP = "AdvPrint-Pro-" + V
MANIFEST = "MANIFEST-%s.txt" % V

SKIP_DIRS = {"dist", "stage", ".pytest_cache", "__pycache__",
             ".git", ".idea", ".vscode"}
SKIP_FILES = {MANIFEST, "MANIFEST-3.5.34.txt", "MANIFEST-3.5.35.txt"}

STORY = """AdvPrint Pro (Advanced Printer) v3.5.37 - COMPLETE SOURCE MANIFEST
by Bit Dream IT - Innovative Healthcare Solutions

v3.5.37 - THE URL-PRINT RELEASE ("hor my any areare specific url to
hit and print through zpl please jsujjext rule and js script laravel
url and controller code how managed any where just click buton to
print zpl through AdvPrintjpl on rule url pattern creating also,
priview page work ,it needed my extra option any web button hit and
generate zpl to print specific one or multiple lavel print, some so
when lab receipt print using specific pdf same time zpl to another
print lavel same time. how i managege those situations .zebra browser
print driver not run same time 9100 prort used same time it create a
probelm also also solvethis probelm"). WHAT SHIPPED:
(1) GET /print/zpl (+ /print/label, /api/print/zpl, /api/print/label)
- ONE URL prints ONE ZPL label: ?text= (urlencoded ^XA...^XZ) or
?url= (a .zpl / plain-text URL the hub downloads, SAME SSRF guard as
pdf_url, redirects re-guarded) + &token= (query token) + &printer=
(validated against the installed list) / &title= / &copies= /
&priority= / &queue=true / &dedupe=false. Instant by default.
(2) POST /print/combo (+ /api/print/combo) - the lab receipt PDF and
the ZPL label ride ONE request and BOTH jobs print AT THE SAME TIME
(queue mode off, each job in its own thread); JSON or multipart; both
halves validated BEFORE one job fires; the answer reports BOTH job
ids; the audit trail keeps one row for the pair.
(3) THE ZEBRA 9100 FIX - Zebra Browser Print listens on 9100 too; the
hub's JetDirect listener auto-moves 9100 -> 9101 -> 9102
(raw_printer_fallback, default ON), /health reports the ACTUAL port
(raw_printer_port) next to raw_port_configured, the console shows a
"moved from 9100" note, the firewall helper opens the fallback ports,
raw_printer_port 0 switches the listener off. Both apps run side by
side; the hub's own label printing never needed 9100 (spooler).
(4) THE LARAVEL KIT (laravel/) - config, routes, AdvPrintController,
AdvPrintZpl label builder, advprint.js browser helper, demo buttons
blade, README; plus docs/LARAVEL-ZPL-PRINTING.md and the new
docs/API.md sections.
(5) CARRIED - the whole 3.5.36 THE RAW-SPOOL FIX release (the real
DOCINFO1 prototype + RawSpoolSetupError) and every older feature,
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
    # v3.5.37: the standalone Laravel kit zip (laravel/ + the guide)
    kit_entries = []
    for sub in ("laravel", os.path.join("docs", "LARAVEL-ZPL-PRINTING.md")):
        full_sub = os.path.join(ROOT, sub)
        if os.path.isfile(full_sub):
            kit_entries.append((os.path.basename(sub), full_sub))
            continue
        for root, dirs, names in os.walk(full_sub):
            dirs.sort()
            for name in sorted(names):
                full = os.path.join(root, name)
                arc = os.path.relpath(full, ROOT).replace(os.sep, "/")
                kit_entries.append((arc, full))
    deterministic_zip(os.path.join(OUT, "AdvPrint-Laravel-ZPL-Kit.zip"),
                      kit_entries)
    print("package_3537: DONE")


if __name__ == "__main__":
    main()
