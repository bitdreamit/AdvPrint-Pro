r"""v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH

The owner asked for exactly two things on top of the v3.5.12
rate-limit control release:

  1. "Fix History view button to view this history it print auto
     it need lock . this history already has option reprint" -
     the History "View" button (/jobs/<id>/file?view=1) served the
     stored PDF inline, and a PDF can carry an embedded OpenAction
     print command that external PDF viewers fire on open, so a
     preview could turn into an automatic print. v3.5.13 serves a
     LOCKED HTML viewer page instead: window.print() overridden,
     Ctrl+P / Cmd+P intercepted, PDF embedded via the new ?raw=1
     mode, readable "view is locked" message, Reprint stays the
     one deliberate way to print again.
  2. "history refresh button also add" - a Refresh button in the
     History tab re-fetches the list now (date-filter aware).

This file locks the features AND the full version bump surface.
"""
import io
import json
import os
import re
import filecmp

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


# ---------------- version coherence 3.5.13 ------------------------------

def test_v3513_hub_version():
    # v3.5.14: dynamic version (reads VERSION.txt) - the feature
    # strings stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as test_v3511 / test_v3512 / test_v353 / test_v359).
    assert advprint.VERSION == V
    # the older release tests (v351-v355) pin the source shape
    # 'VERSION_NAME = ("v<version> (CRX SIGNATURE VERIFIED' - keep it
    assert advprint.VERSION_NAME.startswith("v%s (CRX SIGNATURE VERIFIED" % V)
    # the two NEW v3.5.13 features are named in the release string
    assert "HISTORY VIEW LOCK" in advprint.VERSION_NAME
    assert "HISTORY REFRESH" in advprint.VERSION_NAME
    assert "?raw=1" in advprint.VERSION_NAME
    assert "view is locked" in advprint.VERSION_NAME
    assert "Reprint button in the History tab" in advprint.VERSION_NAME
    # carried guarantees stay in the release string
    assert "PAGE-TRIGGERED SILENT PRINT RATE LIMIT" in advprint.VERSION_NAME
    assert "hookPrintAllow(tabId)" in advprint.VERSION_NAME
    assert "AUTOMATIC EXTENSION UPDATES" in advprint.VERSION_NAME
    assert "update_url" in advprint.VERSION_NAME
    assert "extension/updates.xml" in advprint.VERSION_NAME
    assert "SECURITY HARDENING" in advprint.VERSION_NAME
    assert "ONE POWER SWITCH" in advprint.VERSION_NAME
    assert "POPUP + CONSOLE + OPTIONS" in advprint.VERSION_NAME
    assert "UNBREAKABLE DEB BUILD" in advprint.VERSION_NAME
    assert "SILENT WINDOWS" in advprint.VERSION_NAME
    assert "CREATE_NO_WINDOW" in advprint.VERSION_NAME
    assert "ipp://" in advprint.VERSION_NAME


def test_v3513_full_bump_surface():
    # manifest (update_url from v3.5.12 stays)
    m = json.load(io.open(os.path.join(EXT, "manifest.json"),
                          encoding="utf-8"))
    assert m["version"] == V
    assert m.get("update_url", "").endswith("/extension/updates.xml")
    # popup: comment + ver span
    ph = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert "AdvPrint Pro v%s" % V in ph
    assert '<span class="ver" id="ver">v%s</span>' % V in ph
    # api.js fallback
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert '_apVerFallback = "%s"' % V in api
    # i18n: header + en + bn brand lines
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert "AdvPrint Pro v%s" % V in i18n
    assert "Version %s - AdvPrint Pro" % V in i18n
    assert ("সংস্করণ %s - AdvPrint Pro" % V) in i18n
    # options bar
    oh = io.open(os.path.join(EXT, "options.html"), encoding="utf-8").read()
    assert ("· v%s" % V) in oh
    # setup.nsi: the 7 bump spots
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.12" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    assert 'VIProductVersion "%s.0"' % V in nsi
    assert 'VIAddVersionKey FileVersion "%s.0"' % V in nsi
    assert 'VIAddVersionKey ProductVersion "%s.0"' % V in nsi
    assert '"DisplayVersion" "%s"' % V in nsi
    assert "AdvPrint-Pro-Setup-%s.exe /S" % V in nsi
    assert "AdvPrint-Pro-Setup-%s.exe (the file may be damaged" % V in nsi
    # deb control (the spot test_v3511/3512 caught in every bump)
    control = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                   "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in control
    assert "3.5.12" not in control
    # VERSION.txt
    vt = io.open(os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    # console twins byte-identical, fallbacks + stat card
    assert filecmp.cmp(CONSOLE_PATHS[0], CONSOLE_PATHS[1], shallow=False)
    c = console()
    assert c.count('BOOT.version || "%s"' % V) == 3
    assert '<div class="v">v%s</div>' % V in c
    # advprint twins byte-identical, VERSION everywhere
    assert filecmp.cmp(ADV_PATHS[0], ADV_PATHS[1], shallow=False)
    a = adv()
    assert 'VERSION = "%s"' % V in a
    assert a.count('BOOT.version || "%s"' % V) == 3
    assert '<div class="v">v%s</div>' % V in a


def test_v3513_view_lock_server():
    a = adv()
    # the locked viewer exists and is wired into the route
    assert "_send_view_lock_html" in a
    assert "_VIEW_LOCK_HTML" in a
    assert 'if _view and j.get("kind") != "raw":' in a
    assert 'return self._send_view_lock_html(j, u)' in a
    # the new raw mode exists
    assert 'q.get("raw")' in a
    # the lock page really locks
    assert "VIEW LOCKED" in a
    assert "window.print=function(){say();}" in a
    assert "beforeprint" in a
    assert "(e.ctrlKey||e.metaKey)" in a
    assert "e.preventDefault();e.stopPropagation();say();" in a
    assert self_lock_msg() in a
    # the readable message points at Reprint (which exists since v2.7.0)
    assert "Use the Reprint button in the History tab." in a
    # the page is served as text/html, CSP + no-store (never the raw
    # inline PDF any more)
    assert '"text/html; charset=utf-8"' in a
    assert "Content-Security-Policy" in a
    assert "frame-ancestors 'self'" in a
    assert '"Cache-Control", "no-store"' in a
    # job fields are HTML-escaped into the page
    assert "_html_escape(str(j.get(\"title\")" in a
    # the embed swaps view=1 -> raw=1 keeping the token
    assert 'm.group(1) + "raw=1"' in a


def self_lock_msg():
    return "view is locked - this preview never prints."


def test_v3513_view_lock_console():
    c = console()
    # the View button title says LOCKED, never prints
    assert 'title="LOCKED preview - view only, never prints (v3.5.13)"' in c
    # the comment block documents the lock
    assert "v3.5.13 VIEW LOCK" in c
    assert "OpenAction print command" in c
    # viewFileUrl still targets ?view=1 (the hub locks it server-side)
    assert '"/jobs/" + j.id + "/file?view=1&token="' in c


def test_v3513_history_refresh():
    c = console()
    # the button exists next to Clear dates
    assert 'id="histRefresh"' in c
    assert "&#10227; Refresh" in c
    # the handler + its boot() binding exist
    assert "function histRefreshNow(){" in c
    assert ('if ((f && f.value) || (t && t.value)) histDateFetch();' in c)
    assert 'else { poll(); toast("History refreshed", "ok"); }' in c
    assert ('if (hrb) hrb.addEventListener("click", histRefreshNow);' in c)
    # the windows twin carries it too (byte-identical check above)
    assert "HISTORY REFRESH BUTTON" in c


def test_v3513_docs_mention_the_features():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    assert "## v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH" in ch
    assert "?raw=1" in ch
    assert "HISTORY REFRESH BUTTON" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.13 (history view lock + history refresh)" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"), encoding="utf-8").read()
    # v3.5.14: the START-HERE title follows the current release
    assert ("AdvPrint Pro (Advanced Printer) v%s - START HERE" % V) in st
    assert "QUICK NOTE ON v3.5.13" in st   # the v3.5.13 note stays
    rn = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.13.md")
    assert os.path.exists(rn), "docs/RELEASE-NOTES-v3.5.13.md missing"
    rn_s = io.open(rn, encoding="utf-8").read()
    assert "HISTORY VIEW LOCK" in rn_s and "HISTORY REFRESH" in rn_s
    apidoc = io.open(os.path.join(ROOT, "docs", "API.md"),
                     encoding="utf-8").read()
    assert "`?raw=1`" in apidoc and "LOCKED HTML preview" in apidoc
    # the carried v3.5.12 docs stay untouched (immutable history)
    ch2 = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.12.md"),
                  encoding="utf-8").read()
    assert "hookPrintRateMax" in ch2


def test_v3513_carried_v3512_features():
    """v3.5.13 must NOT regress any v3.5.12 feature."""
    a = adv()
    # rate limit + auto-update still wired (the console embed carries
    # the ext_pref key names; the hub serves them through /config)
    assert "hookPrintRateMax" in a
    assert "hookPrintWindowSec" in a
    assert "autoUpdate" in a
    assert "hookPrintAllow" in a
    c = console()
    assert 'id="hookRateMax"' in c and 'id="hookRateWin"' in c
    ext_bg = io.open(os.path.join(EXT, "background.js"),
                     encoding="utf-8").read()
    assert "function hookPrintAllow(" in ext_bg
    m = json.load(io.open(os.path.join(EXT, "manifest.json"),
                          encoding="utf-8"))
    assert m.get("update_url")
