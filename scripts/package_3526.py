#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.26 - package the release:
#   0. MANIFEST-3.5.26.txt  generated from the actual tree
#   1. download/AdvPrint-Pro-3.5.26-src.zip   complete A-Z source
#      (MANIFEST-locked, signing key + bundled runtime included,
#      build intermediates excluded - build-all.py regenerates them)
#   2. download/AdvPrint-Pro-BuildKit-Windows-v3.5.26.zip
#      the 6-file Windows build kit (with the v3.5.26 build-all.py -
#      THE ONE PRINTER IP release)
#   3. download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.26.md
#      the step-by-step Windows build guide for this release
#   4. download/RELEASE-NOTES-v3.5.26.md
#   5. download/AdvPrint-Pro-Full-Guide-3.5.26.html  the fresh,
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

ROOT = "/home/z/my-project/work/ap3522/AdvPrint-Pro-3.5.22"
OUT = "/home/z/my-project/download"
V = "3.5.26"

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
        "v3.5.26 - THE ONE PRINTER IP - THE URL YOU TYPE STAYS - on",
        "the clean 3.5.25 base. Root cause: every server-side printer",
        "URL was built from lan_ip() (the DEFAULT-ROUTE address), so on",
        "a hub PC with two live IPv4s on the same subnet (Wi-Fi +",
        "Ethernet, or a VPN/virtual adapter) the QR codes, the IPP",
        "printer-uri-supported list, the mDNS A record and the boot JSON",
        "advertised the OTHER 192.168.1.x address than the one the LAN",
        "knows the hub by - and Windows, which binds an added queue to",
        "the ADVERTISED URI and merges discovery + manual add by the",
        "printer UUID, silently rewrote a manually typed",
        "ipp://192.168.1.101 queue into ipp://192.168.1.102. THE FIX:",
        "def printer_ip() - ONE canonical address (the hub_ip pin when",
        "set, else the IPv4 sharing the default gateway's subnet /24,",
        "else the old probe) used by EVERY surface (IPP URIs, queue",
        "URLs, send/invite, both QR payloads, selftest, landing page,",
        "mDNS A record, boot JSON, /health). THE URL YOU TYPE STAYS: the",
        "EXACT URI the client asked for now LEADS printer-uri-supported.",
        "THE CONSOLE: the add-printer card leads with the canonical URL",
        "row (PRINTER IP badge), lists every interface IP as a copyable",
        "ipp:// chip and grows the Printer-IP picker (POST /config",
        "hub_ip, validated against this PC's own IPv4s). MULTIHOMED mDNS:",
        "every announce/answer carries the hub's OTHER IPv4s as extra A",
        "records. Carried: the 3.5.25 EXTENSION ZIP DELIVERY (the ZIP",
        "way in, the auto-deleted .crx out) + the one-click mDNS",
        "firewall fix, the 3.5.24 DOMAIN MODE RELIABILITY and every",
        "older feature.",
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
    """download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.26.md - the tree guide
    with the version header bumped + a v3.5.26 note on top."""
    src = os.path.join(ROOT, "docs", "BUILD-WINDOWS.md")
    text = open(src, encoding="utf-8").read()
    text = text.replace("3.5.16", V)
    header = (
        "\n---\n\n"
        "## v3.5.26 build note\n\n"
        "This release is the clean v3.5.25 source + THE ONE PRINTER IP.\n"
        "Root cause of the \"the printer auto goes to the other IP\"\n"
        "report: every server-side printer URL was built from lan_ip()\n"
        "(the DEFAULT-ROUTE address) - on a two-NIC hub PC the QR codes,\n"
        "the IPP printer-uri-supported list, the mDNS A record and the\n"
        "boot JSON advertised the OTHER 192.168.1.x address than the one\n"
        "the LAN knows the hub by, and Windows binds the added queue to\n"
        "the ADVERTISED URI. The fix: def printer_ip() (the hub_ip pin,\n"
        "else the default-gateway-subnet IPv4, else the old probe) used\n"
        "by EVERY surface; the client-requested URI now LEADS\n"
        "printer-uri-supported so a manually typed URL stays; the console\n"
        "add-printer card leads with the canonical URL row + per-IP\n"
        "ipp:// chips + the Printer-IP picker (POST /config hub_ip); the\n"
        "mDNS announce/answer carries MULTIHOMED A records. Re-embed the\n"
        "console after any console edit:\n"
        "`python3 scripts/embed_console.py`. The 3.5.25 EXTENSION ZIP\n"
        "DELIVERY (embed step packs extension/ into EXT_ZIP_B64, served\n"
        "OPEN at /extension/advprint-pro-extension.zip), the one-click\n"
        "mDNS firewall fix, DOMAIN MODE, the resolver drain fix and the\n"
        "QR/caption match are untouched. The hub still NEVER touches\n"
        "Windows IP/DNS settings - the only netsh calls are the\n"
        "advfirewall inbound-allow rules.\n"
        "`scripts/build-all.py` v3.5.26 keeps the full gate chain (CRX3\n"
        "pack + Chrome verify + embedded-copy sync, extension zip, NSIS\n"
        "Setup EXE with 42/42 File refs, the WSL-free pure-Python DEB\n"
        "and SHA256SUMS) and can also find makensis in\n"
        "`<tree>/.build-bin/makensis`.\n")
    if "## v3.5.25 build note" not in text:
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
                     "AdvPrint-Pro-%s/tests/test_v3524.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3525.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3526.py" % V,
                     "AdvPrint-Pro-%s/tests/conftest.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_356.py" % V,
                     "AdvPrint-Pro-%s/scripts/build_guide_3521.py" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.20.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.21.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.22.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.24.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.25.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.26.md" % V,
                     "AdvPrint-Pro-%s/docs/AdvPrint-Pro-Full-Guide.html" % V,
                     "AdvPrint-Pro-%s/MANIFEST-%s.txt" % (V, V)):
            assert must in names, must
        # the build-all must be the v3.5.25 one (keeps every older gate)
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
        assert "20. v3.5.23 DOMAIN MODE" in ba
        assert "21. v3.5.24 DOMAIN MODE RELIABILITY" in ba
        assert "22. v3.5.25 EXTENSION DELIVERY FIX" in ba
        assert '"FIX-MY-NETWORK-DHCP.bat"' in ba
        # the hub must be the 3.5.26 one (THE ONE PRINTER IP release)
        hub = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V).decode()
        assert 'VERSION = "3.5.26"' in hub
        assert 'VERSION_NAME = ("v3.5.26 (THE ONE PRINTER IP' in hub
        assert "def printer_ip(" in hub
        assert "def default_gateway_ip(" in hub
        assert '"hub_ip": "",' in hub
        assert '"printer_ip": printer_ip(),' in hub
        assert 'if key == "hub_ip":' in hub
        assert 'THE ZIP WAY' in hub
        assert 'EXT_ZIP_B64' in hub
        assert 'def ext_zip_package(' in hub
        assert '"/extension/advprint-pro-extension.zip"' in hub
        assert '"application/zip"' in hub
        assert '"zip_url"' in hub and '"zip_version"' in hub
        assert '"install_hint"' in hub
        assert 'def mdns_firewall_allow()' in hub
        assert 'action == "fix-mdns-firewall"' in hub
        assert 'protocol=UDP localport=5353' in hub
        assert 'THE RESOLVER DRAIN FIX' in hub
        assert '"hub_domain": "advprint.local"' in hub
        assert 'domain_default_migrate' in hub
        assert '_mdns_socket_open(ip)' in hub
        assert 'want_unicast = addr[1] != _MDNS_PORT' in hub
        assert '"hub_mdns_fw": mdns_fw_rule_ok(),' in hub
        # v3.5.23 DOMAIN MODE markers
        assert '"hub_domain",             # v3.5.23 DOMAIN MODE' in hub
        assert '"hub_domain": str' in hub
        assert "_mdns_announce(" in hub
        assert "hub_domain must be a UNIQUE network" in hub
        assert '"hub_domain": (_mdns_state.get("dom") or None)' in hub
        assert '"hub_domain_cfg": (CFG.get("hub_domain") or "")' in hub
        assert '"hub_domain_conflict": (_mdns_state.get("dom_conflict")' \
            in hub
        # the served guide carries the ZIP way + the ipp:// doc fix
        block = hub.split('DOCS_HTML = r"""')[1].split('"""')[0]
        assert block.count("data:image/jpeg;base64,") == 18
        assert not re.search(r"3\.5\.\d", block)
        assert "ipp://" in block
        assert "advprint-pro-extension.zip" in block
        assert "Load unpacked" in block
        assert "<title>AdvPrint Pro - Full Guide</title>" in block
        assert "/docs/lan-sharing" in block
        assert "IPP Device" in block
        # carried guarantees
        assert "DASHBOARD_HTML = r\"\"\"" in hub
        assert "DASHBOARD_AUTH_ERROR_TMPL = r\"\"\"" in hub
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
        assert "@@SHORTTITLE@@" in hub
        assert 'DOCS_HTML = r"""<!DOCTYPE html>' in hub
        con = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/console.html" % V).decode()
        assert 'id="histRefresh"' in con
        assert "var _lastHiddenKey = null;" in con
        assert 'id="docs-frame"' in con
        assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in con
        assert 'id="hidePrintersCard"' in con
        assert 'Release notes</button>' not in con
        assert 'id="d-notes"' not in con
        # v3.5.22 ONE-UI console markers (carried)
        assert con.count('data-docs="') == 17
        assert 'id="histStatus"' in con and 'id="histLimit"' in con
        assert "function bindHistoryFilters()" in con
        assert "var _docsGen = 0;" in con
        assert '"&_=" + Date.now()' in con
        assert ("var _lastStats = null, _lastQueue = null, "
                "_lastPrinters = null, _lastCfg = null;") in con
        assert (".p-head .sub{font-size:12px;color:var(--muted);"
                "order:3;flex-basis:100%}") in con
        # v3.5.23 DOMAIN MODE console markers
        assert 'id="hubDomainChip"' in con
        assert 'id="hubDomainUrl"' in con
        assert 'id="hubDomainInput"' in con
        assert 'id="hubDomainSave"' in con
        assert 'id="hubDomainMsg"' in con
        assert 'id="ippUrlDomain"' in con
        assert 'id="ippGuideWinDomain"' in con
        assert 'id="ippGuideMacDomain"' in con
        assert "function ippUrlDomain()" in con
        assert "BOOT.hub_domain arrives with the page itself" in con
        # v3.5.25 EXTENSION DELIVERY console markers
        assert 'id="extZipCard"' in con
        assert "Download extension ZIP" in con
        assert "Download CRX (policy only)" in con
        assert "/extension/advprint-pro-extension.zip" in con
        assert 'id="hubDomainFwFix"' in con
        assert 'action: "fix-mdns-firewall"' in con
        assert "Android browsers do not resolve" in con
        assert "the Android add-printer path DOES speak mDNS" in con
        # v3.5.26 THE ONE PRINTER IP console markers
        assert 'id="ippUrlCanon"' in con
        assert 'id="ippCanonChip"' in con
        assert 'data-act="copy-ipp-canon"' in con
        assert 'id="ippIps"' in con
        assert 'id="hubIpSel"' in con
        assert 'id="hubIpSave"' in con
        assert 'id="hubIpMsg"' in con
        assert "function ippUrlCanon()" in con
        assert "function printerIpServer()" in con
        assert "BOOT.printer_ip" in con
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
        # version data in ALL files - no 3.5.25 leftovers in bump surfaces
        for rel, forbidden in (
                ("AdvPrint-Pro-%s/extension/manifest.json" % V,
                 '"version": "3.5.25"'),
                ("AdvPrint-Pro-%s/VERSION.txt" % V, "3.5.25 - built"),
                ("AdvPrint-Pro-%s/installer/setup.nsi" % V, "3.5.25"),
                ("AdvPrint-Pro-%s/installer/deb/DEBIAN/control" % V,
                 "3.5.25"),
                ("AdvPrint-Pro-%s/extension/popup.html" % V,
                 'id="ver">v3.5.25<'),
                ("AdvPrint-Pro-%s/extension/content/api.js" % V,
                 '_apVerFallback = "3.5.25"'),
                ("AdvPrint-Pro-%s/extension/options.html" % V,
                 "\u00b7 v3.5.25")):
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
        # v3.5.25: the UDP 5353 mDNS rule ships in the installer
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
        assert "12. v3.5.13 HISTORY VIEW LOCK" in ba
        assert "14. v3.5.17 HIDE PRINTERS" in ba
        assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
        assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
        assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
        assert "18. v3.5.21 FAST PRINT" in ba
        assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba
        assert "20. v3.5.23 DOMAIN MODE" in ba
        assert "21. v3.5.24 DOMAIN MODE RELIABILITY" in ba
        assert "22. v3.5.25 EXTENSION DELIVERY FIX" in ba
        assert "23. v3.5.26 THE ONE PRINTER IP" in ba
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
