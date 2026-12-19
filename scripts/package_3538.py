#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.38 release packaging (hotfix 1: the NSIS
setup.nsi version-sync fix).

    python3 scripts/package_3538.py

1. rewrites MANIFEST-3.5.38.txt (every file of the source tree with
   its size - build intermediates excluded, the manifest itself
   excluded from the count; the prose header is carried from the
   manifest already in the tree),
2. packs AdvPrint-Pro-3.5.38-src.zip (top folder AdvPrint-Pro-3.5.38/,
   same composition as the 3.5.37 source zip: no dist/, no installer
   staging, no caches, no tree-local .build-bin, the CURRENT release
   manifest only),
3. packs AdvPrint-Pro-Extension-v3.5.38.zip (the unpacked extension,
   manifest.json at the zip root - the same shape the hub serves at
   /extension/advprint-pro-extension.zip),
4. packs AdvPrint-Pro-3.5.38-hotfix1-setupnsi.zip - the files changed
   by the NSIS-stage fix, at their tree paths, so it can be extracted
   straight over an already-extracted AdvPrint-Pro-3.5.38 tree before
   re-running build.cmd.

Deliverables land in ../../download (sibling of the tree root).
"""
import io
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/home/z/my-project/download"
V = "3.5.38"
TOP = "AdvPrint-Pro-" + V
MANIFEST = "MANIFEST-%s.txt" % V

SKIP_DIRS = {"dist", "stage", ".pytest_cache", "__pycache__",
             ".git", ".idea", ".vscode", ".build-bin"}
SKIP_FILES = {MANIFEST, "MANIFEST-3.5.34.txt", "MANIFEST-3.5.35.txt",
              "setup-abs.nsi", ".build-bin-makensis"}

# the files this hotfix changes, at their tree-relative paths
# (hotfix 2 = hotfix 1 + the /docs guide refresh: the hub twins carry
# the refreshed embedded guide, docs/ carries the re-exported copies)
HOTFIX_FILES = [
    "installer/setup.nsi",
    "scripts/build-all.py",
    "CHANGELOG.md",
    "run_hub.bat",
    "run_hub.sh",
    "FIX-FIREWALL.bat",
    "START-HERE.txt",
    "tool/windows/portable/hub/advprint.py",
    "tool/unix/hub/advprint.py",
    "docs/AdvPrint-Pro-Full-Guide.html",
    "docs/AdvPrint-Pro-Full-Guide.pdf",
    "scripts/shoot_v3538.py",
    "scripts/patch_docs_3538.py",
    "scripts/verify_docs_3538.py",
    "scripts/export_docs_3538.py",
]

HOTFIX_README = """AdvPrint Pro v3.5.38 - HOTFIX 2 (NSIS version-sync fix + the /docs guide refresh)
====================================================================
by Bit Dream IT - Innovative Healthcare Solutions

WHAT HAPPENED (hotfix 1)
  build.cmd stopped at the NSIS stage:
    !! installer/setup.nsi OutFile is "3.5.37" - update it to:
       OutFile "../dist/AdvPrint-Pro-Setup-3.5.38.exe"
  The 3.5.38 version bump had missed installer/setup.nsi. This hotfix
  carries 3.5.38 in EVERY setup.nsi version string, and build-all.py
  now AUTO-SYNCS them from the release version, so this can never
  abort a build again.

WHAT HOTFIX 2 ADDS - THE /docs GUIDE REFRESH
  The full guide the hub serves at http://127.0.0.1:9235/docs was
  still the v3.5.19-era text. It now documents the CURRENT product:
  - 3.3b Printer types & the TYPE ROUTES card (fresh screenshots of
    the Type selects + the routes card)
  - 3.5b ZPL label pages & raw streams in rules (the lang=escpos
    pitfall + the inline Content-Disposition warning)
  - 4.4 who prints the job (explicit printer > type routes > default)
  - 9a printLabel(), 9b printer_type + routed_by + /testprint routing
  - 9f ONE URL prints one label (GET /print/zpl + POST /print/combo +
    the Zebra Browser Print 9100 coexistence)
  - 9g Laravel (the kit, the text/plain inline route, the server-side
    printer_type example)
  - new section addresses: /docs/printer-types, /docs/zpl-labels,
    /docs/laravel (+ /content/ aliases and TOC cards)
  The hub twins carry the refreshed embedded guide; the standalone
  docs/AdvPrint-Pro-Full-Guide.html + .pdf are re-exported from the
  same text. Nothing else changes - install the new advprint.py on
  the HUB PC (or rebuild) and open /docs again.

HOW TO USE (pick ONE)
  A. Rebuild yourself:
     1. extract this zip OVER your extracted AdvPrint-Pro-3.5.38
        tree (same folder - it only overwrites the files listed
        below),
     2. run build.cmd again - every stage now passes:
        CRX3 -> extension zip -> DEB -> NSIS Setup EXE -> SHA256SUMS.
  B. Skip building:
     use the ready-made AdvPrint-Pro-Setup-3.5.38.exe that ships
     next to this zip in the same download folder.

NOTE
  The old source zip dropped a file named ".build-bin-makensis" at
  the tree root (a Linux-only NSIS wrapper path flattened by the
  zip step). On Windows it is never used - you can delete it.

Files in this hotfix:
"""


def collect():
    files = []
    for root, dirs, names in os.walk(ROOT):
        rel_root = os.path.relpath(root, ROOT)
        parts = [] if rel_root == "." else rel_root.split(os.sep)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        if set(parts) & SKIP_DIRS:
            dirs[:] = []
            continue
        for name in sorted(names):
            if name in SKIP_FILES or name == MANIFEST:
                continue
            full = os.path.join(root, name)
            if not os.path.isfile(full):
                continue
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            files.append((rel, os.path.getsize(full)))
    return files


def carry_story():
    """Keep the prose header of the manifest already in the tree."""
    cur = os.path.join(ROOT, MANIFEST)
    if os.path.exists(cur):
        text = open(cur, encoding="utf-8").read()
        cut = text.find("File list (size, path)")
        if cut > 0:
            return text[:cut].rstrip() + \
                "\n\nFiles below: count, then every path with its size in bytes.\n"
    return "AdvPrint Pro (Advanced Printer) v%s - SOURCE MANIFEST\n" % V


def write_manifest(files):
    total = sum(sz for _, sz in files)
    buf = io.StringIO()
    buf.write(carry_story())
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
    deterministic_zip(os.path.join(OUT, "AdvPrint-Pro-Extension-v%s.zip" % V),
                      ext_entries)

    # ---- hotfix zip: changed files + a generated README ----
    hot = HOTFIX_README + "\n".join("  " + f for f in HOTFIX_FILES) + \
        "\n  HOTFIX-README.txt (this file)\n"
    hot_path = os.path.join(ROOT, "HOTFIX-README.txt")
    with open(hot_path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(hot)
    hot_entries = [(TOP + "/" + rel, os.path.join(ROOT, rel))
                   for rel in HOTFIX_FILES]
    hot_entries.append((TOP + "/HOTFIX-README.txt", hot_path))
    deterministic_zip(os.path.join(OUT, TOP + "-hotfix2-docs.zip"),
                      hot_entries)
    os.remove(hot_path)        # the README ships only inside the zip
    print("package_3538: DONE")


if __name__ == "__main__":
    main()
