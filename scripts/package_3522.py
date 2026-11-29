#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.22 - package the release:
#   0. MANIFEST-3.5.22.txt  generated from the actual tree
#   1. download/AdvPrint-Pro-3.5.22-src.zip   complete A-Z source
#      (MANIFEST-locked, signing key + bundled runtime included,
#      build intermediates excluded - build-all.py regenerates them)
#   2. download/AdvPrint-Pro-BuildKit-Windows-v3.5.22.zip
#      the 6-file Windows build kit (with the v3.5.22 build-all.py -
#      the ONE-UI CONSOLE FIXES release)
#   3. download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.22.md
#      the step-by-step Windows build guide for this release
#   4. download/RELEASE-NOTES-v3.5.22.md
#   5. download/AdvPrint-Pro-Full-Guide-3.5.22.html  the fresh,
#      version-free guide (same content the hub serves at /docs)
#   6. the 5 prebuilt artifacts from dist/
# Every zip is testzip()-verified and the manifest is re-checked
# against the zip contents after packing.
# ============================================================
import fnmatch
import os
import re
import shutil
import zipfile

ROOT = "/home/z/my-project/work/ap3521/AdvPrint-Pro-3.5.21"
OUT = "/home/z/my-project/download"
V = "3.5.22"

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
        "v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE",
        "CARD + DOCS IN EVERY TAB, on the clean 3.5.21 base. The ONE UI",
        "(console.html, embedded in BOTH hub twins) carries every fix:",
        "the Job History status / search / limit controls re-render the",
        "table the moment they change (bindHistoryFilters - filtering",
        "works even while the hub is offline, 'All statuses' comes back",
        "without a reload), the poll's secondary endpoints soft-fail",
        "onto last-known mirrors (_lastStats/_lastQueue/_lastPrinters/",
        "_lastCfg) so one flaky answer can no longer darken the whole",
        "console or stick the 'Hub offline - retrying every 3 s ...'",
        "card up, every tab's subtitle renders UNDER the title (all 17",
        "tabs), all 17 tab headers carry a Docs button that opens the",
        "docs modal at that tab's OWN guide section, and the docs modal",
        "is generation-guarded (_docsGen) + cache-busted so the",
        "quick-start guide never shows the old guide again. FAST PRINT,",
        "the IPP job status fix, the guide, the finish page, the",
        "no-blink card and every carried feature are untouched.",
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
    """download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.22.md - the tree guide
    with the version header bumped + a v3.5.22 note on top."""
    src = os.path.join(ROOT, "docs", "BUILD-WINDOWS.md")
    text = open(src, encoding="utf-8").read()
    text = text.replace("3.5.16", V)
    header = (
        "\n---\n\n"
        "## v3.5.22 build note\n\n"
        "This release is the clean v3.5.21 source + the ONE-UI CONSOLE\n"
        "FIXES. Every fix lives in the ONE UI (console.html, embedded in\n"
        "BOTH hub twins byte-identical): the Job History status / search /\n"
        "limit controls answer instantly (bindHistoryFilters - even while\n"
        "the hub is offline), the poll's secondary endpoints soft-fail\n"
        "onto last-known mirrors (one flaky answer can no longer darken\n"
        "the whole console or stick the 'Hub offline - retrying every\n"
        "3 s ...' card up), every tab's subtitle renders UNDER the title\n"
        "(all 17 tabs), all 17 tab headers carry a Docs button that opens\n"
        "the docs modal at that tab's OWN guide section, and openDocs() is\n"
        "generation-guarded (_docsGen) + cache-busted - the quick-start\n"
        "guide modal can never show the old guide again. Re-embed the\n"
        "console after any console edit:\n"
        "`python3 scripts/embed_console.py`. FAST PRINT, the IPP job\n"
        "status fix, the guide, the installer finish page (1. Run AdvPrint\n"
        "Pro + 2. Open the full guide - http://127.0.0.1:9235/docs), the\n"
        "no-blink hidden card and the hide engine are untouched. The hub\n"
        "still NEVER touches Windows IP/DNS settings - the only netsh\n"
        "calls are the advfirewall inbound-allow rules.\n"
        "`scripts/build-all.py` v3.5.22 keeps the full gate chain (CRX3\n"
        "pack + Chrome verify + embedded-copy sync, extension zip, NSIS\n"
        "Setup EXE with 42/42 File refs, the WSL-free pure-Python DEB\n"
        "and SHA256SUMS) and can also find makensis in\n"
        "`<tree>/.build-bin/makensis`.\n")
    if "## v3.5.22 build note" not in text:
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
                     "AdvPrint-Pro-%s/tests/test_v3518.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3519.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3520.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3521.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3522.py" % V,
                     "AdvPrint-Pro-%s/tests/conftest.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_356.py" % V,
                     "AdvPrint-Pro-%s/scripts/build_guide_3521.py" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.20.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.21.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.22.md" % V,
                     "AdvPrint-Pro-%s/docs/AdvPrint-Pro-Full-Guide.html" % V,
                     "AdvPrint-Pro-%s/MANIFEST-%s.txt" % (V, V)):
            assert must in names, must
        # the build-all must be the v3.5.22 one (keeps every older gate)
        ba = z.read("AdvPrint-Pro-%s/scripts/build-all.py" % V).decode()
        assert "build_deb_scannerproof" in ba
        assert "_read_visible" in ba
        assert "10. v3.5.11 SECURITY HARDENING" in ba
        assert "11. v3.5.12 RATE-LIMIT CONTROL" in ba
        assert "12. v3.5.13 HISTORY VIEW LOCK" in ba
        assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba
        assert "14. v3.5.17 HIDE PRINTERS" in ba
        assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
        assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
        assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
        assert "18. v3.5.21 FAST PRINT" in ba
        assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba
        assert '"FIX-MY-NETWORK-DHCP.bat"' in ba
        # the hub must be the 3.5.22 one (the ONE-UI release)
        hub = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V).decode()
        assert 'VERSION = "3.5.22"' in hub
        assert 'VERSION_NAME = ("v3.5.22 (CRX SIGNATURE VERIFIED' in hub
        assert "ONE-UI CONSOLE FIXES" in hub
        assert "THE HISTORY FILTER ANSWERS INSTANTLY" in hub
        assert "DOCS IN EVERY TAB" in hub
        assert "FAST PRINT" in hub
        assert "hold_grace_seconds" in hub
        assert "printer_ready_fast" in hub
        assert ".fastprint-migrated-3521" in hub
        assert "THE IPP JOB STATUS FIX" in hub
        assert "job-printer-uri" in hub
        assert "time-at-completed" in hub
        assert "_ipp_job_queue_slug" in hub
        assert "_ipp_up_units" in hub
        assert "THE MODERN VERSION-FREE GUIDE" in hub
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in hub
        assert "printer_hide_preset" in hub
        assert "PRINTERS_HIDDEN_MAX" in hub
        assert "/printers?all=1" in hub
        assert "_send_view_lock_html" in hub
        assert "_VIEW_LOCK_HTML" in hub
        assert "VIEW LOCKED" in hub
        assert "Use the Reprint button in the History tab." in hub
        # v3.5.19 fresh-guide surfaces
        assert "@@SHORTTITLE@@" in hub
        assert 'DOCS_HTML = r"""<!DOCTYPE html>' in hub
        block = hub.split('DOCS_HTML = r"""')[1].split('"""')[0]
        assert block.count("data:image/jpeg;base64,") == 18
        # the guide is VERSION-FREE
        assert not re.search(r"3\.5\.\d", block)
        assert "release-notes" not in block
        assert 'id="d-notes"' not in block
        assert "<title>AdvPrint Pro - Full Guide</title>" in block
        assert 'class="badge">Official guide</span>' in block
        assert "/docs/lan-sharing" in block        # section addresses
        assert "IPP Device" in block               # connect walkthrough
        assert "lives INSIDE your hub" in block
        assert "DASHBOARD_HTML = r\"\"\"" in hub  # nothing was eaten
        assert "DASHBOARD_AUTH_ERROR_TMPL = r\"\"\"" in hub
        con = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/console.html" % V).decode()
        assert 'id="histRefresh"' in con
        assert "var _lastHiddenKey = null;" in con
        assert 'id="docs-frame"' in con
        assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in con
        assert 'id="hidePrintersCard"' in con
        assert 'Release notes</button>' not in con
        assert 'id="d-notes"' not in con
        # v3.5.22 ONE-UI console markers
        assert con.count('data-docs="') == 17
        assert 'id="histStatus"' in con and 'id="histLimit"' in con
        assert "function bindHistoryFilters()" in con
        assert "var _docsGen = 0;" in con
        assert '"&_=" + Date.now()' in con
        assert ("var _lastStats = null, _lastQueue = null, "
                "_lastPrinters = null, _lastCfg = null;") in con
        assert (".p-head .sub{font-size:12px;color:var(--muted);"
                "order:3;flex-basis:100%}") in con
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
        # version data in ALL files - no 3.5.21 leftovers in bump surfaces
        for rel, forbidden in (
                ("AdvPrint-Pro-%s/extension/manifest.json" % V,
                 '"version": "3.5.21"'),
                ("AdvPrint-Pro-%s/VERSION.txt" % V, "3.5.21 - built"),
                ("AdvPrint-Pro-%s/installer/setup.nsi" % V, "3.5.21"),
                ("AdvPrint-Pro-%s/installer/deb/DEBIAN/control" % V,
                 "3.5.21"),
                ("AdvPrint-Pro-%s/extension/popup.html" % V,
                 'id="ver">v3.5.21<'),
                ("AdvPrint-Pro-%s/extension/content/api.js" % V,
                 '_apVerFallback = "3.5.21"'),
                ("AdvPrint-Pro-%s/extension/options.html" % V,
                 "\u00b7 v3.5.21")):
            assert forbidden not in z.read(rel).decode(errors="replace"), \
                "%s still carries %r" % (rel, forbidden)
        # the installer carries the 1-Run 2-Open-the-guide finish flow
        nsi = z.read("AdvPrint-Pro-%s/installer/setup.nsi" % V).decode()
        assert "!define MUI_FINISHPAGE_RUN" in nsi
        assert 'MUI_FINISHPAGE_RUN_TEXT "1. Run AdvPrint Pro' in nsi
        assert "!define MUI_FINISHPAGE_SHOWREADME" in nsi
        assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
                'http://127.0.0.1:9235/docs"') in nsi
        assert '!define MUI_FINISHPAGE_SHOWREADME_FUNCTION "OpenGuide"' in nsi
        assert "guide (A to Z).lnk" not in nsi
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
        assert "14. v3.5.17 HIDE PRINTERS" in ba
        assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
        assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
        assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
        assert "18. v3.5.21 FAST PRINT" in ba
        assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba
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

    # ---- 5. the fresh guide (same content the hub serves at /docs) ----
    guide_src = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
    guide_dst = os.path.join(OUT, "AdvPrint-Pro-Full-Guide-%s.html" % V)
    shutil.copyfile(guide_src, guide_dst)
    gb = open(guide_dst, encoding="utf-8").read()
    assert gb.count("data:image/jpeg;base64,") == 18
    assert not re.search(r"3\.5\.\d", gb)
    print("full guide    : %s (%d bytes)"
          % (os.path.basename(guide_dst), os.path.getsize(guide_dst)))

    # ---- 6. prebuilt artifacts ----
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
