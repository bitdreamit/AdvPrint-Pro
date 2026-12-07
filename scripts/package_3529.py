#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.29 - package the release:
#   0. MANIFEST-3.5.28.txt  generated from the actual tree
#   1. download/AdvPrint-Pro-3.5.29-src.zip   complete A-Z source
#      (MANIFEST-locked, signing key + bundled runtime included,
#      build intermediates excluded - build-all.py regenerates them)
#   2. download/AdvPrint-Pro-BuildKit-Windows-v3.5.29.zip
#      the 6-file Windows build kit (with the v3.5.29 build-all.py -
#      THE SIMPLE CONNECT release)
#   3. download/AdvPrint-Pro-BUILD-WINDOWS-v3.5.29.md
#      the step-by-step Windows build guide for this release
#   4. download/RELEASE-NOTES-v3.5.29.md
#   5. download/AdvPrint-Pro-Full-Guide-3.5.29.html  the fresh,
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

ROOT = "/home/z/my-project/work/ap3529/ap28/AdvPrint-Pro-3.5.28"
OUT = "/home/z/my-project/download"
V = "3.5.29"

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
        "v3.5.29 - THE SIMPLE CONNECT - on the clean 3.5.28 base. The",
        "owner: no install hub only chrome extention center pc ip:port",
        "and token add click connect but not connect it; the center hub",
        "is too complicated; connect extension hits the center hub, the",
        "center hub shows the list, then Allow - simple, fast,",
        "professional. THE SIMPLE CONNECT: POST /connect/pair + GET",
        "/connect/status answer on EVERY hub role (the token IS the",
        "approval - no role switch, no join link, no PENDING friction),",
        "the extension lands in the node registry and the console",
        "CONNECTIONS CARD (first card on Fleet, every role) lists the",
        "extensions + PCs paired with THIS hub; the popup's mode radio",
        "picks itself from the typed address and Connect does the REAL",
        "handshake (the pill names the hub or the exact reason: wrong",
        "token / firewall TCP 9235); the extension's OWN options view",
        "shows only its printer + its history on the center hub.",
        "Carried: THE SETUP PANEL + FLEET PREMIUM & SECURE (3.5.28),",
        "THE FLEET (3.5.27), THE ONE PRINTER IP (3.5.26) and every",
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
        "## v3.5.29 build note\n\n"
        "This release is the clean v3.5.28 source + THE SIMPLE CONNECT.\n"
        "POST /connect/pair + GET /connect/status answer on EVERY hub\n"
        "role: ONE pairing call - the extension sends {ext_id, name,\n"
        "version} + the hub token, the hub answers with its name /\n"
        "version / default printer and lists the extension in its\n"
        "registry (approved=1 - THE TOKEN IS THE APPROVAL; 401 with the\n"
        "plain-words fix on a wrong token; the pair is audited). THE\n"
        "CONNECTIONS CARD sits FIRST on Console > Fleet on EVERY role\n"
        "(ONLINE chips, Remove, Approve when pending) and /fleet/nodes\n"
        "answers on every role (the central-only gate is gone). THE\n"
        "POPUP's mode radio picks itself from the typed address and\n"
        "Connect does the REAL handshake - the pill goes green with the\n"
        "hub's own name or the exact reason (wrong token / cannot reach\n"
        "+ the TCP 9235 firewall hint). THE EXTENSION'S OWN OPTIONS\n"
        "VIEW: when it prints through ANOTHER PC's hub, the options\n"
        "page shows ONLY its own printer + its own history on THAT hub.\n"
        "Re-embed the console after any console edit:\n"
        "`python3 scripts/embed_console.py`. The 3.5.28 THE SETUP PANEL\n"
        "+ FLEET PREMIUM & SECURE, the 3.5.27 THE FLEET, the 3.5.26 THE\n"
        "ONE PRINTER IP, the 3.5.25 EXTENSION ZIP DELIVERY, the one-click\n"
        "mDNS firewall fix, DOMAIN MODE and the resolver drain fix are\n"
        "untouched. The hub still NEVER touches Windows IP/DNS settings\n"
        "- the only netsh calls are the advfirewall inbound-allow rules.\n"
        "`scripts/build-all.py` v3.5.29 keeps the full gate chain (CRX3\n"
        "pack + Chrome verify + embedded-copy sync, extension zip, NSIS\n"
        "Setup EXE with 42/42 File refs, the WSL-free pure-Python DEB and\n"
        "SHA256SUMS) and can also find makensis in\n"
        "`<tree>/.build-bin/makensis`.\n")
    if "## v3.5.29 build note" not in text:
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
                     "AdvPrint-Pro-%s/tests/test_v3527.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3528.py" % V,
                     "AdvPrint-Pro-%s/tests/test_v3529.py" % V,
                     "AdvPrint-Pro-%s/tests/conftest.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3527.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3528.py" % V,
                     "AdvPrint-Pro-%s/scripts/smoke_v3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3527.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3528.py" % V,
                     "AdvPrint-Pro-%s/scripts/package_3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/depin_3528.py" % V,
                     "AdvPrint-Pro-%s/scripts/depin_3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/depin2_3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3520.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3521.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3522.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3524.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3525.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3526.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3527.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3528.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/patch_3529_engine.py" % V,
                     "AdvPrint-Pro-%s/scripts/patch_3529_console.py" % V,
                     "AdvPrint-Pro-%s/scripts/patch_3529_ext.py" % V,
                     "AdvPrint-Pro-%s/scripts/shots_3529.py" % V,
                     "AdvPrint-Pro-%s/scripts/bump_356.py" % V,
                     "AdvPrint-Pro-%s/scripts/build_guide_3521.py" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.20.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.21.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.22.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.24.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.25.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.26.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.27.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.28.md" % V,
                     "AdvPrint-Pro-%s/docs/RELEASE-NOTES-v3.5.29.md" % V,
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
        assert "23. v3.5.26 THE ONE PRINTER IP" in ba
        assert "24. v3.5.27 THE FLEET" in ba
        assert "25. v3.5.28 THE SETUP PANEL" in ba
        assert "26. v3.5.29 THE SIMPLE CONNECT" in ba
        assert '"FIX-MY-NETWORK-DHCP.bat"' in ba
        # the hub must be the 3.5.28 one (THE SETUP PANEL release)
        hub = z.read(
            "AdvPrint-Pro-%s/tool/unix/hub/advprint.py" % V).decode()
        assert 'VERSION = "3.5.29"' in hub
        assert 'VERSION_NAME = ("v3.5.29 (THE SIMPLE CONNECT' in hub
        # v3.5.29 THE SIMPLE CONNECT markers
        assert 'if route == "/connect/pair":' in hub
        assert 'if route == "/connect/status":' in hub
        assert 'wrong pairing token - open the hub console' in hub
        assert 'details="extension paired (SIMPLE CONNECT)"' in hub
        assert 'v3.5.29 THE SIMPLE CONNECT: the Connections card lives on' in hub
        # v3.5.27 THE FLEET markers (carried)
        assert '"fleet_role": "standalone",' in hub
        assert '"fleet_central_url": "",' in hub
        assert '"fleet_keep_local": True,' in hub
        assert '"fleet_share_history": True,' in hub
        assert '"fleet_role",             # v3.5.27 THE FLEET' in hub
        assert '"fleet_approve",          # v3.5.28 FLEET PREMIUM (bool)' in hub
        assert '"fleet_node_limit",       # v3.5.28 FLEET PREMIUM' in hub
        assert '"fleet_history_days",     # v3.5.28 FLEET PREMIUM' in hub
        assert '"fleet_join_nonce",       # v3.5.28 FLEET SECURE' in hub
        assert '"fleet_approve": False,' in hub
        assert '"fleet_node_limit": 0,' in hub
        assert '"fleet_history_days": 0,' in hub
        assert '"fleet_join_nonce": "",' in hub
        assert 'def db_fleet_set_approved(' in hub
        assert 'def db_fleet_node_approved(' in hub
        assert 'def db_fleet_audit(' in hub
        assert 'def db_fleet_prune_history(' in hub
        assert 'CREATE TABLE IF NOT EXISTS fleet_audit' in hub
        assert 'route == "/fleet/approve"' in hub
        assert 'route == "/fleet/rotate-join"' in hub
        assert 'FLEET_BEAT_MIN_SECONDS = 5.0' in hub
        assert ('REDACT_KEYS = ("token", "fleet_token", '
                '"fleet_join_nonce")') in hub
        assert 'def fleet_share_paused()' in hub
        assert 'def fleet_heartbeat_once()' in hub
        assert 'def fleet_sync_tick()' in hub
        assert 'def fleet_proxy_history(' in hub
        assert 'def fleet_join_page_html(' in hub
        assert 'def db_fleet_upsert_node(' in hub
        assert 'def db_fleet_add_events(' in hub
        assert 'def db_fleet_jobs(' in hub
        assert 'CREATE TABLE IF NOT EXISTS fleet_nodes' in hub
        assert 'CREATE TABLE IF NOT EXISTS fleet_jobs' in hub
        assert 'route == "/fleet/join"' in hub
        assert 'route in ("/fleet/register", "/fleet/heartbeat")' in hub
        assert 'route == "/fleet/remove"' in hub
        assert 'route == "/fleet/nodes"' in hub
        assert 'route == "/fleet/history"' in hub
        assert '"/fleet/join",  # v3.5.27 THE FLEET' in hub
        assert '"/fleet/register",  # v3.5.27 THE FLEET' in hub
        assert 'route == "/fleet/audit"' in hub
        assert 'if key == "fleet_role":' in hub
        assert 'if key == "fleet_central_url":' in hub
        assert 'if key == "fleet_node_limit":' in hub
        assert 'if key == "fleet_join_nonce":' in hub
        assert '"fleet_role": fleet_role(),' in hub
        assert '"fleet_approve": bool(CFG.get("fleet_approve", False)),' in hub
        assert '"fleet_pending": (sum(1 for n in db_fleet_nodes()' in hub
        assert '"fleet_join_url": (fleet_join_url()' in hub
        assert '"fleet_nodes": (fleet_nodes_count_safe()' in hub
        assert '"fleet_share_paused": fleet_share_paused(),' in hub
        assert 'and not fleet_share_paused())' in hub
        assert 'FLEET_HEARTBEAT_SECONDS = 20.0' in hub
        assert 'FLEET_ROWS_MAX = 5000' in hub
        assert 'REDACT_KEYS = ("token", "fleet_token", "fleet_join_nonce")' \
            in hub
        assert 'if (q.get("fleet") or [""])[0] == "1" and' in hub
        assert 'try:\n                fleet_sync_tick()' in hub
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
        assert con.count('data-docs="') == 18   # v3.5.27: + Fleet
        # v3.5.27 THE FLEET console markers
        assert 'data-tab="fleet"' in con
        assert 'id="p-fleet"' in con
        assert 'id="fleetRoles"' in con
        assert 'data-role="central"' in con
        assert 'id="fleetJoinLink"' in con
        assert 'id="fleetJoinCopy"' in con
        assert 'id="fleetNodesTbl"' in con
        assert 'id="fleetConnState"' in con
        assert 'id="fleetKeepLocal"' in con
        assert 'id="fleetShareHist"' in con
        assert 'id="fleetDisconnectBtn"' in con
        assert 'id="fleetConnectBtn"' in con
        assert 'id="fleetJoinInput"' in con
        assert 'data-fleetdel' in con
        assert 'id="fleetHistTbl"' in con
        # v3.5.28 FLEET PREMIUM + SECURE console markers
        assert 'id="fleetApprove"' in con
        assert 'id="fleetLimitSel"' in con
        assert 'id="fleetKeepSel"' in con
        assert 'id="fleetRotateBtn"' in con
        assert 'id="fleetNonceChip"' in con
        assert 'id="fleetAuditTbl"' in con
        assert 'id="fleetPendingNote"' in con
        assert 'data-fleetapprove' in con
        assert 'data-fleetdeny' in con
        assert '<th>State</th>' in con
        assert 'Premium controls' in con
        assert '"/fleet/audit?limit=120"' in con
        assert '"/fleet/rotate-join"' in con
        assert '"/fleet/approve"' in con
        assert "function fleetRoleNow()" in con
        assert "function renderFleet()" in con
        assert "function loadFleetData()" in con
        assert 'var fleetRow = j.origin === "fleet";' in con
        assert "esc(j.node_name)" in con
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
        # v3.5.27 THE FLEET: the extension hub-address setting (carried)
        ojs = z.read("AdvPrint-Pro-%s/extension/options.js" % V).decode()
        assert 'const DEFAULT_HUB = "http://127.0.0.1:9235";' in ojs
        assert "function normHub(" in ojs
        assert 'storage.local.set({ hubUrl: v })' in ojs
        assert "saveHub" in ojs
        ohtml = z.read(
            "AdvPrint-Pro-%s/extension/options.html" % V).decode()
        assert 'id="hubRow"' in ohtml and 'id="saveHub"' in ohtml
        assert "center PC" in ohtml
        # v3.5.28 THE SETUP PANEL: the popup panel + per-hub memories
        pop = z.read("AdvPrint-Pro-%s/extension/popup.html" % V).decode()
        assert 'id="setup"' in pop and 'aria-controls="setupPanel"' in pop
        assert 'id="setupPanel" hidden' in pop
        assert 'id="hubUrlInp"' in pop and 'id="hubTokInp"' in pop
        assert 'id="bConnectHub"' in pop
        assert 'name="hubSrc"' in pop and 'value="center"' in pop
        assert 'id="ver">v3.5.29<' in pop
        pjs = z.read("AdvPrint-Pro-%s/extension/popup.js" % V).decode()
        assert "advSetupOpen" in pjs and "advPrinterMem" in pjs
        assert "hubKeyOf" in pjs and "activeHub" in pjs
        bg28 = z.read("AdvPrint-Pro-%s/extension/background.js" % V).decode()
        assert 'case "hubConnect"' in bg28 and 'case "extHistory"' in bg28
        assert "advHistoryMem" in bg28 and "hubKeyOfUrl" in bg28
        assert "active_is_center" in bg28
        assert "hookPrintRateMax" in z.read(
            "AdvPrint-Pro-%s/extension/background.js" % V).decode()
        assert "hubUrlLanAlts" not in z.read(
            "AdvPrint-Pro-%s/extension/background.js" % V).decode()
        # v3.5.29 THE SIMPLE CONNECT console + extension markers
        assert 'id="fleetConnectCard"' in con
        assert 'id="connTbl"' in con
        assert 'id="connCount"' in con
        assert '<b>Simple connect:</b>' in con
        assert 'var p1 = api("/fleet/nodes")' in con
        pjs29 = z.read(
            'AdvPrint-Pro-%s/extension/popup.js' % V).decode()
        assert 'isLoopback ? "local" : "center"' in pjs29
        assert '(r.hub_name ? " - " + r.hub_name : "")' in pjs29
        bg29 = z.read(
            'AdvPrint-Pro-%s/extension/background.js' % V).decode()
        assert 'act2.url + "/connect/pair"' in bg29
        assert 'hub_name: hubName, hub_version: hubVer' in bg29
        assert 'allow inbound TCP 9235' in bg29
        ohtml29 = z.read(
            'AdvPrint-Pro-%s/extension/options.html' % V).decode()
        assert 'id="ownPanel"' in ohtml29
        assert 'MY PRINTER ON THIS HUB' in ohtml29
        assert 'MY PRINT HISTORY ON THIS HUB' in ohtml29
        ojs29 = z.read(
            'AdvPrint-Pro-%s/extension/options.js' % V).decode()
        assert 'async function showOwnPanel' in ojs29
        assert '"/connect/status"' in ojs29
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
        # version data in ALL files - no 3.5.27 leftovers in bump surfaces
        for rel, forbidden in (
                ("AdvPrint-Pro-%s/extension/manifest.json" % V,
                 '"version": "3.5.28"'),
                ("AdvPrint-Pro-%s/VERSION.txt" % V, "3.5.28 - built"),
                ("AdvPrint-Pro-%s/installer/setup.nsi" % V, "3.5.28"),
                ("AdvPrint-Pro-%s/installer/deb/DEBIAN/control" % V,
                 "3.5.28"),
                ("AdvPrint-Pro-%s/extension/popup.html" % V,
                 'id="ver">v3.5.28<'),
                ("AdvPrint-Pro-%s/extension/content/api.js" % V,
                 '_apVerFallback = "3.5.28"'),
                ("AdvPrint-Pro-%s/extension/options.html" % V,
                 "\u00b7 v3.5.28")):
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
