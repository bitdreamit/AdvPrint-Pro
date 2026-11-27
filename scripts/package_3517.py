#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.17 - package the release:
#   0. MANIFEST-3.5.17.txt  generated from the actual tree
#   1. download/AdvPrint-Pro-3.5.17-src.zip   complete A-Z source
#      (MANIFEST-3.5.17-locked, signing key + bundled runtime
#      included, build intermediates excluded - build-all.py
#      regenerates them)
#   2. download/AdvPrint-Pro-BuildKit-Windows-v3.5.17.zip
#      the 6-file Windows build kit (with the v3.5.17 build-all.py -
#      HIDE PRINTERS release on the clean 3.5.16 base)
#   3. download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.17.md
#      the step-by-step Windows build guide for this release
#   4. download/RELEASE-NOTES-v3.5.17.md
#   5. the 5 prebuilt artifacts from dist/
# Every zip is testzip()-verified and the manifest is re-checked
# against the zip contents after packing.
# ============================================================
import fnmatch
import os
import zipfile

ROOT = "/home/z/my-project/work/ap3517/AdvPrint-Pro-3.5.17"
OUT = "/home/z/my-project/download"
V = "3.5.17"

EXCLUDE_DIRS = {"dist", ".build-bin", "__pycache__", ".pytest_cache"}
# any stale manifest / checksum files from older releases are
# excluded; the fresh MANIFEST-<V>.txt is added to the zip explicitly
EXCLUDE_PATTERNS = ["MANIFEST-*.txt", "docs/SHA256SUMS-*.txt"]

KIT_FILES = [
    "build.cmd",
    "scripts/build-all.py",
    "installer/setup.nsi",
    "docs/BUILD-WINDOWS.md",
    "docs/BUILD-FROM-SOURCE.md",
    "README-BUILDKIT.txt",
]

PREBUILT = [
    "dist/AdvPrint-Pro.crx",
    "dist/AdvPrint-Pro-Extension-%s.zip" % V,
    "dist/AdvPrint-Pro-Setup-%s.exe" % V,
    "dist/advprint-pro_%s_all.deb" % V,
    "dist/SHA256SUMS-%s.txt" % V,
]


def _excluded(p):
    return any(fnmatch.fnmatch(p, pat) for pat in EXCLUDE_PATTERNS)


def collect_source():
    rows = []
    for root, dirs, files in os.walk(ROOT):
        rel_root = os.path.relpath(root, ROOT).replace(os.sep, "/")
        dirs[:] = [d for d in sorted(dirs)
                   if d not in EXCLUDE_DIRS
                   and os.path.join(rel_root, d) != "installer/stage"]
        for f in sorted(files):
            p = os.path.join(rel_root, f).replace(os.sep, "/")
            while p.startswith("./"):
                p = p[2:]
            if p.startswith("dist/") or "/stage/" in p or _excluded(p):
                continue
            rows.append(p)
    return rows


def write_manifest(files):
    total = sum(os.path.getsize(os.path.join(ROOT, p)) for p in files)
    lines = [
        "AdvPrint Pro (Advanced Printer) v%s - COMPLETE SOURCE MANIFEST" % V,
        "by Bit Dream IT - Innovative Healthcare Solutions",
        "",
        "This file lists EVERY file in the v%s source tree (the manifest" % V,
        "file itself ships in the zip on top of this count). After extracting",
        "the source zip you can compare: the number of files and the total",
        "size must match. If anything on this list is missing from your local",
        "tree, the build will tell you its exact name - re-extract the full",
        "source zip. (Build intermediates - dist/, installer/stage/, caches -",
        "are excluded: build-all.py regenerates them.)",
        "",
        "v3.5.17 - HIDE PRINTERS: the printer-section disable option on the",
        "clean v3.5.16 base (lists only - card + hidden row - one-click",
        "preset - full release). Hidden printers leave GET /printers, lose",
        "the IPP queue URL / Bonjour announce and their queue name stops",
        "resolving - and still print by exact name. Audited, stored in",
        "config.json (printers_hidden), capped at 64.",
        "",
        "Files: %d   Total bytes: %d" % (len(files), total),
        "",
    ]
    for p in files:
        lines.append("%10d %s" % (os.path.getsize(os.path.join(ROOT, p)), p))
    open(os.path.join(ROOT, "MANIFEST-%s.txt" % V), "w",
         encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    return len(files), total


def build_windows_doc():
    """download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.17.md - the tree guide
    with the version header bumped + a v3.5.17 note on top."""
    src = os.path.join(ROOT, "docs", "BUILD-WINDOWS.md")
    text = open(src, encoding="utf-8").read()
    text = text.replace("3.5.16", V)
    header = (
        "\n---\n\n"
        "## v3.5.17 build note\n\n"
        "This release is the clean v3.5.16 source + HIDE PRINTERS (the\n"
        "printer-section disable option). The feature is already inside\n"
        "this tree: `tool/unix/hub/advprint.py` carries the hide engine\n"
        "(`printer_hide` / `printer_show` / `printer_hide_preset`, the\n"
        "GET /printers?all=1 view, the queue-resolve gate, the mDNS\n"
        "filter and the CLI printer-hide / printer-show) and\n"
        "`tool/unix/hub/console.html` carries the Printers tab Hide\n"
        "buttons, the grey \"Hidden printers\" card and the one-click\n"
        "\"Hide common virtuals (PDF / XPS / OneNote / Fax)\" preset\n"
        "(re-embed with `python3 scripts/embed_console.py` after any\n"
        "console edit). The hub still NEVER touches Windows IP/DNS\n"
        "settings - the only netsh calls are the advfirewall\n"
        "inbound-allow rules. `scripts/build-all.py` v3.5.17 keeps the\n"
        "full gate chain (CRX3 pack + Chrome verify + embedded-copy\n"
        "sync, extension zip, NSIS Setup EXE with 42/42 File refs, the\n"
        "WSL-free pure-Python DEB and SHA256SUMS) and can also find\n"
        "makensis in `<tree>/.build-bin/makensis`.\n")
    if "## v3.5.17 build note" not in text:
        text = text.rstrip("\n") + "\n" + header
    dst = os.path.join(OUT, "AdvPrint-Pro-BUILD-WINDOWS-v%s.md" % V)
    open(dst, "w", encoding="utf-8", newline="\n").write(text)
    print("build doc     : %s (%d bytes)"
          % (os.path.basename(dst), os.path.getsize(dst)))


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---- 0. manifest ----
    files = collect_source()
    n, total = write_manifest(files)
    print("manifest     : MANIFEST-%s.txt (%d files, %d bytes)" % (V, n, total))

    # ---- 1. full source zip ----
    src_zip = os.path.join(OUT, "AdvPrint-Pro-%s-src.zip" % V)
    with zipfile.ZipFile(src_zip, "w", zipfile.ZIP_DEFLATED) as z:
        # manifest FIRST so extractors see it up front
        z.write(os.path.join(ROOT, "MANIFEST-%s.txt" % V),
                "AdvPrint-Pro-%s/MANIFEST-%s.txt" % (V, V))
        for rel in files:
            z.write(os.path.join(ROOT, rel),
                    "AdvPrint-Pro-%s/%s" % (V, rel))
    with zipfile.ZipFile(src_zip) as z:
        bad = z.testzip()
        assert bad is None, "corrupt member in src zip: " + bad
        names = set(z.namelist())
        assert len(names) == len(files) + 1
        for must in ("AdvPrint-Pro-%s/tool/windows/portable/install/"
                     "hub-stop.ps1" % V,
                     "AdvPrint-Pro-%s/tool/windows/portable/install/"
                     "FIX-MY-NETWORK-DHCP.bat" % V,
                     "AdvPrint-Pro-%s/extension-signing/"
                     "advprint-printer.pem" % V,
                     "AdvPrint-Pro-%s/tool/windows/portable/installer/"
                     "runtime/python311.dll" % V,
                     "AdvPrint-Pro-%s/tool/crx3.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3512.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3513.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3516.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3517.py" % V,
                     "AdvPrint-Pro-%s/tests/conftest.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3512.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3513.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3516.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3517.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3516.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3517.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3516.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3517.py" % V,
                     "AdvPrint-Pro-%s/scripts/patch_v3517_hideprinters.py"
                     % V,
                     "AdvPrint-Pro-%s/scripts/patch_v3517_fix1.py" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.16.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.17.md" % V,
                     "AdvPrint-Pro-%s/MANIFEST-%s.txt" % (V, V)):
            assert must in names, must
        # the build-all must be the v3.5.17 one (keeps every older gate)
        ba = z.read("AdvPrint-Pro-%s/scripts/build-all.py" % V).decode()
        assert "build_deb_scannerproof" in ba
        assert "_read_visible" in ba
        assert "10. v3.5.11 SECURITY HARDENING" in ba
        assert "11. v3.5.12 RATE-LIMIT CONTROL" in ba
        assert "12. v3.5.13 HISTORY VIEW LOCK" in ba
        assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba
        assert "14. v3.5.17 HIDE PRINTERS" in ba
        assert '"FIX-MY-NETWORK-DHCP.bat"' in ba
        # the hub must be the 3.5.17 hide-printers one
        hub = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V).decode()
        assert 'VERSION = "3.5.17"' in hub
        assert 'VERSION_NAME = ("v3.5.17 (CRX SIGNATURE VERIFIED' in hub
        assert "printer_hide_preset" in hub
        assert "PRINTERS_HIDDEN_MAX" in hub
        assert "/printers?all=1" in hub
        assert "_send_view_lock_html" in hub
        assert "_VIEW_LOCK_HTML" in hub
        assert "VIEW LOCKED" in hub
        assert "Use the Reprint button in the History tab." in hub
        # the REMOVED v3.5.14/v3.5.15 IP features are ABSENT from the code
        # (the VERSION_NAME line DOCUMENTS the removal - strip it first)
        hub_code = "\n".join(l for l in hub.splitlines()
                             if not l.startswith("VERSION_NAME = ("))
        for marker in ("share_ip_lock", "share_use_mdns",
                       "share/ip/retry", "hubUrlLanAlts"):
            assert marker not in hub_code, marker
        con = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/console.html" % V).decode()
        assert 'id="histRefresh"' in con
        assert "function histRefreshNow(){" in con
        assert "Share IP lock" not in con
        assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in con
        assert 'id="hidePrintersCard"' in con
        assert '"update_url": "http://127.0.0.1:9235/extension/updates.xml"' \
            in z.read("AdvPrint-Pro-%s/extension/manifest.json" % V).decode()
        assert "hookPrintRateMax" in z.read(
            "AdvPrint-Pro-%s/extension/background.js" % V).decode()
        assert "hubUrlLanAlts" not in z.read(
            "AdvPrint-Pro-%s/extension/background.js" % V).decode()
        assert 'tempfile.mkstemp(prefix="advprint-raw-"' in hub
        assert "JOB_UPDATE_COLUMNS" in hub
        assert '("Referrer-Policy", "no-referrer")' in hub
        ext = z.read(
            "AdvPrint-Pro-%s/extension/content/hook.js" % V).decode()
        assert "navigator.userActivation" in ext
        # the repair bat ships intact (CRLF, DHCP-only)
        bat = z.read("AdvPrint-Pro-%s/tool/windows/portable/install/"
                     "FIX-MY-NETWORK-DHCP.bat" % V)
        assert b"\r\n" in bat and b"source=dhcp" in bat
        assert b"source=static" not in bat
        # version data in ALL files - no 3.5.16 leftovers in bump surfaces
        for rel, forbidden in (
                ("AdvPrint-Pro-%s/extension/manifest.json" % V,
                 '"version": "3.5.16"'),
                ("AdvPrint-Pro-%s/VERSION.txt" % V, "3.5.16 - built"),
                ("AdvPrint-Pro-%s/installer/setup.nsi" % V, "3.5.16"),
                ("AdvPrint-Pro-%s/installer/deb/DEBIAN/control" % V,
                 "3.5.16"),
                ("AdvPrint-Pro-%s/extension/popup.html" % V,
                 'id="ver">v3.5.16<'),
                ("AdvPrint-Pro-%s/extension/content/api.js" % V,
                 '_apVerFallback = "3.5.16"'),
                ("AdvPrint-Pro-%s/extension/options.html" % V,
                 "\u00b7 v3.5.16")):
            assert forbidden not in z.read(rel).decode(errors="replace"), \
                "%s still carries %r" % (rel, forbidden)
    print("src zip      : %s (%d entries, %d bytes)"
          % (os.path.basename(src_zip), len(files) + 1,
             os.path.getsize(src_zip)))

    # ---- 2. Windows build kit zip ----
    kit_zip = os.path.join(OUT, "AdvPrint-Pro-BuildKit-Windows-v%s.zip" % V)
    with zipfile.ZipFile(kit_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in KIT_FILES:
            assert os.path.exists(os.path.join(ROOT, rel)), rel
            z.write(os.path.join(ROOT, rel),
                    "AdvPrint-Pro-BuildKit-v%s/%s" % (V, rel))
    with zipfile.ZipFile(kit_zip) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(KIT_FILES)
        ba = z.read("AdvPrint-Pro-BuildKit-v%s/scripts/build-all.py"
                    % V).decode()
        assert "build_deb_scannerproof" in ba
        assert "12. v3.5.13 HISTORY VIEW LOCK" in ba
        assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba
        assert "14. v3.5.17 HIDE PRINTERS" in ba
    print("build kit zip: %s (%d files, %d bytes)"
          % (os.path.basename(kit_zip), len(KIT_FILES),
             os.path.getsize(kit_zip)))

    # ---- 3. the Windows build guide for this release ----
    build_windows_doc()

    # ---- 4. release notes ----
    rn = os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V)
    dst = os.path.join(OUT, "RELEASE-NOTES-v%s.md" % V)
    data = open(rn, "rb").read()
    open(dst, "wb").write(data)
    print("release notes: %s (%d bytes)" % (os.path.basename(dst), len(data)))

    # ---- 5. prebuilt artifacts ----
    for rel in PREBUILT:
        p = os.path.join(ROOT, rel)
        assert os.path.exists(p), rel
        dst = os.path.join(OUT, os.path.basename(p))
        data = open(p, "rb").read()
        open(dst, "wb").write(data)
        print("prebuilt     : %s (%d bytes)"
              % (os.path.basename(dst), len(data)))

    print("PACKAGE OK")


if __name__ == "__main__":
    main()
