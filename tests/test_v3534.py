"""v3.5.34 - THE CENTER STATUS FIX - release lock tests.

The owner asked (3.5.34):
   Hub offline - jobs are saved and will retry / Power: Hub not
   reachable. Start it: python advprint.py serve - connect hub print
   from also print work but view it extention show hub offline, work
   but why show hub offline i think it show status off 127.0.0.1 but
   it connected enterpchub, also option not goes ceter pc view not
   goes, chrome extention diffrent pc connect bug exist

This file locks the v3.5.34 release:
  1. the extension version surface says 3.5.34 (manifest, popup,
     options, api fallback, pair version),
  2. THE ACTIVE-HUB STATUS: background.js hubStatus probes the ACTIVE
     hub (seeds the probe cache, keeps the self facts, names the
     center when IT is the one down),
  3. THE OPTIONS PAGE FOLLOWS THE ACTIVE HUB: the address row is
     always visible, Use this hub runs the hubConnect handshake, the
     token lands in the right field (centerToken for the center),
  4. THE CACHE FIX: storage.onChanged invalidates the config + probe
     caches; hubRulesSyncBase / autoHealToken / tokenDetect follow the
     ACTIVE hub,
  5. the popup + i18n name the center hub offline (EN + BN),
  6. the hub twins are byte-identical, say 3.5.34 (VERSION +
     VERSION_NAME head), embed the 3.5.34 extension ZIP (EXT_ZIP_B64)
     and serve a signed 3.5.34 CRX with the stable extension ID,
  7. the installer + starters + docs say 3.5.34.
"""
import base64
import io
import json
import os
import re
import subprocess
import sys
import zipfile

import pytest

from conftest import ROOT

EXT = os.path.join(ROOT, "extension")
WINHUB = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIXHUB = os.path.join(ROOT, "tool", "unix", "hub")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------- 1
def test_extension_version_surface():
    manifest = json.loads(read(EXT, "manifest.json"))
    assert manifest["version"] == "3.5.34"
    assert 'id="ver">v3.5.34<' in read(EXT, "popup.html")
    assert "_apVerFallback = \"3.5.34\"" in read(EXT, "content", "api.js")
    assert 'version: "3.5.34" })' in read(EXT, "background.js")
    assert "v3.5.34" in read(EXT, "options.html")


# ---------------------------------------------------------------- 2
def test_hub_status_probes_the_active_hub():
    bg = read(EXT, "background.js")
    # the seed: the self probe result feeds the auto-mode probe cache
    assert "_localProbe = { t: Date.now(), up: selfSt.ok }" in bg
    # the ACTIVE hub answers the status (probe of actS.url when it is
    # not the self hub)
    assert "const actSt = actIsSelf ? selfSt : await probe(actS.url)" in bg
    # the status carries the active hub identity + the self facts
    assert "active_is_center: !!actS.isCenter" in bg
    assert "self_share_lan: selfSt.share_lan" in bg
    # when the CENTER hub is the one down, the error says so
    assert '"the CENTER hub " + actS.url +' in bg


# ---------------------------------------------------------------- 3
def test_options_page_follows_the_active_hub():
    opt = read(EXT, "options.js")
    # resolves the ACTIVE hub through the background
    assert 'sendMessage({ type: "hubState" })' in opt
    # the pairing handshake, not a raw hubUrl write
    assert 'type: "hubConnect",' in opt
    assert 'mode: "center", url: v,' in opt
    assert opt.count('mode: "local" })') == 2
    # the token lands in the RIGHT field
    assert "centerToken: t } : { token: t }" in opt
    html = read(EXT, "options.html")
    # the hub address row is ALWAYS visible (was display:none forever)
    assert '<div class="row" id="hubRow" style="display:flex">' in html


# ---------------------------------------------------------------- 4
def test_cache_and_sync_follow_the_active_hub():
    bg = read(EXT, "background.js")
    # config cache invalidation on external storage writes
    assert 'const cfgKeys = ["token", "hubUrl", "hubUrlLan", "hubTokenLan",' in bg
    assert "invalidateCfg();\n    _localProbe = { t: 0, up: null };" in bg
    # rules mirror + prefs sync + update checks resolve the ACTIVE hub
    assert "const act = await activeHub(cfg);" in bg.split(
        "async function hubRulesSyncBase()")[1].split("}")[0]
    # token heal is loopback-guarded and field-aware
    heal = bg.split("function autoHealToken()")[1].split(
        "async function hubFetch")[0]
    assert "const isLoopback" in heal
    assert "centerToken: String(d.token)" in heal


# ---------------------------------------------------------------- 5
def test_popup_and_i18n_name_the_center():
    pop = read(EXT, "popup.js")
    assert "popStatOfflineCenter" in pop
    assert "popOfflineCenter" in pop
    assert "popHubOfflineCenterHint" in pop
    i18n = read(EXT, "i18n.js")
    for key in ("popStatOfflineCenter", "popOfflineCenter",
                "popHubOfflineCenterHint"):
        assert key in i18n


# ---------------------------------------------------------------- 6
def test_hub_twins_and_embedded_extension():
    win = read(WINHUB, "advprint.py")
    unix = read(UNIXHUB, "advprint.py")
    assert win == unix, "the hub twins must stay byte-identical"
    assert 'VERSION = "3.5.34"' in win
    assert win.count('VERSION_NAME = ("v3.5.34 (CENTER STATUS FIX') == 1
    # the embedded extension ZIP is the FIXED one
    m = re.search(r'EXT_ZIP_B64 = "([^"]+)"', win, re.S)
    assert m, "EXT_ZIP_B64 missing"
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1)))) as zf:
        man = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert man["version"] == "3.5.34"
    # the served CRX verifies against the release key at 3.5.34
    for twin in (WINHUB, UNIXHUB):
        crx = os.path.join(twin, "extension", "AdvPrint-Pro.crx")
        out = subprocess.run(
            [sys.executable, os.path.join(ROOT, "tool", "crx3.py"),
             "verify", crx, "3.5.34"],
            capture_output=True, text=True).stdout
        assert "PASS" in out, crx
        assert "likldbkamojokkfdlcjibiljpgbbnohc" in out


# ---------------------------------------------------------------- 7
def test_installer_and_docs_say_3534():
    assert "3.5.34" in read(ROOT, "VERSION.txt")
    assert "v3.5.34" in read(ROOT, "START-HERE.txt")
    assert "3.5.34" in read(ROOT, "run_hub.bat")
    assert "3.5.34" in read(ROOT, "run_hub.sh")
    nsi = read(ROOT, "installer", "setup.nsi")
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.34.exe"' in nsi
    assert 'VIProductVersion "3.5.34.0"' in nsi
    assert "## What's new in v3.5.34" in read(ROOT, "README.md")
    assert "## v3.5.34 - THE CENTER STATUS FIX" in read(ROOT,
                                                        "CHANGELOG.md")
    assert os.path.isfile(os.path.join(ROOT, "docs",
                                       "RELEASE-NOTES-v3.5.34.md"))
