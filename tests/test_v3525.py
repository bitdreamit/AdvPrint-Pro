"""v3.5.25 - EXTENSION DELIVERY FIX - the ZIP way in, the auto-deleted
.crx out + the one-click mDNS firewall fix.

The owner asked (3.5.25):
  "advprint.local only same pc work diffrentpc not work. but main
   problem download extention crx automatically block by browser not
   installed and nor download complete browser auto delete this
   extention .crx fixed 3.5.25 based on 3.5.24"

This file locks the v3.5.25 release:
  1. the version bump surface carries 3.5.25 (both twins),
  2. THE EXTENSION ZIP DELIVERY - the hub embeds the unpacked
     extension as a zip (EXT_ZIP_B64) and serves it OPEN at
     /extension/advprint-pro-extension.zip (application/zip
     attachment); /extension/info carries zip_url + the hint; the
     /extension landing page leads with the ZIP + steps,
  3. the ONE UI Extension tab leads with "Install on this PC - the
     ZIP way" (one-click Download extension ZIP + the 4-step
     Load-unpacked guide) and the Download CRX button is re-labelled
     (policy only) with the Chrome-deletes-.crx warning,
  4. THE ONE-CLICK mDNS FIREWALL FIX - mdns_firewall_allow() + the
     fix-mdns-firewall tool action + the LAN-card Fix firewall (UAC)
     button; the Android .local note rides the Domain card,
  5. every carried guarantee (3.5.24 DOMAIN MODE RELIABILITY, 3.5.23
     DOMAIN MODE, ...) is untouched (test_v3524 runs beside this file).
"""
import base64
import io
import json
import os
import re
import zipfile

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT_DIR = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)

CONSOLE_PATHS = [os.path.join(HUB_DIR, "console.html"),
                 os.path.join(UNIX_HUB, "console.html")]
ADV_PATHS = [os.path.join(HUB_DIR, "advprint.py"),
             os.path.join(UNIX_HUB, "advprint.py")]
EXT_ZIP_ROUTE = "/extension/advprint-pro-extension.zip"


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def console():
    return io.open(os.path.join(UNIX_HUB, "console.html"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.25)
# ============================================================

def test_v3525_version_surface():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()
    assert re.fullmatch(r"\d+\.\d+\.\d+", V), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # the new release story + every carried story
        assert "EXTENSION DELIVERY FIX" in t
        assert "THE ZIP WAY" in t
        assert "THE ONE-CLICK mDNS FIREWALL FIX" in t
        assert "advprint.local" in t
        assert "CARRIED FROM v3.5.24 UNCHANGED" in t
        assert "CARRIED FROM v3.5.23 UNCHANGED" in t
        assert "DOMAIN MODE RELIABILITY" in t
    assert '"version": "%s"' % V in io.open(
        os.path.join(EXT_DIR, "manifest.json"), encoding="utf-8").read()
    assert 'var _apVerFallback = "%s";' % V in io.open(
        os.path.join(EXT_DIR, "content", "api.js"),
        encoding="utf-8").read()
    i18n = io.open(os.path.join(EXT_DIR, "i18n.js"),
                   encoding="utf-8").read()
    assert i18n.count('"Version %s - AdvPrint Pro' % V) == 1
    assert "সংস্করণ %s - AdvPrint Pro" % V in i18n
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.24", "3.5.23", "3.5.22", "3.5.21", "3.5.20",
                  "3.5.19", "3.5.18", "3.5.17"):
        assert old_v not in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "22. v3.5.25 EXTENSION DELIVERY FIX" in ba
    assert "21. v3.5.24 DOMAIN MODE RELIABILITY" in ba   # history kept


def test_v3525_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    assert "## v3.5.25 - EXTENSION DELIVERY FIX" in ch
    assert "## v3.5.24 - DOMAIN MODE RELIABILITY" in ch   # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.25 (EXTENSION DELIVERY FIX" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.25 - EXTENSION DELIVERY FIX" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.25 - EXTENSION DELIVERY FIX" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.25.md"),
                 encoding="utf-8").read()
    assert "THE EXTENSION ZIP DELIVERY" in rn
    assert EXT_ZIP_ROUTE in rn
    assert "fix-mdns-firewall" in rn
    # the guide teaches the ZIP way + the .crx warning
    gd = io.open(os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html"),
                 encoding="utf-8").read()
    assert EXT_ZIP_ROUTE in gd
    assert "This file may be dangerous" in gd
    assert "Load unpacked" in gd


# ============================================================
# 2. THE EXTENSION ZIP DELIVERY
# ============================================================

def test_v3525_ext_zip_embedded_and_valid():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        m = re.search(r'^EXT_ZIP_B64 = "([A-Za-z0-9+/=]+)"$', t, re.M)
        assert m, "EXT_ZIP_B64 placeholder not filled in %s" % p
        raw = base64.b64decode(m.group(1))
        assert raw[:2] == b"PK", "the embedded zip is not a zip"
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            names = zf.namelist()
            assert "manifest.json" in names, names[:8]
            man = json.loads(zf.read("manifest.json").decode("utf-8"))
            assert man.get("version") == V, man.get("version")
            # manifest at the ROOT - Load unpacked needs that
            assert not any(n.startswith("/") for n in names)
    # the runtime helper serves exactly that zip
    z = advprint.ext_zip_package(force=True)
    assert z and z["data"][:2] == b"PK"
    assert z["name"] == "AdvPrint-Pro-Extension-%s.zip" % V
    assert z["version"] == V


def test_v3525_zip_route_info_and_landing_source():
    t = adv()
    # the route: open, application/zip, attachment
    assert 'route == "%s"' % EXT_ZIP_ROUTE in t
    i = t.index('route == "%s"' % EXT_ZIP_ROUTE)
    seg = t[i:t.index("if route == \"/extension/info\"", i)]
    assert '"application/zip"' in seg
    assert "Content-Disposition" in seg and "attachment" in seg
    assert "ext_zip_package()" in seg
    # /extension/info carries the zip surface
    i = t.index('route == "/extension/info"')
    seg = t[i:t.index("if route == \"/extension\"", i)]
    assert '"zip_url"' in seg and "advprint-pro-extension.zip" in seg
    assert '"zip_version"' in seg
    assert '"install_hint"' in seg and "Chrome DELETES" in seg
    # the landing page LEADS with the ZIP way
    i = t.index('route == "/extension"')
    seg = t[i:t.index("self.send_response(200)", i)]
    assert "Install on any PC -" in seg
    assert "Download extension ZIP" in seg
    assert EXT_ZIP_ROUTE in seg
    assert "deletes a downloaded .crx" in seg
    assert "Load unpacked" in seg
    assert "about:debugging" in seg
    assert "policy installer / Chrome's updater" in seg


def test_v3525_extension_files_land_in_the_zip():
    z = advprint.ext_zip_package()
    with zipfile.ZipFile(io.BytesIO(z["data"])) as zf:
        names = zf.namelist()
    assert "manifest.json" in names
    for needed in ("background.js", "popup.html"):
        assert any(n == needed for n in names), names


# ============================================================
# 3. the ONE UI leads with the ZIP way
# ============================================================

def test_v3525_console_zip_card_first_in_extension_tab():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        i_sec = t.index('id="p-extension"')
        i_card = t.index('id="extZipCard"', i_sec)
        i_paired = t.index("Paired Browsers", i_sec)
        assert i_sec < i_card < i_paired
        # the card carries the ZIP button + the 4-step guide + Firefox
        seg = t[i_card:t.index("</div>\n          <div class=\"dash-row\">",
                               i_card)]
        assert "Download extension ZIP" in seg
        assert "Developer mode" in seg and "Load unpacked" in seg
        assert "manifest.json" in seg
        assert "about:debugging" in seg
        assert "edge://extensions" in seg
        assert "Chrome blocks the .crx download" in seg
        assert "This file may be dangerous" in seg
        # the CRX button is re-labelled with the policy-only scope
        assert "Download CRX (policy only)" in t
        assert ">Download CRX</button>" not in t


def test_v3525_console_zip_binding_and_served_console():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the button opens the OPEN hub endpoint
        assert ("window.open(BASE + \"%s\", \"_blank\")"
                % EXT_ZIP_ROUTE) in t
        assert "/Download extension ZIP/i" in t
        # the embedded console inside the engine carries the same UI
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        i = t.index('CONSOLE_HTML = r"""')
        j = t.index('"""', i + 20)
        blk = t[i:j]
        assert 'id="extZipCard"' in blk
        assert "Download extension ZIP" in blk
        assert EXT_ZIP_ROUTE in blk


# ============================================================
# 4. THE ONE-CLICK mDNS FIREWALL FIX + the Android note
# ============================================================

def test_v3525_mdns_firewall_allow():
    t = adv()
    assert "def mdns_firewall_allow():" in t
    src = t[t.index("def mdns_firewall_allow():"):
            t.index("def firewall_allow():")]
    # ONE elevated netsh: delete + re-add the installer's rule name
    assert "Start-Process netsh -Verb RunAs -Wait" in src
    assert "delete-rule name=\"%s mDNS\"" in src
    assert "protocol=UDP localport=5353" in src
    # the 30 s cache resets so the next /health is fresh
    assert '_MDNS_FW_CACHE["t"] = 0.0' in src
    # audited like firewall_allow
    assert "firewall.mdns_allowed" in src
    # non-Windows: nothing to do, honest no-op
    if not getattr(advprint, "IS_WIN", False):
        assert advprint.mdns_firewall_allow() == (True, None)


def test_v3525_fix_mdns_firewall_tool_action():
    t = adv()
    assert 'action == "fix-mdns-firewall"' in t
    i = t.index('action == "fix-mdns-firewall"')
    seg = t[i:i + 900]
    assert "mdns_firewall_allow" in seg
    assert "UAC prompt on the HUB PC screen" in seg
    assert "UDP 5353 inbound" in seg


def test_v3525_console_fw_fix_button_and_android_note():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the button exists next to Save domain and starts hidden
        assert ('id="hubDomainFwFix" style="display:none;' in t)
        assert ">Fix firewall (UAC)</button>" in t
        # shown ONLY while hub_mdns_fw is really false
        assert 'dFix.style.display = (fwD === false) ? "" : "none";' in t
        # wired to the new tool action
        assert ('body: { action: "fix-mdns-firewall" }') in t
        # the note: the Setup OR the button; Android cannot do .local
        assert ("the Setup installer adds the rule" in t and
                "one-click UAC fix" in t)
        assert "Android browsers do not resolve" in t
        assert "the Android add-printer path DOES speak mDNS" in t
        # the blocked-firewall message teaches the button first
        assert "Press Fix firewall (UAC) below to re-add the rule" in t


def test_v3525_health_and_carried_surfaces():
    t = adv()
    assert '"hub_mdns_fw": mdns_fw_rule_ok(),' in t
    # carried: the drain fix + the default domain + the QR match
    loop = t[t.index("def _ipp_mdns_loop():"):t.index("def ipp_mdns_ensure():")]
    assert "sock.settimeout(0.5)" in loop
    assert '"hub_domain": "advprint.local"' in t
    for p in CONSOLE_PATHS:
        c = io.open(p, encoding="utf-8").read()
        assert 'var payload = shareUrl(kind);' in c
        assert "QR/CAPTION MATCH" in c
        assert 'id="hubDomainInput"' in c and 'id="hubDomainSave"' in c
