"""v3.5.32 - THE REAL HUB BACK II - THE FULL SOURCE ZIP - release lock tests.

The owner asked (3.5.31, on the restored working 3.5.31 base):
   not run hub any more it has probelm advprint dont run any more

(after an experimental slim rebuild had replaced the real product
files with a reduced hub, and the earlier "same token different time
show different result" report was still open)

This file locks the v3.5.32 release:
  1. the version bump surface carries 3.5.31 (both twins, byte
     identical, the VERSION_NAME head names ONE CONFIG FILE + TOKEN
     FINGERPRINT - THE REAL HUB BACK),
  2. token_fp() - sha256(token)[:8], empty-safe,
  3. /health carries token_fp + config_file (the ONE identity both
     sides can compare),
  4. GET /api/local-token - loopback-only token reader (200 on the
     hub PC with token + fp + config path + dashboard link, 403 for
     any remote caller),
  5. the 401 hint shows the SENT fingerprint vs the HUB fingerprint,
  6. ONE CONFIG FILE - canonical_config_merge() adopts the NEWEST
     other copy's token when it disagrees (marker-gated, the other
     file stays untouched) and alt_config_candidates() / doctor list
     every candidate,
  7. the second-instance boot guard compares fingerprints,
  8. /connect leads with OPTION A (extension-only, copy-token button),
  9. the extension + installer + embedded CRX/ZIP surfaces all say
     3.5.31.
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
    assert V == "3.5.32"
    a, b = adv(), adv_unix()
    assert a == b, "the hub twins drifted apart"
    assert 'VERSION = "3.5.32"' in a
    assert 'VERSION = "3.5.2' not in a  # any 3.5.2x stamp is gone (stamp-proof)
    assert ('VERSION_NAME = ("v3.5.32 (THE REAL HUB BACK II - THE COMPLETE SOURCE '
            'ZIP + EVERY 3.5.30 FEATURE AGAIN') in a
    assert advprint.VERSION == "3.5.32"


def test_twins_byte_identical():
    for name in ("console.html", "gui_app.py"):
        a = io.open(os.path.join(UNIX_HUB, name), "rb").read()
        b = io.open(os.path.join(HUB_DIR, name), "rb").read()
        assert a == b, name


# ------------------------------------------------------------
# 2. token_fp()
# ------------------------------------------------------------
def test_token_fp_basics():
    assert advprint.token_fp("abc") == \
        hashlib.sha256(b"abc").hexdigest()[:8]
    assert advprint.token_fp("") == "-"
    assert advprint.token_fp(None) == advprint.token_fp()
    fp = advprint.token_fp(advprint.CFG["token"])
    assert re.match(r"^[0-9a-f]{8}$", fp)


# ------------------------------------------------------------
# 3. /health carries token_fp + config_file
# ------------------------------------------------------------
def test_health_carries_fingerprint(hub):
    code, h = hub.get("/health", token=None)
    assert code == 200
    assert h.get("ok") is True
    assert h.get("version") == "3.5.32"
    assert h.get("token_fp") == advprint.token_fp(advprint.CFG["token"])
    assert re.match(r"^[0-9a-f]{8}$", h.get("token_fp") or "")
    assert h.get("config_file") == advprint.config_path()
    assert h.get("config_file", "").endswith("config.json")


# ------------------------------------------------------------
# 4. GET /api/local-token - loopback only
# ------------------------------------------------------------
def test_local_token_loopback(hub):
    code, d = hub.get("/api/local-token", token=None)
    assert code == 200
    assert d.get("ok") is True
    assert d.get("token") == advprint.CFG["token"]
    assert d.get("token_fp") == advprint.token_fp(advprint.CFG["token"])
    assert d.get("config_file") == advprint.config_path()
    assert "/dashboard?token=" in (d.get("dashboard") or "")
    assert d.get("version") == "3.5.32"


def test_local_token_remote_forbidden(hub, monkeypatch):
    monkeypatch.setattr(advprint.Handler, "_is_loopback",
                        lambda self: False)
    code, d = hub.get("/api/local-token", token=None)
    assert code == 403
    assert d.get("ok") is False
    assert "loopback" in (d.get("error") or "")


# ------------------------------------------------------------
# 5. the 401 hint shows sent-fp vs hub-fp
# ------------------------------------------------------------
def test_401_hint_fingerprints(hub):
    code, body = hub.get("/stats", token="definitely-wrong-token")
    assert code == 401
    text = json.dumps(body) if not isinstance(body, str) else body
    fp_sent = hashlib.sha256(b"definitely-wrong-token").hexdigest()[:8]
    fp_hub = advprint.token_fp(advprint.CFG["token"])
    assert fp_sent in text
    assert fp_hub in text
    assert "DIFFER" in text


def test_401_hint_legacy_token(hub):
    if advprint.CFG["token"] == advprint.LEGACY_TOKEN:
        # an earlier release-lock test (an OLD-INSTALL init_config path)
        # left the legacy default active - the plain-words hint for that
        # case is already locked by test_hub_v2.py
        pytest.skip("a previous test left the legacy default token active")
    code, body = hub.get("/stats", token=advprint.LEGACY_TOKEN)
    assert code == 401
    text = json.dumps(body) if not isinstance(body, str) else body
    assert "OLD default token" in text
    assert advprint.LEGACY_TOKEN in text


# ------------------------------------------------------------
# 6. ONE CONFIG FILE - the merge + the scan
# ------------------------------------------------------------
def test_alt_config_candidates_and_merge(tmp_path, monkeypatch, capsys):
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    (fake_home / ".advprint-pro").mkdir()
    alt = fake_home / ".advprint-pro" / "config.json"
    alt.write_text(json.dumps({"token": "ALT-TOKEN-9999"}))

    monkeypatch.setattr(advprint.os.path, "expanduser",
                        lambda p: str(fake_home))
    data_dir = tmp_path / "data"
    saved_dir = advprint.CFG["data_dir"]      # restore EVERYTHING
    advprint.CFG["data_dir"] = str(data_dir)
    old_token = advprint.CFG["token"]
    old_port = advprint.CFG["port"]
    try:
        # canonical config exists but is OLDER and carries token A
        data_dir.mkdir()
        canon = data_dir / "config.json"
        canon.write_text(json.dumps({"token": "CANON-A", "port": old_port}))
        past = time.time() - 500
        os.utime(str(canon), (past, past))
        os.utime(str(alt), (time.time(), time.time()))

        assert advprint.CFG["token"] != "ALT-TOKEN-9999"
        advprint.canonical_config_merge()

        # the NEWER copy's token was adopted
        assert advprint.CFG["token"] == "ALT-TOKEN-9999"
        disk = json.loads(canon.read_text())
        assert disk["token"] == "ALT-TOKEN-9999"
        assert (data_dir / ".config-merged-3531").is_file()
        out = capsys.readouterr().out
        assert "ONE CONFIG" in out

        # second run: the marker gates the merge (token untouched)
        canon.write_text(json.dumps({"token": "CANON-A"}))
        advprint.canonical_config_merge()
        assert json.loads(canon.read_text())["token"] == "CANON-A"

        # the scan lists the candidate and skips the canonical file
        cands = advprint.alt_config_candidates()
        assert str(alt) in [os.path.normpath(c) for c in cands]
        assert advprint._alt_token_fp(str(alt)) == \
            hashlib.sha256(b"ALT-TOKEN-9999").hexdigest()[:8]
    finally:
        advprint.CFG["token"] = old_token
        advprint.CFG["port"] = old_port
        advprint.CFG["data_dir"] = saved_dir


def test_doctor_rows(capsys):
    advprint.cmd_doctor()
    out = capsys.readouterr().out
    assert "Token fingerprint (v3.5.31)" in out
    assert "Other config.json copies on this PC" in out


# ------------------------------------------------------------
# 7. the second-instance guard compares fingerprints
# ------------------------------------------------------------
def test_second_instance_source_lock():
    a = adv()
    assert "single-instance guard" in a
    assert "token fingerprint: running hub %s vs this" in a
    assert "DIFFERENT config files are in play" in a
    assert "pre.get(\"token_fp\")" in a


# ------------------------------------------------------------
# 8. /connect - OPTION A first
# ------------------------------------------------------------
def test_connect_page_option_a(hub, monkeypatch):
    tok = advprint.CFG["token"]
    was = advprint.CFG.get("share_lan")
    advprint.CFG["share_lan"] = True      # the invite page needs LAN ON
    # a visitor from ANOTHER PC (loopback gets the self-invite explainer)
    monkeypatch.setattr(advprint.Handler, "_is_loopback",
                        lambda self: False)
    try:
        code, page = hub.get("/connect?t=%s&n=Lab" % tok, token=None)
    finally:
        advprint.CFG["share_lan"] = was
    assert code == 200
    html = page.decode("utf-8") if isinstance(page, bytes) else page
    assert "OPTION A - SIMPLE CONNECT" in html
    assert "copy token" in html
    assert 'id="optATok"' in html
    assert 'id="copyTok"' in html
    assert "Option B - full hub install" in html
    assert tok in html                       # the copy-token field carries it
    assert "@@TOK@@" not in html             # placeholders resolved


def test_connect_wrong_token_still_rejected(hub):
    code, page = hub.get("/connect?t=nope&n=Lab", token=None)
    assert code == 403


# ------------------------------------------------------------
# 9. extension + installer + embedded surfaces
# ------------------------------------------------------------
def test_extension_version_surfaces():
    man = json.load(io.open(os.path.join(EXT, "manifest.json"),
                            encoding="utf-8"))
    assert man["version"] == "3.5.32"
    popup = io.open(os.path.join(EXT, "popup.html"),
                    encoding="utf-8").read()
    assert 'id="ver">v3.5.32<' in popup
    bg = io.open(os.path.join(EXT, "background.js"),
                 encoding="utf-8").read()
    assert 'version: "3.5.32"' in bg
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert "v3.5.32 - UI language" in i18n
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert '_apVerFallback = "3.5.32"' in api
    # the human-path files the NSIS payload needs are ALL present
    for rel in ("content/api.js", "content/hook.js", "content/relay.js",
                "i18n.js", "managed.json", "manifest.json",
                "background.js", "popup.html", "popup.js",
                "options.html", "options.js"):
        assert os.path.isfile(os.path.join(EXT, rel)), rel


def test_embedded_extension_zip_is_3531():
    m = re.search(r'^EXT_ZIP_B64 = "([A-Za-z0-9+/=]+)"$', adv(), re.M)
    assert m, "EXT_ZIP_B64 missing"
    zf = zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1))))
    assert "manifest.json" in zf.namelist()
    man = json.loads(zf.read("manifest.json").decode("utf-8"))
    assert man["version"] == "3.5.32"


def test_embedded_console_is_3532():
    m = re.search(r'CONSOLE_HTML = r"""', adv())
    assert m
    tail = adv()[m.end():m.end() + 400000]
    j = tail.find('\n"""')
    html = tail[:j]
    assert '<div class="v">v3.5.32</div>' in html


def test_installer_surfaces():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.32.exe"' in nsi
    assert 'VIProductVersion "3.5.32.0"' in nsi
    # v3.5.32 THE LAN FIX ships in the installer too
    assert 'File "/oname=FIX-FIREWALL.bat" "../FIX-FIREWALL.bat"' in nsi
    assert '"DisplayVersion" "3.5.32"' in nsi
    for rel in ("../extension/content/api.js",
                "../extension/content/hook.js",
                "../extension/content/relay.js",
                "../extension/i18n.js",
                "../extension/managed.json"):
        # the setup.nsi carries them as File "/oname=..." "<rel>" - the
        # exact shape nsi_missing_refs() pre-validates before makensis
        assert ('"%s"' % rel) in nsi, rel
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "Version: 3.5.32" in ctrl


def test_api_and_start_here_updated():
    api = io.open(os.path.join(ROOT, "docs", "API.md"),
                  encoding="utf-8").read()
    assert "/api/local-token" in api
    assert "token_fp" in api
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert st.startswith("AdvPrint Pro (Advanced Printer) v3.5.32")
    assert "QUICK NOTE ON v3.5.32 - THE LAN FIX" in st
    assert "QUICK NOTE ON v3.5.31" in st
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.31 - ONE CONFIG FILE + TOKEN FINGERPRINT" in ch


# ------------------------------------------------------------
# 7. v3.5.32: the 3.5.30 features are BACK in the hub
# ------------------------------------------------------------
def test_3530_features_restored():
    a = adv_unix()
    # THE DATA FOLDER MOVE (3.5.30) is back
    assert "def _data_dir_default():" in a
    assert "def _migrate_legacy():" in a
    assert ('"data_dir": _env("DATA", _data_dir_default()),') in a
    assert "_migrate_legacy()             # v3.5.32" in a
    assert "canonical_config_merge()      # v3.5.31" in a
    # THE PRINTTO BACKEND (3.5.30) is back
    assert "def _win_printto(path, printer):" in a
    assert 'return target or "OS default (printto)"' in a
    # THE LAN PEERS REST (3.5.30) is back
    assert a.count('if route == "/api/peers":') == 2
    assert 'if route == "/api/peers/remove":' in a
    # the peers card UI is back in the embedded console
    assert "apPeerCard" in a


def test_data_dir_default_unix():
    import os as _os
    d = advprint._data_dir_default()
    if _os.name != "nt":
        assert d == _os.path.join(_os.path.expanduser("~"),
                                  ".advprint-pro")


def test_peers_rest_roundtrip(hub):
    code, d = hub.post("/api/peers",
                       {"url": "http://192.168.1.77:9235",
                        "name": "RestLab"})
    assert code == 200 and d.get("ok") is True
    assert any(p.get("url") == "http://192.168.1.77:9235"
               for p in d.get("peers") or [])
    code, d = hub.get("/api/peers")
    assert code == 200
    code, d = hub.post("/api/peers/remove",
                       {"url": "http://192.168.1.77:9235"})
    assert code == 200 and d.get("removed") == 1


# ------------------------------------------------------------
# 10. v3.5.32 THE LAN FIX - other phones / PCs can open the hub
#     (the owner: "other phone or pc cant access /send or /ui -
#     only own pc it work")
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
    explicitly; the first 3.5.32 boot turns LAN sharing ON once
    (marker-gated) and the console switch can still turn it off."""
    data_dir = str(tmp_path)
    monkeypatch.setitem(advprint.CFG, "data_dir", data_dir)
    monkeypatch.setitem(advprint.CFG, "share_lan", False)
    # an EXISTING install: config.json present with share_lan false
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
    # the migration does NOT flip it again after the marker exists
    assert advprint.CFG["share_lan"] is False


def test_lan_open_migrate_skips_fresh_install(tmp_path, monkeypatch):
    """No config.json (fresh install) -> nothing written; the factory
    default is already ON."""
    data_dir = str(tmp_path)
    monkeypatch.setitem(advprint.CFG, "data_dir", data_dir)
    monkeypatch.setitem(advprint.CFG, "share_lan", True)
    advprint.lan_open_migrate()
    assert os.path.isfile(os.path.join(data_dir, ".lan-open-migrated-3532"))
    assert not os.path.isfile(advprint.config_path())


def test_health_carries_hub_fw(hub):
    """/health reports the inbound TCP rule state (None off-Windows,
    True/False on Windows) next to the existing hub_mdns_fw."""
    code, h = hub.get("/health", token=None)
    assert code == 200
    assert "hub_fw" in h
    assert "hub_mdns_fw" in h
    if os.name != "nt":
        assert h.get("hub_fw") is None


def test_lan_fix_surfaces_source_lock():
    """The boot-log FIREWALL hint, the doctor rows and the console
    blocked-note are all in the tree."""
    a, u = adv(), adv_unix()
    assert a == u, "the hub twins drifted apart"
    # boot log: LAN URLs for other devices + the firewall warning
    assert "other PCs / phones: http://%s:%d/ui (console) +" in a
    assert "Windows Firewall is BLOCKING inbound TCP %d" in a
    assert "run FIX-FIREWALL.bat from the install folder" in a
    # doctor rows
    assert 'results.append(("LAN sharing"' in a
    assert '"Firewall inbound TCP %d" % CFG["port"]' in a
    # the one-time migration + /health field
    assert "def lan_open_migrate():" in a
    assert '.lan-open-migrated-3532' in a
    assert '"hub_fw": firewall_rule_ok(),' in a
    # the console LAN card blocked note + one-click fix
    assert 'id="hubTcpFwNote"' in a
    assert 'id="hubTcpFwFix"' in a
    assert "window._lastHealth.hub_fw === false" in a
    b = io.open(os.path.join(UNIX_HUB, "console.html"), encoding="utf-8").read()
    assert 'id="hubTcpFwNote"' in b and 'id="hubTcpFwFix"' in b


def test_fix_firewall_bat_ships():
    """FIX-FIREWALL.bat exists at the tree root (CRLF), adds the TCP
    9235 + UDP 5353 rules, and the Setup exe carries it."""
    p = os.path.join(ROOT, "FIX-FIREWALL.bat")
    raw = io.open(p, "rb").read()
    assert b"\r\n" in raw, "batch files must keep CRLF"
    txt = raw.decode("ascii")
    assert 'name="AdvPrint Pro" dir=in action=allow protocol=TCP localport=9235' in txt
    assert 'name="AdvPrint Pro mDNS" dir=in action=allow protocol=UDP localport=5353' in txt
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert 'File "/oname=FIX-FIREWALL.bat" "../FIX-FIREWALL.bat"' in nsi
