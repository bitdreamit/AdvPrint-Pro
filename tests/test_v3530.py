#!/usr/bin/env python3
r"""
AdvPrint Pro v3.5.30 release tests - THE STEADY STATUS.

v3.5.30 = the 3.5.29 code + four honest upgrades:
  - THE STEADY STATUS ENGINE (the extension): the BACKGROUND owns the
    hub state - offline only after 3 failed /health probes IN A ROW,
    a 30 s state alarm, a wrong token reports "auth" and is NEVER
    offline, one successful print flips straight back to online, the
    pill names the hub (Name (ip:port));
  - THE LAN PEERS REST (the hub): GET/POST /api/peers +
    POST /api/peers/remove (tokened, deduped by URL, the live probe
    fills name + version) + the console Peer PCs card manager +
    the #peer= one-click hand-off bar;
  - THE DATA FOLDER MOVE (the hub): _data_dir_default() ->
    %LOCALAPPDATA%\AdvPrintPro (Windows) / ~/.advprint-pro (Unix),
    ADVPRINT_DATA still wins, _migrate_legacy() copies the old
    ~/.advprint folder once;
  - THE PRINTTO BACKEND (the hub): _win_printto() - ShellExecuteW
    "printto" when SumatraPDF is missing.

This file locks the v3.5.30 release:
  1. the version bump surface carries 3.5.30 (both hub twins byte
     identical, the VERSION_NAME head names THE STEADY STATUS),
  2. GET /api/peers - 401 without the token, 200 with it (the same
     live probe as /peers under the stable /api/* name),
  3. POST /api/peers adds + DEDUPES a fixed peer, the entry lands in
     config.json's peer_hubs, /api/peers/remove removes it, and every
     mutation is audited (peer.added / peer.removed),
  4. /health stays an OPEN probe (no token) and names v3.5.30,
  5. THE DATA FOLDER MOVE: _data_dir_default() picks the new
     canonical folder (env still wins) and _migrate_legacy() copies
     the old ~/.advprint folder once (marker-gated, never twice),
  6. THE PRINTTO BACKEND + THE STEADY STATUS sources are in place
     (_win_printto + FAILS_BEFORE_OFFLINE = 3 + the state engine),
  7. every carried guarantee is untouched (the 3.5.29 tests run
     beside this file).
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

EXT = os.path.join(ROOT, "extension")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
V = "3.5.30"


# ============================================================
# 1. the version bump surface
# ============================================================
def test_version_surface():
    assert advprint.VERSION == V
    twin_a = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
    twin_b = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                          "advprint.py")
    a = io.open(twin_a, "rb").read()
    b = io.open(twin_b, "rb").read()
    assert a == b, "the hub twins must stay byte-identical"
    assert b'VERSION = "3.5.30"' in a
    head = a.split(b'VERSION_NAME = ("', 1)[1][:80].decode("utf-8", "replace")
    assert head.startswith("v3.5.30 (THE STEADY STATUS")
    man = json.load(io.open(os.path.join(EXT, "manifest.json"),
                            encoding="utf-8"))
    assert man["version"] == V
    assert "3.5.30" in io.open(os.path.join(ROOT, "VERSION.txt"),
                               encoding="utf-8").read()
    for rel in ("installer/setup.nsi", "installer/deb/DEBIAN/control"):
        t = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        assert V in t and V_OLD_MISSING(t)
    assert os.path.isfile(os.path.join(
        ROOT, "docs", "RELEASE-NOTES-v%s.md" % V))


def V_OLD_MISSING(t):
    return "3.5.29" not in t


# ============================================================
# 2. /health stays an OPEN probe
# ============================================================
def test_health_open(hub):
    code, d = hub.get("/health", token=None)
    assert code == 200
    assert d["ok"] is True
    assert d["version"] == V


# ============================================================
# 3. THE LAN PEERS REST
# ============================================================
def test_api_peers_needs_token(hub):
    code, d = hub.get("/api/peers", token=None)
    assert code == 401
    code, d = hub.get("/api/peers", token="wrong-token")
    assert code == 401


def test_api_peers_get(hub, cfg_reset):
    code, d = hub.get("/api/peers")
    assert code == 200 and d["ok"] is True
    assert isinstance(d["peers"], list)
    # the same answer as /peers (the stable /api/* alias)
    code2, d2 = hub.get("/peers")
    assert code2 == 200 and d2["peers"] == d["peers"]


def test_api_peers_add_dedupe_remove(hub, cfg_reset):
    url = "http://10.9.9.9:9235"
    # add (the live probe against a dead address never blocks the save)
    code, d = hub.post("/api/peers", {"url": url, "name": "Lab-2"})
    assert code == 200 and d["ok"] is True
    peers = [p for p in d["peers"] if p.get("url") == url]
    assert len(peers) == 1 and peers[0]["name"] == "Lab-2"
    # the fixed peer landed in the config
    assert any(_peer_url_norm(p.get("url")) == _peer_url_norm(url)
               for p in (advprint.CFG.get("peer_hubs") or []))
    # dedupe: the same URL (even with a trailing slash) never doubles
    code, d = hub.post("/api/peers", {"url": url + "/"})
    assert code == 200
    assert len([p for p in d["peers"]
                if _peer_url_norm(p.get("url")) == _peer_url_norm(url)]) == 1
    # a bogus URL is rejected with the fix in plain words
    code, d = hub.post("/api/peers", {"url": "not-a-url"})
    assert code == 400 and "url" in d["error"]
    # remove
    code, d = hub.post("/api/peers/remove", {"url": url})
    assert code == 200 and d["removed"] == 1
    code, d = hub.get("/api/peers")
    assert not [p for p in d["peers"] if p.get("url") == url]


def test_api_peers_mutations_audited(hub, cfg_reset):
    url = "http://10.9.9.10:9235"
    hub.post("/api/peers", {"url": url})
    hub.post("/api/peers/remove", {"url": url})
    events = [r.get("event") for r in advprint.audit_list(limit=50)]
    assert "peer.added" in events and "peer.removed" in events


def _peer_url_norm(u):
    try:
        return advprint._peer_url_norm(u)
    except Exception:
        return str(u or "").rstrip("/").lower()


# ============================================================
# 4. THE DATA FOLDER MOVE
# ============================================================
def test_data_dir_default_unix(monkeypatch):
    monkeypatch.delenv("ADVPRINT_DATA", raising=False)
    monkeypatch.delenv("PRINTHUB_DATA", raising=False)
    monkeypatch.setattr(advprint.os, "name", "posix")
    d = advprint._data_dir_default()
    assert d == os.path.join(os.path.expanduser("~"), ".advprint-pro")


def test_data_dir_default_windows(monkeypatch):
    monkeypatch.setattr(advprint.os, "name", "nt")
    monkeypatch.setenv("LOCALAPPDATA", os.sep + "tmp" + os.sep + "la")
    d = advprint._data_dir_default()
    assert d == os.path.join(os.sep + "tmp" + os.sep + "la", "AdvPrintPro")
    # a service account without LOCALAPPDATA falls back to the old folder
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    d = advprint._data_dir_default()
    assert d == os.path.join(os.path.expanduser("~"), ".advprint")


def test_data_dir_env_wins(monkeypatch):
    # the env override is honored at the CFG layer:
    # "data_dir": _env("DATA", _data_dir_default())
    monkeypatch.setenv("ADVPRINT_DATA", os.sep + "tmp" + os.sep + "byhand")
    d = advprint._env("DATA", advprint._data_dir_default())
    assert d == os.sep + "tmp" + os.sep + "byhand"


def test_migrate_legacy_copies_once(tmp_path, monkeypatch, caplog):
    old_dir = tmp_path / ".advprint"
    old_dir.mkdir()
    (old_dir / "config.json").write_text('{"printer": "OldOne"}',
                                         encoding="utf-8")
    (old_dir / "history.db").write_bytes(b"sqlite")
    monkeypatch.delenv("ADVPRINT_DATA", raising=False)
    monkeypatch.delenv("PRINTHUB_DATA", raising=False)
    monkeypatch.setattr(advprint.os.path, "expanduser",
                        lambda p: str(tmp_path))
    new_dir = tmp_path / ".advprint-pro"
    marker = tmp_path / ".advprint-migrated-3530"
    # setitem RESTORES the hub fixture's data dir after the test -
    # leaving it on the (deleted) tmp folder would break every later
    # live-DB test in this session
    monkeypatch.setitem(advprint.CFG, "data_dir", str(new_dir))
    advprint._migrate_legacy()
    assert (new_dir / "config.json").is_file()
    assert (new_dir / "history.db").read_bytes() == b"sqlite"
    assert marker.is_file()
    # the copy is ONE-TIME: delete the new folder, the marker keeps it
    import shutil
    shutil.rmtree(new_dir)
    advprint._migrate_legacy()
    assert not new_dir.exists()
    # an explicit env folder is never touched
    monkeypatch.setenv("ADVPRINT_DATA", str(tmp_path / "byhand"))
    monkeypatch.setitem(advprint.CFG, "data_dir", str(tmp_path / "byhand"))
    advprint._migrate_legacy()
    assert not (tmp_path / "byhand").exists()


# ============================================================
# 5. THE PRINTTO BACKEND + THE STEADY STATUS sources
# ============================================================
def test_printto_backend_in_hub():
    t = io.open(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                encoding="utf-8").read()
    assert "def _win_printto(" in t
    assert 'ShellExecuteW(' in t and '"printto"' in t
    assert "if _win_printto(path, target):" in t


def test_steady_status_engine_in_extension():
    bg = io.open(os.path.join(EXT, "background.js"),
                 encoding="utf-8").read()
    assert "const FAILS_BEFORE_OFFLINE = 3;" in bg
    assert 'const STATE_ALARM = "advprint-state";' in bg
    assert "async function refreshHubState(" in bg
    assert "function markHubOk()" in bg
    assert "function markHubAuth()" in bg
    assert "function hubLabel(" in bg
    # the hubStatus message routes through the engine
    assert "await refreshHubState(msg && msg.force === true)" in bg
    # the popup renders, it does not own the state
    pop = io.open(os.path.join(EXT, "popup.js"), encoding="utf-8").read()
    assert "st.hub_label" in pop


# ============================================================
# 6. the console LAN peers card + #peer= hand-off
# ============================================================
def test_console_peer_card():
    html = io.open(os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
                   encoding="utf-8").read()
    for needle in ('id="peerHandoff"', 'id="peerAddBtn"', 'id="peerList"',
                   "/api/peers/remove", "data-peer-remove"):
        assert needle in html, needle
    # the console is embedded in BOTH hub twins (embed_console.py ran)
    twin = io.open(os.path.join(ROOT, "tool", "windows", "portable", "hub",
                                "advprint.py"), encoding="utf-8").read()
    assert 'id="peerHandoff"' in twin


# ============================================================
# 7. the served extension zip is the fresh 3.5.30 one
# ============================================================
def test_embedded_extension_zip_is_3530():
    z_path = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                          "advprint.py")
    t = io.open(z_path, encoding="utf-8").read()
    m = re.search(r'EXT_ZIP_B64 = "([^"]+)"', t)
    assert m, "EXT_ZIP_B64 not found"
    b = base64.b64decode(m.group(1))
    z = zipfile.ZipFile(io.BytesIO(b))
    man = json.loads(z.read("manifest.json").decode("utf-8"))
    assert man["version"] == V
