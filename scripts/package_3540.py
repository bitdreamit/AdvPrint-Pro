#!/usr/bin/env python3
"""AdvPrint Pro - v3.5.40 release packaging (THE STALLED-QUEUE +
RAW-VIEWER RELEASE).

    python3 scripts/package_3540.py

1. rewrites MANIFEST-3.5.40.txt (every file of the source tree with
   its size - build intermediates excluded, the manifest itself
   excluded from the count; the prose header is carried from the
   manifest already in the tree),
2. packs AdvPrint-Pro-3.5.40-src.zip (top folder AdvPrint-Pro-3.5.40/,
   same composition as the 3.5.39 source zip: no dist/, no installer
   staging, no caches, no tree-local .build-bin, the CURRENT release
   manifest only),
3. packs AdvPrint-Pro-Extension-v3.5.40.zip (the unpacked extension,
   manifest.json at the zip root - the same shape the hub serves at
   /extension/advprint-pro-extension.zip),
4. copies the build artifacts (Setup EXE, signed CRX, DEB) plus the
   re-exported standalone guide (html + pdf) into the download folder
   and writes a SHA256SUMS-3.5.40.txt covering EVERY delivered file.

No hotfix zip this release: the build is clean, the Setup EXE is the
install path (it carries the new hub engine + console).
"""
import hashlib
import io
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/home/z/my-project/download"
V = "3.5.40"
TOP = "AdvPrint-Pro-" + V
MANIFEST = "MANIFEST-%s.txt" % V

SKIP_DIRS = {"dist", "stage", ".pytest_cache", "__pycache__",
             ".git", ".idea", ".vscode", ".build-bin", "deb-build"}
SKIP_FILES = {MANIFEST, "MANIFEST-3.5.34.txt", "MANIFEST-3.5.35.txt",
              "MANIFEST-3.5.36.txt", "MANIFEST-3.5.37.txt",
              "MANIFEST-3.5.38.txt", "MANIFEST-3.5.39.txt",
              "setup-abs.nsi",
              ".build-bin-makensis", "HOTFIX-README.txt"}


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
    old = os.path.join(ROOT, "MANIFEST-3.5.39.txt")
    if os.path.exists(old):
        text = open(old, encoding="utf-8").read()
        cut = text.find("File list (size, path)")
        if cut > 0:
            head = text[:cut].rstrip()
            head = head.replace("v3.5.39", "v" + V)
            return head + \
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


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    files = collect()
    write_manifest(files)
    files = collect()          # re-collect: manifest now exists on disk

    src_entries = [(TOP + "/" + rel, os.path.join(ROOT, rel))
                   for rel, _ in files]
    src_entries.append((TOP + "/" + MANIFEST,
                        os.path.join(ROOT, MANIFEST)))
    src_zip = os.path.join(OUT, TOP + "-src.zip")
    deterministic_zip(src_zip, src_entries)

    ext_dir = os.path.join(ROOT, "extension")
    ext_entries = []
    for root, dirs, names in os.walk(ext_dir):
        dirs.sort()
        for name in sorted(names):
            full = os.path.join(root, name)
            arc = os.path.relpath(full, ext_dir).replace(os.sep, "/")
            ext_entries.append((arc, full))
    ext_zip = os.path.join(OUT, "AdvPrint-Pro-Extension-v%s.zip" % V)
    deterministic_zip(ext_zip, ext_entries)

    # ---- build artifacts + the re-exported standalone guide ----
    dist = os.path.join(ROOT, "dist")
    copies = [
        (os.path.join(dist, "AdvPrint-Pro-Setup-%s.exe" % V),
         os.path.join(OUT, "AdvPrint-Pro-Setup-%s.exe" % V)),
        (os.path.join(dist, "AdvPrint-Pro.crx"),
         os.path.join(OUT, "AdvPrint-Pro.crx")),
        (os.path.join(dist, "advprint-pro_%s_all.deb" % V),
         os.path.join(OUT, "advprint-pro_%s_all.deb" % V)),
        (os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html"),
         os.path.join(OUT, "AdvPrint-Pro-Full-Guide-%s.html" % V)),
        (os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.pdf"),
         os.path.join(OUT, "AdvPrint-Pro-Full-Guide-%s.pdf" % V)),
    ]
    for src, dst in copies:
        if os.path.exists(src):
            shutil.copyfile(src, dst)
            print("copied ->", os.path.basename(dst))
        else:
            print("!! MISSING:", src)

    delivered = [TOP + "-src.zip", "AdvPrint-Pro-Extension-v%s.zip" % V,
                 "AdvPrint-Pro-Setup-%s.exe" % V, "AdvPrint-Pro.crx",
                 "advprint-pro_%s_all.deb" % V,
                 "AdvPrint-Pro-Full-Guide-%s.html" % V,
                 "AdvPrint-Pro-Full-Guide-%s.pdf" % V]
    lines = ["# AdvPrint Pro v%s - SHA256SUMS (delivered files)" % V]
    for name in delivered:
        p = os.path.join(OUT, name)
        lines.append("%s  %s" % (sha256(p), name))
    sums = os.path.join(OUT, "SHA256SUMS-%s.txt" % V)
    with open(sums, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote", os.path.basename(sums))
    print("package_3540: DONE")


if __name__ == "__main__":
    main()
