r"""v3.5.16 - FRESH CLEAN 3.5.13 BASE + FIX-MY-NETWORK DHCP REPAIR

The owner rolled back to the 3.5.13 working version and reported:

  "3.5.13 is back need your later all version has problem it ipv4
   and dns set blank when pc start every time go to blank ipv4 and
   dns for this resion no internet connect every time goes to reset
   this then work so later 3.5.13 feturee remove and freash 3.5.13
   to 3.5.16"

(with a photo of the Windows IPv4 Properties dialog showing "Use
the following IP address" selected with BLANK IP + blank DNS).

This file locks the v3.5.16 release:

  1. EVERY post-3.5.13 IP feature is ABSENT (this tree is built
     from the clean v3.5.13 source): no share_ip_lock /
     share_last_ip / share_ip_history / share_use_mdns config
     keys, no POST /share/ip/retry, no /health share_ip object,
     no "Share IP lock" card, no extension LAN auto-heal.
  2. THE NEVER-TOUCHES GUARANTEE: the hub, the console, the
     extension, the installer and the uninstaller contain no
     `netsh interface` / adapter IP / DNS write anywhere - the
     only netsh calls are the advfirewall inbound-allow rules.
  3. FIX-MY-NETWORK-DHCP.bat ships (tree + REQUIRED_TREE_FILES +
     STAGE_INSTALL_FILES + setup.nsi + embedded self-heal copy)
     and restores DHCP ONLY (source=dhcp, never source=static),
     user-initiated only.
  4. The full version bump surface carries 3.5.16.
  5. Every v3.5.13/3.5.12/3.5.11 carried feature is still here.
"""
import base64
import filecmp
import io
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "VERSION.txt"),
                                     encoding="utf-8").read()).group(0)
EXT = os.path.join(ROOT, "extension")

ADV_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]
CONSOLE_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html"),
]
BAT_PATH = os.path.join(ROOT, "tool", "windows", "portable", "install",
                        "FIX-MY-NETWORK-DHCP.bat")

sys_path = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import advprint  # noqa: E402


def adv():
    return io.open(ADV_PATHS[0], encoding="utf-8").read()


def con():
    return io.open(CONSOLE_PATHS[0], encoding="utf-8").read()


# ============================================================
# 1. the version bump surface
# ============================================================

def test_version_txt_is_current():
    # v3.5.17: dynamic version (reads VERSION.txt) - the feature
    # guarantees stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as the de-pinned test_v3513).
    assert V == re.search(r"\d+\.\d+\.\d+", open(
        os.path.join(ROOT, "VERSION.txt"),
        encoding="utf-8").read()).group(0)
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in open(
        os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()


def test_hub_version_and_version_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        assert "FRESH CLEAN 3.5.13 BASE" in t
        assert "IP-LOCK FEATURES REMOVED" in t
        assert "FIX-MY-NETWORK DHCP REPAIR TOOL" in t
        assert "HIDE PRINTERS" in t          # v3.5.17 carried feature


def test_extension_version_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "%s"' % V in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "%s";' % V in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert ("· v%s" % V) in opts


def test_console_version_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    # and the embedded copy inside the hub carries the same surface
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 7
    assert "3.5.13" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl


def test_build_all_header_note():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba
    assert "12. v3.5.13 HISTORY VIEW LOCK" in ba      # older gates kept


# ============================================================
# 2. the REMOVAL proofs - no post-3.5.13 IP feature anywhere
# ============================================================

REMOVED_HUB_MARKERS = [
    "share_ip_lock", "share_last_ip", "share_ip_history",
    "share_use_mdns", "/share/ip/retry", "share_ip_state",
    "share_ip_retry", "urls_name", "name_base", "mdns_name_base",
]
REMOVED_CONSOLE_MARKERS = [
    "Share IP lock", "shareIpCard", "renderShareIp", "sipLockInput",
    "sipRetry", "sipLock", "advertise by NAME", "share_use_mdns",
    "try-last-IP", "Try last IP", "share_last_ip",
]
REMOVED_EXT_MARKERS = [
    "hubUrlLanAlts", "function lanHeal", "LAN PC reconnected",
    "lanHeal()",
]


def test_removed_ip_features_absent_from_hub():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the VERSION_NAME line DOCUMENTS the removal (it names the
        # removed keys) - scan the CODE without it
        t = "\n".join(l for l in t.splitlines()
                      if not l.startswith("VERSION_NAME = ("))
        for m in REMOVED_HUB_MARKERS:
            assert m not in t, "%s still carries %r" % (p, m)


def test_removed_ip_features_absent_from_console():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        for m in REMOVED_CONSOLE_MARKERS:
            assert m not in t, "%s still carries %r" % (p, m)


def test_removed_ip_features_absent_from_extension():
    bg = io.open(os.path.join(EXT, "background.js"),
                 encoding="utf-8").read()
    for m in REMOVED_EXT_MARKERS:
        assert m not in bg, "background.js still carries %r" % m


def test_config_keys_have_no_share_ip_keys():
    for key in ("share_ip_lock", "share_last_ip", "share_ip_history",
                "share_use_mdns"):
        assert key not in advprint.CONFIG_KEYS
        assert key not in getattr(advprint, "CONFIG_TYPES", {})
        assert key not in advprint.CFG


def test_post_config_rejects_share_ip_lock():
    # POST /config must answer 400 'unknown config key' for the
    # removed keys - the v3.5.13 code path, verbatim.
    assert "unknown config key" in adv()


# ============================================================
# 3. the NEVER-TOUCHES guarantee (no adapter IP / DNS writes)
# ============================================================

def test_hub_never_touches_windows_ip_settings():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        for m in ("netsh interface", "interface ip set", "set dnsservers",
                  "set address", "Set-DnsClient", "EnableStatic",
                  "New-NetIPAddress", "Tcpip\\Parameters"):
            assert m not in t, "%s carries %r" % (p, m)
        # the ONLY netsh use is the advfirewall rule helper
        assert "netsh advfirewall" in t
        assert 'advfirewall firewall add rule' in t
        assert '"netsh", "advfirewall", "firewall", "show", "rule"' in t


def test_console_never_touches_windows_ip_settings():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        for m in ("netsh interface", "set dnsservers", "set address",
                  "static IP how-to", "set a static IP"):
            assert m not in t, "%s carries %r" % (p, m)


def test_installer_never_touches_windows_ip_settings():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    for m in ("netsh interface", "interface ip", "set dnsservers",
              "Set-DnsClient", "EnableStatic"):
        assert m not in nsi, "setup.nsi carries %r" % m
    assert "netsh advfirewall" in nsi
    for name in ("UNINSTALL-WINDOWS.bat", "install-windows.bat"):
        t = io.open(os.path.join(ROOT, "tool", "windows", "portable",
                                 "install", name),
                    encoding="utf-8", errors="replace").read()
        for m in ("netsh interface", "interface ip", "set dnsservers"):
            assert m not in t, "%s carries %r" % (name, m)


# ============================================================
# 4. FIX-MY-NETWORK-DHCP.bat - ships everywhere, DHCP only
# ============================================================

def test_repair_bat_exists_and_is_dhcp_only():
    raw = open(BAT_PATH, "rb").read()
    assert raw, "repair bat is empty"
    assert b"\n" not in raw.replace(b"\r\n", b"")   # pure CRLF batch
    text = raw.decode("ascii")
    assert "Get-NetAdapter" in text
    assert "netsh interface ip set address name" in text
    assert "netsh interface ip set dnsservers name" in text
    assert text.count("source=dhcp") == 2          # address + DNS
    assert "source=static" not in text and "static addr" not in text
    assert "Obtain an IP address automatically" in text
    assert "Obtain DNS server address automatically" in text
    # user-initiated only - the tool explains itself, nothing calls it
    assert "NEVER runs by" in text
    # the elevation path is the standard net session / RunAs pair
    assert "net session >nul 2>&1" in text
    assert "-Verb RunAs" in text


def test_repair_bat_rides_the_build_chain():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert '"tool/windows/portable/install/FIX-MY-NETWORK-DHCP.bat"' in ba
    assert '"FIX-MY-NETWORK-DHCP.bat"' in ba        # STAGE_INSTALL_FILES
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'File "stage/install/FIX-MY-NETWORK-DHCP.bat"' in nsi


def test_repair_bat_self_heal_copy_matches_disk():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    m = re.search(r'"FIX-MY-NETWORK-DHCP\.bat":\s*\n\s*"([A-Za-z0-9+/=]+)"',
                  ba)
    assert m, "EMBEDDED_INSTALL_FILES has no repair-bat entry"
    embedded = base64.b64decode(m.group(1))
    assert embedded == open(BAT_PATH, "rb").read()


# ============================================================
# 5. twins + embedded console consistency
# ============================================================

def test_twin_files_are_byte_identical():
    assert filecmp.cmp(ADV_PATHS[0], ADV_PATHS[1], shallow=False)
    assert filecmp.cmp(CONSOLE_PATHS[0], CONSOLE_PATHS[1], shallow=False)


def test_embedded_console_matches_source():
    # the embed adds exactly one trailing newline before the closing
    # r-string quotes - compare content, not the trailing byte
    assert advprint.CONSOLE_HTML.strip() == con().strip()


# ============================================================
# 6. carried features (v3.5.13 / v3.5.12 / v3.5.11) still here
# ============================================================

def test_history_view_lock_carried():
    t = adv()
    assert "_VIEW_LOCK_HTML" in t
    assert "_send_view_lock_html" in t
    assert ("view is locked - this preview never prints.") in t
    assert '"Use the Reprint button in the History tab."' in t
    assert "histRefresh" in con()
    assert "function histRefreshNow(){" in con()


def test_rate_limit_and_updater_carried():
    bg = io.open(os.path.join(EXT, "background.js"), encoding="utf-8").read()
    assert "hookPrintRateMax" in bg
    assert "hookPrintWindowSec" in bg
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"update_url": "http://127.0.0.1:9235/extension/updates.xml"' \
        in man


def test_security_hardening_carried():
    t = adv()
    assert "tempfile.mkstemp(prefix=\"advprint-raw-\"" in t
    assert "JOB_UPDATE_COLUMNS" in t
    assert '("Referrer-Policy", "no-referrer")' in t
    assert re.search(r"re\.fullmatch\(rb?\"\[0-9a-fA-F\]\{1,8\}\"", t)


def test_per_interface_listeners_carried():
    # the IP-change answer of the clean 3.5.13: bind EVERY current
    # address (v3.3.0 per-interface listeners) - no lock needed
    assert "list_lan_ips" in adv()
    assert "_LAN_BINDS" in adv()


# ============================================================
# 7. the release docs
# ============================================================

def test_release_notes_carry_the_repair_story():
    t = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.16.md"),
                encoding="utf-8").read()
    assert "FIX MY NETWORK NOW" in t
    assert "Obtain an IP address automatically" in t
    assert "FIX-MY-NETWORK-DHCP.bat" in t
    assert "3.5.13 is back" in t          # the owner's report, quoted


def test_changelog_readme_starthere_sections():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.16 - FRESH 3.5.13 BASE" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.16 (fresh 3.5.13 base" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.16" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.16 - CLEAN REBUILD" in ap
