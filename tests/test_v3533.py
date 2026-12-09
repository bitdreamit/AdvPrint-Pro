"""v3.5.33 - THE COMPLETE BASE - release lock tests.

The owner asked (3.5.33):
   copy https://github.com/bitdreamit/AdvPrint-Pro/archive/refs/tags/
   v3.5.25.zip work fine other later all version probem. now 3.5.32
   instailation failed base 3.5.25 then add later all version seture
   in latest 3.5.33

This file locks the v3.5.33 release:
  1. the version bump surface carries 3.5.33 (both twins, byte
     identical, the VERSION_NAME head names THE COMPLETE BASE + THE
     SIGNING KEY SHIPS AGAIN),
  2. THE SIGNING KEY SHIPS: extension-signing/advprint-printer.pem is
     in the tree (byte-stable) and the .gitignore pem lines are gone
     - the exact file whose absence made the 3.5.32 build fail,
  3. the LAN FIX stays factory-ON (share_lan true + the one-time
     migration + hub_fw + the doctor rows + FIX-FIREWALL.bat),
  4. /connect leads with OPTION A (extension-only, copy-token button),
  5. the extension + installer + embedded CRX/ZIP/console surfaces
     all say 3.5.33.
"""
import base64
import hashlib
import io
import json
import os
import re
import sys
import time
import zipfile

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def adv_unix():
    return io.open(os.path.join(UNIX_HUB, "advprint.py"),
                   encoding="utf-8").read()


# ------------------------------------------------------------
# 1. the version bump surface
# ------------------------------------------------------------
def test_version_surface():
    assert V == "3.5.33"
    a, b = adv(), adv_unix()
    assert a == b, "the hub twins drifted apart"
    assert 'VERSION = "3.5.33"' in a
    assert 'VERSION = "3.5.32"' not in a  # any 3.5.32 stamp is gone (stamp-proof)
    assert ('VERSION_NAME = ("v3.5.33 (THE COMPLETE BASE - THE WORKING '
            '3.5.25 TREE + EVERY LATER') in a
    assert advprint.VERSION == "3.5.33"


def test_twins_byte_identical():
    for name in ("console.html", "gui_app.py"):
        a = io.open(os.path.join(UNIX_HUB, name), "rb").read()
        b = io.open(os.path.join(HUB_DIR, name), "rb").read()
        assert a == b, name


# ------------------------------------------------------------
# 2. THE SIGNING KEY SHIPS (the 3.5.32 build killer is fixed)
# ------------------------------------------------------------
def test_signing_key_ships():
    pem = os.path.join(ROOT, "extension-signing", "advprint-printer.pem")
    raw = io.open(pem, "rb").read()
    assert len(raw) > 1000, "the signing key is truncated"
    txt = raw.decode("ascii", "replace")
    assert "PRIVATE KEY" in txt, "not a PEM private key"
    # the stable key every release since 3.5.25 signed the CRX with
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == ("ede43271263d0d63ee906add56484d7ebce4efa"
                      "6ce89664857c8687022381deb"), digest


def test_gitignore_never_hides_the_key_again():
    gi = io.open(os.path.join(ROOT, ".gitignore"),
                 encoding="utf-8").read()
    assert "*.pem" not in gi
    assert "extension-signing" not in gi


def test_required_tree_files_all_present():
    # the exact list build-all.py hard-fails on
    src = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                  encoding="utf-8").read()
    m = re.search(r"REQUIRED_TREE_FILES = \[(.*?)\]", src, re.S)
    files = re.findall(r'"([^"]+)"', m.group(1))
    assert "extension-signing/advprint-printer.pem" in files
    missing = [f for f in files
               if not os.path.isfile(os.path.join(ROOT, *f.split("/")))]
    assert missing == [], missing


# ------------------------------------------------------------
# 3. the LAN FIX stays factory-ON
# ------------------------------------------------------------
def test_share_lan_factory_default_on():
    """LAN sharing is factory-ON: a fresh install listens on the LAN
    address, not 127.0.0.1 only."""
    assert advprint.CFG.get("share_lan") is True
    a = adv()
    assert '"share_lan": True,' in a
    assert '"share_lan": False,' not in a


def test_lan_open_migrate_turns_on_once(tmp_path, monkeypatch):
    """Configs saved by older releases carry the old false default
    explicitly; the first boot turns LAN sharing ON once
    (marker-gated) and the console switch can still turn it off."""
    data_dir = str(tmp_path)
    monkeypatch.setitem(advprint.CFG, "data_dir", data_dir)
    monkeypatch.setitem(advprint.CFG, "share_lan", False)
    disk = {k: advprint.CFG[k] for k in advprint.CONFIG_KEYS}
    disk["share_lan"] = False
    advprint.write_config_file(disk)
    advprint.lan_open_migrate()
    assert advprint.CFG["share_lan"] is True
    assert os.path.isfile(os.path.join(data_dir, ".lan-open-migrated-3532"))
    assert advprint.read_config_file().get("share_lan") is True
    # idempotent: the marker keeps it one-time
    advprint.CFG["share_lan"] = False
    advprint.lan_open_migrate()
    assert advprint.CFG["share_lan"] is False


def test_lan_fix_surfaces_source_lock():
    """The boot-log FIREWALL hint, the doctor rows and the console
    blocked-note are all in the tree."""
    a, u = adv(), adv_unix()
    assert a == u, "the hub twins drifted apart"
    assert "other PCs / phones: http://%s:%d/ui (console) +" in a
    assert "Windows Firewall is BLOCKING inbound TCP %d" in a
    assert "run FIX-FIREWALL.bat from the install folder" in a
    assert 'results.append(("LAN sharing"' in a
    assert '"Firewall inbound TCP %d" % CFG["port"]' in a
    assert "def lan_open_migrate():" in a
    assert '.lan-open-migrated-3532' in a
    assert '"hub_fw": firewall_rule_ok(),' in a
    assert 'id="hubTcpFwNote"' in a
    assert 'id="hubTcpFwFix"' in a
    b = io.open(os.path.join(UNIX_HUB, "console.html"),
                encoding="utf-8").read()
    assert 'id="hubTcpFwNote"' in b and 'id="hubTcpFwFix"' in b


def test_fix_firewall_bat_ships():
    """FIX-FIREWALL.bat exists at the tree root (CRLF), adds the TCP
    9235 + UDP 5353 rules, and the Setup exe carries it."""
    p = os.path.join(ROOT, "FIX-FIREWALL.bat")
    raw = io.open(p, "rb").read()
    assert b"\r\n" in raw, "batch files must keep CRLF"
    txt = raw.decode("ascii")
    assert ('name="AdvPrint Pro" dir=in action=allow protocol=TCP'
            ' localport=9235') in txt
    assert ('name="AdvPrint Pro mDNS" dir=in action=allow protocol=UDP'
            ' localport=5353') in txt
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'File "/oname=FIX-FIREWALL.bat" "../FIX-FIREWALL.bat"' in nsi


def test_health_carries_hub_fw(hub):
    """/health reports the inbound TCP rule state (None off-Windows)."""
    code, h = hub.get("/health", token=None)
    assert code == 200
    assert "hub_fw" in h
    if os.name != "nt":
        assert h.get("hub_fw") is None


# ------------------------------------------------------------
# 4. /connect - OPTION A first
# ------------------------------------------------------------
def test_connect_page_option_a(hub, monkeypatch):
    tok = advprint.CFG["token"]
    was = advprint.CFG.get("share_lan")
    advprint.CFG["share_lan"] = True      # the invite page needs LAN ON
    monkeypatch.setattr(advprint.Handler, "_is_loopback",
                        lambda self: False)
    try:
        code, page = hub.get("/connect?t=%s&n=Lab" % tok, token=None)
    finally:
        advprint.CFG["share_lan"] = was
    assert code == 200
    html = page.decode("utf-8") if isinstance(page, bytes) else page
    assert "OPTION A - SIMPLE CONNECT" in html
    assert 'id="optATok"' in html
    assert 'id="copyTok"' in html
    assert "Option B - full hub install" in html
    assert tok in html


# ------------------------------------------------------------
# 5. extension + installer + embedded surfaces say 3.5.33
# ------------------------------------------------------------
def test_extension_version_surfaces():
    man = json.load(io.open(os.path.join(EXT, "manifest.json"),
                            encoding="utf-8"))
    assert man["version"] == "3.5.33"
    popup = io.open(os.path.join(EXT, "popup.html"),
                    encoding="utf-8").read()
    assert 'id="ver">v3.5.33<' in popup
    bg = io.open(os.path.join(EXT, "background.js"),
                 encoding="utf-8").read()
    assert 'version: "3.5.33"' in bg
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert "v3.5.33 - UI language" in i18n
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert '_apVerFallback = "3.5.33"' in api
    for rel in ("content/api.js", "content/hook.js", "content/relay.js",
                "i18n.js", "managed.json", "manifest.json",
                "background.js", "popup.html", "popup.js",
                "options.html", "options.js"):
        assert os.path.isfile(os.path.join(EXT, rel)), rel


def test_embedded_extension_zip_is_3533():
    m = re.search(r'^EXT_ZIP_B64 = "([A-Za-z0-9+/=]+)"$', adv(), re.M)
    assert m, "EXT_ZIP_B64 missing"
    zf = zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1))))
    assert "manifest.json" in zf.namelist()
    man = json.loads(zf.read("manifest.json").decode("utf-8"))
    assert man["version"] == "3.5.33"


def test_embedded_console_is_3533():
    a = adv()
    m = re.search(r'CONSOLE_HTML = r"""', a)
    assert m
    tail = a[m.end():m.end() + 500000]
    assert '<div class="v">v3.5.33</div>' in tail
    assert '<div class="v">v3.5.32</div>' not in tail


def test_installer_surfaces():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.33.exe"' in nsi
    assert 'VIProductVersion "3.5.33.0"' in nsi
    assert 'File "/oname=FIX-FIREWALL.bat" "../FIX-FIREWALL.bat"' in nsi
    assert '"DisplayVersion" "3.5.33"' in nsi
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "Version: 3.5.33" in ctrl


def test_docs_updated():
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert st.startswith("AdvPrint Pro (Advanced Printer) v3.5.33")
    assert "QUICK NOTE ON v3.5.33 - THE COMPLETE BASE" in st
    assert "QUICK NOTE ON THE LAN FIX (stays ON)" in st
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.33 - THE COMPLETE BASE" in ch
    assert os.path.isfile(os.path.join(ROOT, "docs",
                                       "RELEASE-NOTES-v3.5.33.md"))


# ------------------------------------------------------------
# 6. carried features stay (spot locks)
# ------------------------------------------------------------
def test_carried_features_stay():
    a = adv_unix()
    assert "def _data_dir_default():" in a          # data-folder move
    assert "def _migrate_legacy():" in a
    assert "def _win_printto(path, printer):" in a  # printto backend
    assert a.count('if route == "/api/peers":') == 2
    assert "def canonical_config_merge():" in a     # ONE CONFIG FILE
    assert "def token_fp(" in a                     # token fingerprint
    assert "single-instance guard" in a
