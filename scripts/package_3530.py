#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.30 - package the release:
#   0. MANIFEST-3.5.30.txt  generated from the actual tree
#   1. download/AdvPrint-Pro-3.5.30-src.zip   complete A-Z source
#      (MANIFEST-locked, signing key + bundled runtime included,
#      build intermediates excluded - build-all.py regenerates them)
#   2. download/AdvPrint-Pro-BuildKit-Windows-v3.5.30.zip
#      the 6-file Windows build kit (with the v3.5.30 build-all.py -
#      THE STEADY STATUS release)
#   3. download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.30.md
#      the step-by-step Windows build guide for this release
#   4. download/RELEASE-NOTES-v3.5.30.md
#   5. download/AdvPrint-Pro-Full-Guide-3.5.30.html  the fresh,
#      version-free guide (same content the hub serves at /docs)
#   6. the prebuilt artifacts from dist/
# Every zip is testzip()-verified and the manifest is re-checked
# against the zip contents after packing.
# ============================================================
import fnmatch
import os
import re
import shutil
import zipfile

ROOT = "/home/z/my-project/work/ap3530-real/AdvPrint-Pro-3.5.30"
OUT = "/home/z/my-project/download"
V = "3.5.30"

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
        "v3.5.30 - THE STEADY STATUS + THE LAN PEERS + THE DATA FOLDER MOVE",
        "+ THE PRINTTO BACKEND - on the clean 3.5.29 base. The owner: the",
        "extention show offline when the hub is printing fine, wrong token",
        "must say wrong token not offline, give the peers a simple rest and",
        "move the data folder out of the tool folder. THE STEADY STATUS:",
        "the extension's BACKGROUND owns the hub state (offline only after 3",
        "failed /health probes IN A ROW, a 30 s state alarm, a short fail",
        "streak answers the LAST GOOD snapshot, a wrong token answers Wrong",
        "token and is NEVER offline, one successful print flips straight",
        "back to online, the pill names the hub Name (ip:port)). THE LAN",
        "PEERS: GET/POST /api/peers + POST /api/peers/remove + the console",
        "Peer PCs card manager + the #peer= one-click hand-off bar. THE",
        "DATA FOLDER MOVE: %LOCALAPPDATA%\\AdvPrintPro / ~/.advprint-pro",
        "(_migrate_legacy() copies the old ~/.advprint folder once). THE",
        "PRINTTO BACKEND: ShellExecuteW printto when SumatraPDF is missing.",
        "Carried: THE SIMPLE CONNECT (3.5.29), THE SETUP PANEL + FLEET",
        "PREMIUM & SECURE (3.5.28), THE FLEET (3.5.27), THE ONE PRINTER IP",
        "(3.5.26) and every older feature.",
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
    """download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.30.md - the tree guide
    with the version header bumped + a v3.5.30 note on top."""
    src = os.path.join(ROOT, "docs", "BUILD-WINDOWS.md")
    text = open(src, encoding="utf-8").read()
    text = text.replace("3.5.16", V)
    header = (
        "\n---\n\n"
        "## v3.5.30 build note\n\n"
        "This release is the clean v3.5.29 source + THE STEADY STATUS +\n"
        "THE LAN PEERS + THE DATA FOLDER MOVE + THE PRINTTO BACKEND.\n"
        "THE STEADY STATUS ENGINE: the extension's background owns the\n"
        "hub state - offline only after 3 failed /health probes in a row\n"
        "(the 30 s state alarm), a short fail streak answers the LAST\n"
        "GOOD snapshot, a wrong token answers Wrong token and is NEVER\n"
        "offline, one successful print flips straight back to online and\n"
        "the pill names the hub. THE LAN PEERS REST: GET/POST /api/peers\n"
        "+ POST /api/peers/remove + the console Peer PCs card manager +\n"
        "the #peer= one-click hand-off bar. THE DATA FOLDER MOVE: the\n"
        "canonical data folder is %LOCALAPPDATA%\\AdvPrintPro (Windows)\n"
        "/ ~/.advprint-pro (Unix) and _migrate_legacy() copies the old\n"
        "~/.advprint folder once. THE PRINTTO BACKEND: without\n"
        "SumatraPDF the hub silent-prints through the Windows shell\n"
        '"printto" verb. Re-embed the console after any console edit:\n'
        "`python3 scripts/embed_console.py`. The 3.5.29 THE SIMPLE\n"
        "CONNECT + the 3.5.28 THE SETUP PANEL + FLEET PREMIUM & SECURE,\n"
        "the 3.5.27 THE FLEET, the 3.5.26 THE ONE PRINTER IP, the 3.5.25\n"
        "EXTENSION ZIP DELIVERY, the one-click mDNS firewall fix, DOMAIN\n"
        "MODE and the resolver drain fix are untouched. The hub still\n"
        "NEVER touches Windows IP/DNS settings - the only netsh calls\n"
        "are the advfirewall inbound-allow rules.\n"
        "`scripts/build-all.py` v3.5.30 keeps the full gate chain (CRX3\n"
        "pack + Chrome verify + embedded-copy sync, extension zip, NSIS\n"
        "Setup EXE with 42/42 File refs, the WSL-free pure-Python DEB and\n"
        "SHA256SUMS) and can also find makensis in\n"
        "`<tree>/.build-bin/makensis`.\n")
    if "## v3.5.30 build note" not in text:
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
        for must in (
                "AdvPrint-Pro-%s/tool/windows/portable/install/"
                "hub-stop.ps1" % V,
                "AdvPrint-Pro-%s/tool/windows/portable/install/"
                "FIX-MY-NETWORK-DHCP.bat" % V,
                "AdvPrint-Pro-%s/extension-signing/"
                "advprint-printer.pem" % V,
                "AdvPrint-Pro-%s/tool/windows/portable/installer/"
                "runtime/python311.dll" % V,
                "AdvPrint-Pro-%s/tool/crx3.py" % V,
                "AdvPrint-Pro-%s/tests/test_v3512.py" % V,
                "AdvPrint-Pro-%s/tests/test_v3529.py" % V,
                "AdvPrint-Pro-%s/tests/test_v3530.py" % V,
                "AdvPrint-Pro-%s/tests/conftest.py" % V,
                "AdvPrint-Pro-%s/scripts/smoke_v3529.py" % V,
                "AdvPrint-Pro-%s/scripts/smoke_v3530.py" % V,
                "AdvPrint-Pro-%s/scripts/package_3529.py" % V,
                "AdvPrint-Pro-%s/scripts/package_3530.py" % V,
                "AdvPrint-Pro-%s/scripts/bump_3529.py" % V,
                "AdvPrint-Pro-%s/scripts/bump_3530.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3529_engine.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3529_console.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3529_ext.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3530_engine.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3530_console.py" % V,
                "AdvPrint-Pro-%s/scripts/patch_3530_ext.py" % V,
                "AdvPrint-Pro-%s/scripts/relock_tests_3530.py" % V,
                "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.20.md" % V,
                "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.28.md" % V,
                "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.29.md" % V,
                "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.30.md" % V,
                "AdvPrint-Pro-%s/docs/AdvPrint-Pro-Full-Guide.html" % V,
                "AdvPrint-Pro-%s/MANIFEST-%s.txt" % (V, V)):
            assert must in names, must
        # the build-all must be the v3.5.25 one (keeps every older gate)
        ba = z.read("AdvPrint-Pro-%s/scripts/build-all.py" % V).decode()
        assert "build_deb_scannerproof" in ba
        assert "_read_visible" in ba
        assert "25. v3.5.28 THE SETUP PANEL" in ba
        assert "26. v3.5.29 THE SIMPLE CONNECT" in ba
        assert "27. v3.5.30 THE STEADY STATUS" in ba
        assert '"FIX-MY-NETWORK-DHCP.bat"' in ba
        # the hub must be the 3.5.30 one (THE STEADY STATUS release)
        hub = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V).decode()
        assert 'VERSION = "3.5.30"' in hub
        assert 'VERSION_NAME = ("v3.5.30 (THE STEADY STATUS' in hub
        # v3.5.30 THE STEADY STATUS markers
        assert "def _data_dir_default(" in hub
        assert "def _migrate_legacy(" in hub
        assert "    _migrate_legacy()\n" in hub
        assert 'def _win_printto(' in hub
        assert 'ShellExecuteW(' in hub and '"printto"' in hub
        assert 'if route == "/api/peers":' in hub
        assert 'if route == "/api/peers/remove":' in hub
        assert 'if _win_printto(path, target):' in hub
        assert 'details="peer added via /api/peers: %s" % norm' in hub
        # v3.5.29 THE SIMPLE CONNECT markers (carried)
        assert 'if route == "/connect/pair":' in hub
        assert 'if route == "/connect/status":' in hub
        assert 'wrong pairing token - open the hub console' in hub
        assert 'details="extension paired (SIMPLE CONNECT)"' in hub
        assert 'v3.5.29 THE SIMPLE CONNECT: the Connections card lives on' in hub
        # v3.5.27 THE FLEET markers (carried)
        assert '"fleet_role": "standalone",' in hub
        assert '"fleet_approve": False,' in hub
        assert 'def db_fleet_upsert_node(' in hub
        assert 'route == "/fleet/nodes"' in hub
        assert 'THE ZIP WAY' in hub
        assert 'EXT_ZIP_B64' in hub
        assert '"/extension/advprint-pro-extension.zip"' in hub
        assert '"hub_domain": "advprint.local"' in hub
        assert 'domain_default_migrate' in hub
        assert "THE RESOLVER DRAIN FIX" in hub
        assert '.fastprint-migrated-3521' in hub
        con = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/console.html" % V).decode()
        assert 'id="histRefresh"' in con
        assert 'id="docs-frame"' in con
        # v3.5.30 console markers
        assert 'id="peerHandoff"' in con
        assert 'id="peerAddBtn"' in con
        assert 'id="peerList"' in con
        assert "/api/peers/remove" in con
        assert "apPeerCard" in con
        assert '<div class="v">v%s</div>' % V in con
        assert con.count('(BOOT.version || "%s")' % V) == 3
        ext_bg = z.read("AdvPrint-Pro-%s/extension/background.js"
                        % V).decode()
        assert "const FAILS_BEFORE_OFFLINE = 3;" in ext_bg
        assert 'const STATE_ALARM = "advprint-state";' in ext_bg
        assert "async function refreshHubState(" in ext_bg
        assert "function markHubOk()" in ext_bg
        assert "function markHubAuth()" in ext_bg
        assert "function hubLabel(" in ext_bg
        ext_man = json = None
        import json as _json
        ext_man = _json.loads(z.read(
            "AdvPrint-Pro-%s/extension/manifest.json" % V).decode())
        assert ext_man["version"] == V
        # byte-identical twins inside the zip
        twin_a = z.read("AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V)
        twin_b = z.read("AdvPrint-Pro-%s/tool/windows/portable/hub/"
                        "advprint.py" % V)
        assert twin_a == twin_b
        # version data in ALL files - no 3.5.29 leftovers in bump surfaces
        for rel, forbidden in (
                ("AdvPrint-Pro-%s/extension/manifest.json" % V,
                 '"version": "3.5.29"'),
                ("AdvPrint-Pro-%s/VERSION.txt" % V, "3.5.29 - built"),
                ("AdvPrint-Pro-%s/installer/setup.nsi" % V, "3.5.29"),
                ("AdvPrint-Pro-%s/installer/deb/DEBIAN/control" % V,
                 "3.5.29"),
                ("AdvPrint-Pro-%s/extension/popup.html" % V,
                 'id="ver">v3.5.29<'),
                ("AdvPrint-Pro-%s/extension/content/api.js" % V,
                 '_apVerFallback = "3.5.29"'),
                ("AdvPrint-Pro-%s/extension/options.html" % V,
                 "\u00b7 v3.5.29")):
            assert forbidden not in z.read(rel).decode(errors="replace"), \
                "%s still carries %r" % (rel, forbidden)
        # the installer carries the 1-Run 2-Open-the-guide finish flow
        nsi = z.read("AdvPrint-Pro-%s/installer/setup.nsi" % V).decode()
        assert "!define MUI_FINISHPAGE_RUN" in nsi
        assert "!define MUI_FINISHPAGE_SHOWREADME" in nsi
        assert ('firewall add rule name="AdvPrint Pro mDNS" dir=in '
                'action=allow protocol=UDP localport=5353') in nsi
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
        assert "27. v3.5.30 THE STEADY STATUS" in ba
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
    assert "advprint-pro-extension.zip" in gb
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
