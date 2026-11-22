r"""v3.5.12 - SILENT-PRINT RATE LIMIT, OWNER-CONTROLLED + AUTO-UPDATE BY DEFAULT

The owner asked for exactly two things on top of the v3.5.11 audit
fixes ("without any complicated update"):

  1. hookPrintAllow(tabId) - max 3 page-triggered silent jobs / 10 s /
     tab, a READABLE "rate limited" error, and the limit CONTROLLABLE
     FROM THE ONE UI ("ui also controlled like silent ... otherwise how
     controlled"): hookPrintRateMax / hookPrintWindowSec ride the
     ext_prefs mirror; the Console > Power Switches panel gains two
     number fields + the "Automatic extension updates" switch (index 6).
  2. AUTOMATIC EXTENSION UPDATES - ON BY DEFAULT: manifest update_url
     -> /extension/updates.xml (Chrome's own updater) + a 6-hourly
     in-extension check (chrome.alarms advprintUpdateCheck) that raises
     a click-to-update notification when the hub serves a higher CRX.

This file locks the features AND the full version bump surface.
"""
import io
import json
import os
import re
import subprocess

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

sys_path = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import advprint  # noqa: E402


def adv():
    return io.open(ADV_PATHS[0], encoding="utf-8").read()


def console():
    return io.open(CONSOLE_PATHS[0], encoding="utf-8").read()


def bg():
    return io.open(os.path.join(EXT, "background.js"), encoding="utf-8").read()


# ---------------- version coherence 3.5.12 ------------------------------

def test_v3512_hub_version():
    # v3.5.13: dynamic version (reads VERSION.txt) - the release
    # notes strings stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as test_v3511 / test_v353 / test_v359).
    assert advprint.VERSION == V
    assert advprint.VERSION_NAME.startswith("v%s (" % V)
    # the two NEW v3.5.12 features are named in the release string
    assert "RATE LIMIT" in advprint.VERSION_NAME.upper()
    assert "AUTOMATIC EXTENSION UPDATES" in advprint.VERSION_NAME.upper()
    assert "hookPrintAllow(tabId)" in advprint.VERSION_NAME
    assert "update_url" in advprint.VERSION_NAME
    # carried guarantees stay in the release string
    assert "SECURITY HARDENING" in advprint.VERSION_NAME
    assert "ONE POWER SWITCH" in advprint.VERSION_NAME
    assert "POPUP + CONSOLE + OPTIONS" in advprint.VERSION_NAME
    assert "UNBREAKABLE DEB BUILD" in advprint.VERSION_NAME
    assert "SILENT WINDOWS" in advprint.VERSION_NAME
    assert "CREATE_NO_WINDOW" in advprint.VERSION_NAME
    assert "ipp://" in advprint.VERSION_NAME


def test_v3512_full_bump_surface():
    m = json.load(io.open(os.path.join(EXT, "manifest.json"), encoding="utf-8"))
    assert m["version"] == V
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    assert 'VIProductVersion "%s.0"' % V in nsi
    assert '"DisplayVersion" "%s"' % V in nsi
    control = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                   "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in control
    popup = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('id="ver">v%s<' % V) in popup
    api = io.open(os.path.join(EXT, "content", "api.js"), encoding="utf-8").read()
    assert ('_apVerFallback = "%s"' % V) in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert i18n.count("Version %s" % V) == 1
    opts = io.open(os.path.join(EXT, "options.html"), encoding="utf-8").read()
    assert ("v%s" % V) in opts
    c = console()
    assert ('<div class="stat"><div class="d">hub</div>'
            '<div class="v">v%s</div>' % V) in c
    assert c.count('(BOOT.version || "%s")' % V) == 3
    # the SAME strings in the EMBEDDED copy
    assert ('<div class="stat"><div class="d">hub</div>'
            '<div class="v">v%s</div>' % V) in advprint.CONSOLE_HTML
    assert advprint.CONSOLE_HTML.count('(BOOT.version || "%s")' % V) == 3


def test_v3512_twins_still_identical():
    assert io.open(ADV_PATHS[0], "rb").read() == io.open(ADV_PATHS[1], "rb").read()
    assert io.open(CONSOLE_PATHS[0], "rb").read() == \
        io.open(CONSOLE_PATHS[1], "rb").read()


# ---------------- feature 1: rate limit, owner-controlled ---------------

def test_v3512_background_rate_limit_configurable():
    b = bg()
    # the audited defaults stay as literals (v3.5.11 lock kept)
    assert "const HOOK_PRINT_MAX = 3;" in b
    assert "const HOOK_PRINT_WINDOW_MS = 10000;" in b
    # v3.5.12: hookPrintAllow(tabId) now takes the configurable limits
    assert "function hookPrintAllow(tabId, maxJobs, windowMs)" in b
    assert "hookPrintAllow(tab && tab.id != null ? tab.id : -1,\n" \
           "                              rlMax, rlWin * 1000)" in b
    # the limits are REAL settings with the audited defaults
    assert "hookPrintRateMax: 3," in b
    assert "hookPrintWindowSec: 10," in b
    # they ride the ext_prefs mirror like every other power key
    assert '"hookPrintRateMax", "hookPrintWindowSec", "autoUpdate"' in b
    # READABLE, actionable error (never a silent refusal)
    assert '"rate limited - max " + (rlMax >= 1 ? rlMax : 3) +' in b
    assert "wait a few seconds or raise the limit in the " in b
    assert "Power Switches > Page-triggered " in b


def test_v3512_console_rate_limit_ui():
    c = console()
    e = advprint.CONSOLE_HTML
    for src, label in ((c, "console.html"), (e, "embedded CONSOLE_HTML")):
        # the two number fields live in the Power panel
        assert 'id="hookRateMax"' in src, label
        assert 'id="hookRateWin"' in src, label
        # the power panel markup really owns them (they sit inside
        # #p-power, before #p-browser)
        i = src.find('id="p-power"')
        j = src.find('id="p-browser"')
        k = src.find('id="hookRateMax"')
        assert -1 < i < k < j, label
        # ext_prefs mirror mapping (extension adopts the keys 1:1)
        assert "hookPrintRateMax" in src, label
        assert "hookPrintWindowSec" in src, label
        # the new switch is index 6 in the power panel
        assert 'autoUpdate: swOn(6, "#p-power")' in src, label
        assert 'setSw("#p-power", 6, prefs.autoUpdate)' in src, label
        # a flipped field saves through the SAME debounced path
        assert 'swSave("p-power")' in src, label
        assert 'dirtyKeys["hookRateMax"]' in src, label
        # the window.print switch explains the limit
        assert "rate-limited (default 3 jobs / 10 s per tab" in src, label
        # the panel names the readable error the page receives
        assert "rate limited" in src, label


def test_v3512_extension_js_still_parses():
    node = None
    for cand in ("node", "/usr/bin/node", "/usr/local/bin/node"):
        try:
            subprocess.run([cand, "--version"], capture_output=True)
            node = cand
            break
        except OSError:
            continue
    if node is None:
        pytest.skip("node not available for the JS syntax gate")
    for f in ("background.js", "popup.js"):
        out = subprocess.run([node, "--check", os.path.join(EXT, f)],
                             capture_output=True, text=True)
        assert out.returncode == 0, "%s no longer parses:\n%s" % (f, out.stderr)


def test_v3512_hook_gesture_gate_untouched():
    h = io.open(os.path.join(EXT, "content", "hook.js"), encoding="utf-8").read()
    assert "navigator.userActivation" in h
    assert "hasGesture" in h


# ---------------- feature 2: auto-update ON by default ------------------

def test_v3512_manifest_update_url():
    m = json.load(io.open(os.path.join(EXT, "manifest.json"), encoding="utf-8"))
    assert m.get("update_url") == "http://127.0.0.1:9235/extension/updates.xml"


def test_v3512_background_auto_update_default_on():
    b = bg()
    # ON by default - the owner's exact ask
    assert "autoUpdate: true," in b
    # the 6-hourly check + the click-to-update notification
    assert 'const UPDATE_CHECK_ALARM = "advprintUpdateCheck";' in b
    assert "periodInMinutes: 360" in b
    assert "async function checkForExtensionUpdate(" in b
    assert '"/extension/info"' in b
    assert "function extVerLt(a, b)" in b
    assert "chrome.notifications.create(UPDATE_NOTIF_ID" in b
    # clicking the notification opens the CRX (same key = a real update)
    assert '"/extension/AdvPrint-Pro.crx"' in b
    # wired into all three wake paths
    assert b.count("checkForExtensionUpdate(") >= 4   # 3 calls + definition
    assert 'checkForExtensionUpdate("installed")' in b
    assert 'checkForExtensionUpdate("startup")' in b
    assert 'checkForExtensionUpdate("worker-wake")' in b
    assert 'checkForExtensionUpdate("alarm")' in b


def test_v3512_managed_schema_has_new_keys():
    mj = json.load(io.open(os.path.join(EXT, "managed.json"), encoding="utf-8"))
    props = mj["properties"]
    for k, typ, dflt in (("hookPrintRateMax", "integer", 3),
                         ("hookPrintWindowSec", "integer", 10),
                         ("autoUpdate", "boolean", True)):
        assert k in props, k
        assert props[k]["type"] == typ, k
        assert props[k]["default"] == dflt, k


def test_v3512_hub_serves_the_update_endpoints():
    a = adv()
    # gupdate 2.0 XML + CRX + info - the updater endpoints the extension
    # and Chrome both consume (served since v3.0.7, now ALSO consumed)
    assert '"/extension/updates.xml"' in a
    assert '"/extension/" + EXT_CRX_NAME' in a
    assert '"/extension/info"' in a
    assert "<gupdate xmlns='http://www.google.com/update2/response'" in a
    assert "application/x-chrome-extension" in a
    # the release string names the new default-on updater
    assert "extension/updates.xml" in advprint.VERSION_NAME


def test_v3512_docs_mention_the_features():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    assert "## v3.5.12 - SILENT-PRINT RATE LIMIT CONTROL" in ch
    assert "hookPrintRateMax" in ch
    assert "update_url" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.12" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"), encoding="utf-8").read()
    assert "v3.5.12" in st
    rn = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.12.md")
    assert os.path.exists(rn), "docs/RELEASE-NOTES-v3.5.12.md missing"
    rn_s = io.open(rn, encoding="utf-8").read()
    assert "hookPrintRateMax" in rn_s and "autoUpdate" in rn_s
