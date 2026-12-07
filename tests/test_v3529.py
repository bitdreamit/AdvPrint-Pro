"""v3.5.29 - THE SIMPLE CONNECT - release lock tests.

The owner asked (3.5.29, base 3.5.28):
   no install hub only chrome extention center pc ip:port and token
   add click connect but not connect it centerbub is too complecacted
   give mescreen shoot and update documentatoion docs also. connect
   extention hit center hub then center hub show list then connect
   alow simple process and fast connect need now fleet is very
   complected no one can connect now. update simlesimply and
   profetional and easy and extention when connect other it option
   gose ui access own related

This file locks the v3.5.29 release:
  1. the version bump surface carries 3.5.29 (both twins, byte
     identical, the VERSION_NAME head names THE SIMPLE CONNECT),
  2. POST /connect/pair + GET /connect/status - ONE pairing call on
     EVERY hub role; the token IS the approval; the extension lands
     in the node registry; a wrong token answers 401 with the fix,
  3. THE CONNECTIONS CARD - the first card on Console > Fleet on
     EVERY role (the /fleet/nodes central-only gate is gone),
  4. THE POPUP - the mode radio picks itself from the typed address
     and Connect does the REAL handshake (hubConnect POSTs
     /connect/pair; the exact error rides back),
  5. THE EXTENSION'S OWN OPTIONS VIEW - the own panel (printer +
     history on the center hub) when it prints through another PC,
  6. every carried guarantee is untouched (test_v3528 + test_v3527
     run beside).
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
EXT = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def console():
    return io.open(os.path.join(UNIX_HUB, "console.html"),
                   encoding="utf-8").read()


def ext(rel):
    return io.open(os.path.join(EXT, rel), encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.29)
# ============================================================
def test_v3529_version_txt():
    assert V == "3.5.29"


def test_v3529_twins_carry_3529_and_are_identical():
    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()
    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()
    assert 'VERSION = "3.5.29"' in a
    assert 'VERSION = "3.5.29"' in b
    assert a == b, "the twins drifted - copy unix -> windows again"


def test_v3529_version_name_head():
    t = adv()
    i = t.index("VERSION_NAME = (")
    head = t[i:i + 160]
    assert "v3.5.29 (THE SIMPLE CONNECT" in head
    # the historic CARRIED-FROM chain still closes the string
    assert "CARRIED FROM v3.5.26 UNCHANGED" in t[i:i + 4600]


def test_v3529_installers_carry_3529():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.29" in nsi and "3.5.28" not in nsi
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "3.5.29" in ctrl and "3.5.28" not in ctrl
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.29"' in man and "3.5.28" not in man


def test_v3529_build_all_has_step_26():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "26. v3.5.29 THE SIMPLE CONNECT" in ba
    assert "25. v3.5.28 THE SETUP PANEL" in ba


# ============================================================
# 2. THE SIMPLE CONNECT endpoints (engine source + LIVE wire)
# ============================================================
def test_v3529_pair_routes_in_the_open_sets():
    t = adv()
    # the LAN-open sets carry the two new routes
    assert '    "/connect/pair",    # v3.5.29 THE SIMPLE CONNECT' in t
    assert '    "/connect/status",  # v3.5.29 THE SIMPLE CONNECT' in t
    # the dispatch blocks exist with the plain-words 401
    assert 'if route == "/connect/pair":' in t
    assert 'if route == "/connect/status":' in t
    assert "wrong pairing token - open the hub console" in t
    # the token IS the approval: the registry row lands approved=1
    needle = ('db_fleet_upsert_node(nid, nm, self._client_ip(), 0,\n'
              '                                     '
              'str(b.get("version") or "")[:24],\n'
              '                                     approved=1)')
    assert needle in t
    assert 'details="extension paired (SIMPLE CONNECT)")' in t


def test_v3529_fleet_nodes_answers_on_every_role():
    t = adv()
    i = t.index('if route == "/fleet/nodes":')
    block = t[i:i + 400]
    assert "v3.5.29 THE SIMPLE CONNECT" in block
    # the central-only gate is gone from the block
    assert "this hub is not the central hub" not in block
    assert "nodes = db_fleet_nodes()" in block


def test_v3529_pair_live(hub):
    nid = "a1a1b2b2a1a1b2b2"
    advprint.db_fleet_remove_node(nid)
    try:
        # no token (the client sends an empty one) -> the plain-words 401
        code, body = hub.post("/connect/pair", token="", body={
            "ext_id": nid, "name": "Chrome extension",
            "version": "3.5.29"})
        assert code == 401
        assert "wrong pairing token" in body["error"]
        # a WRONG token -> the same plain-words 401
        code, body = hub.post("/connect/pair", token="not-the-token",
                              body={"ext_id": nid, "name": "x",
                                    "version": "3.5.29"})
        assert code == 401
        assert "wrong pairing token" in body["error"]
        # the right token -> approved instantly + the hub answers
        code, body = hub.post("/connect/pair", body={
            "ext_id": nid, "name": "Chrome extension",
            "version": "3.5.29"},
            headers={"X-AdvPrint-Token": hub.token})
        assert code == 200 and body["ok"], body
        assert body["approved"] is True
        assert body["hub_name"]
        assert body["hub_version"] == "3.5.29"
        assert "default_printer" in body
        # the extension landed in the registry (the Connections card)
        code, body = hub.get("/fleet/nodes",
                             headers={"X-AdvPrint-Token": hub.token})
        assert code == 200 and body["ok"]
        names = [n["name"] for n in body["nodes"]]
        assert any(n.startswith("Extension") for n in names), names
        mine = [n for n in body["nodes"] if n["node_id"] == nid]
        assert mine and mine[0]["approved"] == 1
        # the status probe answers with the same one token
        code, body = hub.get("/connect/status",
                             headers={"X-AdvPrint-Token": hub.token})
        assert code == 200 and body["ok"]
        assert body["hub_version"] == "3.5.29"
        # a WRONG token on the status probe -> 401
        code, body = hub.get("/connect/status", token="nope")
        assert code == 401
    finally:
        advprint.db_fleet_remove_node(nid)


# ============================================================
# 3. THE CONNECTIONS CARD (console, first card, every role)
# ============================================================
def test_v3529_console_connections_card():
    c = console()
    assert '<div class="card" id="fleetConnectCard">' in c
    assert 'id="connTbl"' in c
    assert 'id="connCount"' in c
    assert "<b>Simple connect:</b>" in c
    # the old table stays as the central-role detail view
    assert "Fleet detail — full columns + approval" in c
    # the fetch is unconditional now (every role)
    assert 'var p1 = api("/fleet/nodes")' in c
    assert '(role === "central")\n    ? api("/fleet/nodes")' not in c


# ============================================================
# 4. THE POPUP (the mode picks itself + the REAL handshake)
# ============================================================
def test_v3529_popup_simple_connect():
    html = ext("popup.html")
    assert 'id="ver">v%s<' % V in html
    assert "SIMPLE CONNECT: type the hub's address" in html
    assert "#msg.ok" in html
    js = ext("popup.js")
    assert "v3.5.29 THE SIMPLE CONNECT" in js
    # the radio picks itself from the typed address
    assert 'isLoopback ? "local" : "center"' in js
    assert "/^(localhost|127\\.|0\\.0\\.0\\.0|::1|\\[::1\\]|\\[::\\])$/i" in js
    # the success names the hub; the failure rides the exact error
    assert '(r.hub_name ? " - " + r.hub_name : "")' in js
    assert "(r && r.error) ? r.error" in js
    bg = ext("background.js")
    assert 'act2.url + "/connect/pair"' in bg
    assert '"wrong pairing token - copy the hub token"' in bg
    assert "allow inbound TCP 9235" in bg
    assert "hub_name: hubName, hub_version: hubVer" in bg


def test_v3529_manifest_and_stamps():
    man = json.loads(ext("manifest.json"))
    assert man["version"] == "3.5.29"
    assert "<all_urls>" in man["host_permissions"]
    apijs = ext(os.path.join("content", "api.js"))
    assert '_apVerFallback = "%s"' % V in apijs
    i18n = ext("i18n.js")
    assert "v%s - UI language" % V in i18n
    assert "SIMPLE CONNECT: type the hub's address" in i18n


# ============================================================
# 5. THE EXTENSION'S OWN OPTIONS VIEW
# ============================================================
def test_v3529_options_own_view():
    html = ext("options.html")
    assert 'id="ownPanel"' in html
    assert "MY PRINTER ON THIS HUB" in html
    assert "MY PRINT HISTORY ON THIS HUB" in html
    assert 'id="ownPrinter"' in html
    assert 'id="ownHist"' in html
    assert "v%s" % V in html
    js = ext("options.js")
    assert "async function showOwnPanel" in js
    assert '"/connect/status"' in js
    assert "advPrinterMem" in js
    assert '"extHistory"' in js
    assert '"historyClear"' in js


def test_v3529_embedded_zip_is_fresh():
    t = adv()
    assert "EXT_ZIP_B64" in t
    m = re.search(r'^EXT_ZIP_B64 = "([^"]+)"$', t, re.M)
    assert m, "EXT_ZIP_B64 missing"
    blob = base64.b64decode(m.group(1))
    assert blob[:2] == b"PK"
    zf = zipfile.ZipFile(io.BytesIO(blob))
    man = json.loads(zf.read("manifest.json").decode("utf-8"))
    assert man["version"] == "3.5.29", "stale embedded extension zip"


# ============================================================
# 6. carried guarantees untouched
# ============================================================
def test_v3529_carried_setup_panel_and_premium():
    t = adv()
    # 3.5.28 carried: the premium config keys + the approve endpoint
    assert '"fleet_approve"' in t
    assert '"/fleet/approve"' in t or "fleet/approve" in t
    # 3.5.27 carried: the fleet registry + the join page
    assert "def db_fleet_upsert_node(" in t
    assert '"/fleet/join"' in t
    # the console keeps the premium + audit cards
    c = console()
    assert "fleetApprove" in c
    assert "fleetAuditTbl" in c


def test_v3529_release_notes_exist():
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V)
    t = io.open(p, encoding="utf-8").read()
    assert "THE SIMPLE CONNECT" in t
    assert "/connect/pair" in t
    assert "THE CONNECTIONS CARD" in t
