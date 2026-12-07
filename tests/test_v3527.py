"""v3.5.27 - THE FLEET - the center hub manages everything + the
extension without a local hub + own + other PCs' history in one place.

The owner asked (3.5.27):
  "now base 3.5.26 update better vesrsion every pc needed installed
   adbprinter hub if use advprinter extention crx, how hub update so
   that center hub can handel extention also and managed, so center
   pc, or indevidual pc advprinter hub independent / no indepented
   both can maanged setip extra option setting togol seiing to setup
   diffrent ip and setting related so option click to connect center
   hub with/without own setup on this pc and panged history of own
   and other so it be more professional"

This file locks the v3.5.27 release:
  1. the version bump surface carries 3.5.27 (both twins, byte
     identical, VERSION.txt / setup.nsi / deb / manifest),
  2. THE FLEET CONFIG - the six fleet_* keys (keys, types, defaults,
     redaction, POST /config validation),
  3. THE CENTER (live HTTP) - /fleet/register + /fleet/heartbeat
     token-checked, the node registry, /fleet/history + /jobs merge
     with F<n> ids + node badges, /fleet/remove,
  4. THE NODE (live HTTP) - the join page 403/200, the heartbeat
     client against a stub center, /jobs?fleet=1 proxy error paths,
  5. WITH/WITHOUT OWN SETUP - fleet_share_paused() drives
     ipp_printer_enabled() + the LAN listener gate,
  6. THE CONSOLE - the Fleet tab (roles, join link, nodes, switches,
     fleet history) + the history node badge,
  7. THE EXTENSION - the hub-address setting + version markers,
  8. every carried guarantee is untouched (test_v3526 runs beside).
"""
import io
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402
import urllib.request  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def console():
    return io.open(os.path.join(UNIX_HUB, "console.html"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.27)
# ============================================================
def test_v3527_version_txt():
    assert V == "3.5.29"


def test_v3527_twins_carry_3527_and_are_identical():
    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()
    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()
    assert 'VERSION = "3.5.29"' in a
    assert 'VERSION = "3.5.29"' in b
    assert a == b, "the twins drifted - copy unix -> windows again"


def test_v3527_version_name_head():
    t = adv()
    i = t.index("VERSION_NAME = (")
    head = t[i:i + 120]
    assert "v3.5.29 (THE SIMPLE CONNECT" in head
    assert "CARRIED FROM v3.5.26 UNCHANGED" in t[i:i + 4200]


def test_v3527_installers_carry_3527():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.29" in nsi and "3.5.28" not in nsi
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "3.5.29" in ctrl and "3.5.28" not in ctrl
    man = io.open(os.path.join(ROOT, "extension", "manifest.json"),
                  encoding="utf-8").read()
    assert "3.5.29" in man and "3.5.28" not in man


def test_v3527_build_all_has_step_24():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "24. v3.5.27 THE FLEET" in ba
    assert "23. v3.5.26 THE ONE PRINTER IP" in ba


# ============================================================
# 2. THE FLEET CONFIG
# ============================================================
def test_v3527_fleet_config_keys_registered():
    for k in ("fleet_role", "fleet_central_url", "fleet_token",
              "fleet_node_name", "fleet_keep_local",
              "fleet_share_history"):
        assert k in advprint.CONFIG_KEYS, k
    assert advprint.CONFIG_TYPES.get("fleet_role") is str
    assert advprint.CONFIG_TYPES.get("fleet_central_url") is str
    assert advprint.CONFIG_TYPES.get("fleet_keep_local") is bool
    assert advprint.CONFIG_TYPES.get("fleet_share_history") is bool
    t = adv()
    assert '"fleet_role": "standalone",' in t
    assert '"fleet_central_url": "",' in t
    assert '"fleet_keep_local": True,' in t
    assert '"fleet_share_history": True,' in t


def test_v3527_fleet_token_is_redacted():
    assert "fleet_token" in advprint.REDACT_KEYS
    advprint.CFG["fleet_token"] = "0123456789abcdefXYZ"
    try:
        red = advprint.redacted_config()
        shown = red.get("fleet_token") or ""
        assert "0123456789abcdefXYZ" not in shown
        assert shown                       # masked but present
    finally:
        advprint.CFG["fleet_token"] = ""


def test_v3527_fleet_helpers_exist():
    for fn in ("fleet_role", "fleet_node_name", "fleet_central_base",
               "fleet_node_id", "fleet_share_paused",
               "fleet_status_public", "fleet_join_url",
               "fleet_central_info", "fleet_collect_events",
               "fleet_heartbeat_once", "fleet_sync_tick",
               "fleet_proxy_history", "fleet_join_page_html"):
        assert hasattr(advprint, fn), fn
    assert advprint.FLEET_HEARTBEAT_SECONDS == 20.0
    assert advprint.FLEET_ROWS_MAX >= 1000
    assert advprint.fleet_role() == "standalone"
    nid = advprint.fleet_node_id()
    assert re.fullmatch(r"[0-9a-f]{8,32}", nid)
    assert nid == advprint.fleet_node_id()      # stable


def test_v3527_fleet_share_paused_matrix():
    cfg = advprint.CFG
    old = {k: cfg.get(k) for k in ("fleet_role", "fleet_keep_local",
                                   "fleet_central_url",
                                   "ipp_printer")}
    try:
        cfg["ipp_printer"] = True      # the suite may have flipped it
        cfg["fleet_role"] = "standalone"
        cfg["fleet_central_url"] = "http://192.168.1.102:9235"
        assert advprint.fleet_share_paused() is False
        cfg["fleet_role"] = "node"
        cfg["fleet_keep_local"] = True
        assert advprint.fleet_share_paused() is False
        cfg["fleet_keep_local"] = False
        assert advprint.fleet_share_paused() is True
        cfg["fleet_central_url"] = ""
        assert advprint.fleet_share_paused() is False
        cfg["fleet_central_url"] = "http://192.168.1.102:9235"
        # the share-pause gate drives the IPP printer surface
        assert advprint.ipp_printer_enabled() is False
        cfg["fleet_keep_local"] = True
        assert advprint.ipp_printer_enabled() is True
    finally:
        cfg.update(old)


def test_v3527_lan_listener_gate_carries_the_pause():
    t = adv()
    seg = t[t.index("def lan_listen_ensure():"):]
    seg = seg[:seg.index("\ndef ", 1)]
    assert "and not fleet_share_paused()" in seg


# ============================================================
# 3. THE CENTER (live HTTP)
# ============================================================
@pytest.fixture
def central(hub):
    """Flip the live test hub to CENTRAL mode for the fleet tests
    and back to standalone afterwards."""
    code, body = hub.post("/config", body={"fleet_role": "central"})
    assert code == 200 and body["ok"], body
    yield hub
    hub.post("/config", body={"fleet_role": "standalone",
                              "fleet_central_url": "",
                              "fleet_token": ""})


def test_v3527_fleet_endpoints_reject_wrong_token(hub):
    code, body = hub.post("/fleet/register", body={}, token=None)
    assert code == 401, body                       # NO token at all
    code, body = hub.post("/fleet/heartbeat",
                          body={"node_id": "a" * 16},
                          token="wrong-token")
    assert code == 401, body


def test_v3527_fleet_register_and_nodes(central):
    nid = "0123abcd0123abcd"
    code, body = central.post("/fleet/register", body={
        "node_id": nid, "name": "Reception-PC", "host": "192.168.1.50",
        "port": 9235, "version": "3.5.27", "printers": ["HP Laser"],
        "events": []})
    assert code == 200, body
    assert body["ok"] is True
    assert body["central"]["name"]
    assert body["central"]["ext"]["zip_url"].startswith("http://")
    code, body = central.get("/fleet/nodes")
    assert code == 200 and body["ok"]
    names = [n["name"] for n in body["nodes"]]
    assert "Reception-PC" in names
    node = [n for n in body["nodes"] if n["name"] == "Reception-PC"][0]
    assert node["online"] is True
    assert node["ip"] == "192.168.1.50"
    assert node["version"] == "3.5.27"
    assert node["printers"] == ["HP Laser"]
    assert body["join_url"].startswith("http://")
    assert "/fleet/join?token=" in body["join_url"]
    # malformed node ids are refused
    code, body = central.post("/fleet/register",
                          body={"node_id": "NOT-HEX", "name": "x"})
    assert code == 400


def test_v3527_fleet_heartbeat_upserts_history(central):
    nid = "0123abcd0123abcd"
    evs = [
        {"id": 1, "created_at": "2026-12-06T09:00:00", "kind": "a4",
         "title": "invoice-q", "printer": "HP Laser", "copies": 1,
         "status": "queued", "error": "", "source": "api",
         "origin_ip": "192.168.1.50"},
        {"id": 1, "created_at": "2026-12-06T09:00:04", "kind": "a4",
         "title": "invoice-q", "printer": "HP Laser", "copies": 1,
         "status": "printed", "error": "", "source": "api",
         "origin_ip": "192.168.1.50"},
        {"id": 2, "created_at": "2026-12-06T09:05:00", "kind": "thermal",
         "title": "receipt", "printer": "Star TSP", "copies": 2,
         "status": "printed", "error": "", "source": "extension",
         "origin_ip": "192.168.1.50"},
    ]
    code, body = central.post("/fleet/heartbeat", body={
        "node_id": nid, "name": "Reception-PC", "host": "192.168.1.50",
        "port": 9235, "version": "3.5.27", "events": evs})
    assert code == 200 and body["ok"]
    assert body["stored"] == 3
    # re-push the same rows -> UPSERT, no duplicates
    code, body = central.post("/fleet/heartbeat", body={
        "node_id": nid, "name": "Reception-PC", "host": "192.168.1.50",
        "port": 9235, "version": "3.5.27", "events": evs})
    assert code == 200 and body["stored"] == 3
    rows = advprint.db_fleet_jobs(50)
    assert len(rows) == 2                       # two distinct jobs
    inv = [r for r in rows if r["job_local_id"] == 1][0]
    assert inv["status"] == "printed"           # the newest status won
    assert inv["node_name"] == "Reception-PC"
    assert inv["origin"] == "fleet"
    assert str(inv["fj_id"]).isdigit()          # stable center-side id


def test_v3527_central_jobs_and_fleet_history_merge(central):
    code, body = central.get("/jobs?limit=50")
    assert code == 200
    fleet_rows = [j for j in body["jobs"] if j.get("origin") == "fleet"]
    assert fleet_rows, "the central /jobs answer must merge fleet rows"
    fr = fleet_rows[0]
    assert re.fullmatch(r"F\d+", str(fr["id"]))
    assert fr["node_name"] == "Reception-PC"
    # own rows carry no origin flag and numeric ids
    own = [j for j in body["jobs"] if j.get("origin") != "fleet"]
    assert all(str(j["id"]).isdigit() for j in own)
    # the dedicated merged endpoint
    code, body = central.get("/fleet/history?limit=50")
    assert code == 200 and body["ok"]
    assert any(j.get("origin") == "fleet" for j in body["jobs"])
    assert "Reception-PC" in body["nodes"]


def test_v3527_fleet_remove(central):
    code, body = central.post("/fleet/remove", body={"node_id": "deadbeef" * 2})
    assert code == 200 and body["ok"]
    # removing an unknown id is fine (idempotent) - malformed is not
    code, body = central.post("/fleet/remove", body={"node_id": "!!"})
    assert code == 400
    # re-register for later tests
    code, body = central.post("/fleet/register", body={
        "node_id": "0123abcd0123abcd", "name": "Reception-PC",
        "host": "192.168.1.50", "port": 9235, "version": "3.5.27",
        "printers": ["HP Laser"], "events": []})
    assert code == 200


# ============================================================
# 4. THE NODE (live HTTP)
# ============================================================
def test_v3527_fleet_join_page(hub):
    code, body = hub.get("/fleet/join?token=WRONG", token=None)
    assert code == 403
    html = body if isinstance(body, (str, bytes)) else b""
    if isinstance(html, bytes):
        html = html.decode("utf-8", "replace")
    assert "join" in html.lower()
    # the real token answers the page
    r = urllib.request.Request(
        hub.base + "/fleet/join?token=" + urllib.parse.quote(hub.token))
    with urllib.request.urlopen(r, timeout=10) as resp:
        page = resp.read().decode("utf-8")
        assert resp.getcode() == 200
    assert "/fleet/join?token=" in page
    assert "<textarea" in page
    assert "Fleet" in page


def test_v3527_fleet_register_needs_a_central(hub):
    # the test hub is standalone by default - the fleet POSTs answer
    # with the readable "not the central hub" error
    code, body = hub.post("/fleet/register", body={
        "node_id": "0123abcd0123abcd", "name": "x"})
    assert code == 400
    assert "not the central hub" in body["error"]
    code, body = hub.post("/fleet/remove", body={"node_id": "0" * 16})
    assert code == 400


def test_v3527_node_heartbeat_client_against_a_stub_center():
    """fleet_heartbeat_once() posts the full payload (token header,
    printers, events) and adopts the center's self-description."""
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            ln = int(self.headers.get("Content-Length") or 0)
            seen["token"] = self.headers.get("X-AdvPrint-Token")
            seen["path"] = self.path
            seen["body"] = json.loads(self.rfile.read(ln).decode())
            payload = json.dumps({
                "ok": True,
                "central": {"name": "Center-PC", "version": "3.5.27",
                            "url": "http://192.168.1.102:9235",
                            "hub_domain": "advprint.local",
                            "ext": {"zip_url":
                                    "http://192.168.1.102:9235/extension/"
                                    "advprint-pro-extension.zip"}},
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    cfg = advprint.CFG
    old = {k: cfg.get(k) for k in ("fleet_role", "fleet_central_url",
                                   "fleet_token", "fleet_node_name")}
    try:
        cfg["fleet_role"] = "node"
        cfg["fleet_central_url"] = "http://127.0.0.1:%d" % port
        cfg["fleet_token"] = "center-token-123"
        cfg["fleet_node_name"] = "Worker-PC"
        advprint.fleet_heartbeat_once()
        st = advprint.fleet_status_public()
        assert st["status"] == "connected"
        assert st["central_info"]["name"] == "Center-PC"
        assert st["central_info"]["ext"]["zip_url"].endswith(
            "/extension/advprint-pro-extension.zip")
        assert seen["token"] == "center-token-123"
        assert seen["path"] == "/fleet/heartbeat"
        assert seen["body"]["name"] == "Worker-PC"
        assert seen["body"]["node_id"] == advprint.fleet_node_id()
        assert isinstance(seen["body"]["events"], list)
    finally:
        cfg.update(old)
        with advprint._FLEET_LOCK:
            advprint._FLEET_STATE["status"] = "off"
            advprint._FLEET_STATE["central"] = {}
        srv.shutdown()


def test_v3527_fleet_config_post_validation(hub):
    # a bad role is refused
    code, body = hub.post("/config", body={"fleet_role": "boss"})
    assert code == 400 and "fleet_role" in body["error"]
    # a bad central URL is refused
    code, body = hub.post("/config",
                          body={"fleet_central_url": "ftp://x"})
    assert code == 400 and "fleet_central_url" in body["error"]
    # a bad node name is refused
    code, body = hub.post("/config",
                          body={"fleet_node_name": "<script>"})
    assert code == 400
    # a valid node switch sticks + shows in /health
    code, body = hub.post("/config", body={
        "fleet_role": "node",
        "fleet_central_url": "http://192.168.1.102:9235",
        "fleet_token": "t-center"})
    assert code == 200 and body["ok"]
    code, body = hub.get("/health")
    assert body["fleet_role"] == "node"
    assert body["fleet_central"] == "http://192.168.1.102:9235"
    assert body["fleet_status"]["status"] in ("connecting", "error")
    assert body["fleet_join_url"] is None        # only a central has one
    # back to standalone for the rest of the suite
    code, body = hub.post("/config", body={
        "fleet_role": "standalone", "fleet_central_url": "",
        "fleet_token": ""})
    assert code == 200
    code, body = hub.get("/health")
    assert body["fleet_role"] == "standalone"
    assert body["fleet_central"] is None


def test_v3527_node_history_proxy_error_paths(hub):
    cfg = advprint.CFG
    old = {k: cfg.get(k) for k in ("fleet_role", "fleet_central_url")}
    try:
        # node mode WITHOUT a central address -> the readable hint (400)
        cfg["fleet_role"] = "node"
        cfg["fleet_central_url"] = ""
        code, body = hub.get("/jobs?fleet=1")
        assert code == 400
        assert "not connected" in body["error"]
        # connected to a dead address -> unreachable (502)
        cfg["fleet_central_url"] = "http://127.0.0.1:1"
        code, body = hub.get("/jobs?fleet=1")
        assert code == 502
        assert "unreachable" in body["error"]
    finally:
        cfg.update(old)


def test_v3527_node_without_own_setup_answers_404_on_ipp(hub):
    cfg = advprint.CFG
    old = {k: cfg.get(k) for k in ("fleet_role", "fleet_central_url",
                                   "fleet_keep_local",
                                   "ipp_printer", "share_lan")}
    try:
        cfg["fleet_role"] = "node"
        cfg["fleet_central_url"] = "http://192.168.1.102:9235"
        cfg["fleet_keep_local"] = False
        cfg["ipp_printer"] = True
        cfg["share_lan"] = True
        assert advprint.ipp_printer_enabled() is False
        code, body = hub.get("/ipp/print")
        assert code == 404
        assert "IPP printer is off" in body["error"]
        code, body = hub.post("/ipp/print", body={})
        assert code == 404
    finally:
        cfg.update(old)


# ============================================================
# 5. THE CONSOLE
# ============================================================
def test_v3527_console_fleet_tab():
    c = console()
    for marker in ('data-tab="fleet"', 'id="p-fleet"', 'id="fleetRoles"',
                   'data-role="standalone"', 'data-role="central"',
                   'data-role="node"', 'id="fleetJoinLink"',
                   'id="fleetJoinCopy"', 'id="fleetNodesTbl"',
                   'id="fleetConnState"', 'id="fleetKeepLocal"',
                   'id="fleetShareHist"', 'id="fleetHistTbl"',
                   'id="fleetDisconnectBtn"', 'id="fleetConnectBtn"',
                   'id="fleetJoinInput"', 'data-fleetdel'):
        assert marker in c, marker


def test_v3527_console_fleet_js():
    c = console()
    assert "function fleetRoleNow()" in c
    assert "function renderFleet()" in c
    assert "function loadFleetData()" in c
    assert 'api("/fleet/nodes")' in c
    assert '"/fleet/history?limit=120"' in c
    assert '"/jobs?fleet=1&limit=120"' in c
    assert 'api("/config", { method: "POST", body: patch })' in c
    assert "var patch = { fleet_role: role };" in c
    assert 'patch.fleet_role = "node";' in c
    assert "if (name === \"fleet\"" in c


def test_v3527_console_history_fleet_rows():
    c = console()
    assert 'var fleetRow = j.origin === "fleet";' in c
    assert "hcb.disabled = !!fleetRow;" in c
    assert "+ (j.node_name || \"\")" in c          # the search haystack
    assert 'j.node_name' in c and 'esc(j.node_name)' in c
    assert "printed on " in c


def test_v3527_console_version_markers():
    c = console()
    assert '<div class="v">v3.5.29</div>' in c
    assert "AdvPrint-Pro-Extension-v3.5.29.zip" in c


# ============================================================
# 6. THE EXTENSION
# ============================================================
def test_v3527_extension_hub_address_setting():
    ojs = io.open(os.path.join(ROOT, "extension", "options.js"),
                  encoding="utf-8").read()
    assert 'const DEFAULT_HUB = "http://127.0.0.1:9235";' in ojs
    assert "function normHub(" in ojs
    assert 'storage.local.set({ hubUrl: v })' in ojs
    assert "saveHub" in ojs
    ohtml = io.open(os.path.join(ROOT, "extension", "options.html"),
                    encoding="utf-8").read()
    assert 'id="hubRow"' in ohtml and 'id="saveHub"' in ohtml
    assert "center pc" in ohtml.lower()
    bg = io.open(os.path.join(ROOT, "extension", "background.js"),
                 encoding="utf-8").read()
    # the console-open fallback follows the SAVED hub address
    seg = bg[bg.index('chrome.tabs.create({ url: base + "/extension/'):
             bg.index("/* ---------------- icon click")]
    assert "st2.hubUrl" in seg
    man = io.open(os.path.join(ROOT, "extension", "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.29"' in man
    pop = io.open(os.path.join(ROOT, "extension", "popup.html"),
                  encoding="utf-8").read()
    assert 'id="ver">v3.5.29</span>' in pop


def test_v3527_extension_zip_embedded_and_fresh():
    t = adv()
    assert "EXT_ZIP_B64" in t
    import base64
    m = re.search(r'^EXT_ZIP_B64 = "([^"]+)"$', t, re.M)
    assert m, "EXT_ZIP_B64 missing"
    blob = base64.b64decode(m.group(1))
    assert blob[:2] == b"PK"
    import zipfile
    zf = zipfile.ZipFile(io.BytesIO(blob))
    assert "manifest.json" in zf.namelist()
    man = json.loads(zf.read("manifest.json").decode("utf-8"))
    assert man["version"] == "3.5.29", "stale embedded extension zip"


# ============================================================
# 7. carried guarantees untouched
# ============================================================
def test_v3527_carried_one_printer_ip():
    t = adv()
    assert "def printer_ip()" in t
    assert '"printer_ip": printer_ip(),' in t
    assert "_ipp_printer_group(extra_uris=" in t or \
        "def _ipp_printer_group(" in t


def test_v3527_carried_extension_zip_delivery():
    t = adv()
    assert "/extension/advprint-pro-extension.zip" in t
    c = console()
    assert "extZipCard" in c


def test_v3527_carried_domain_mode():
    t = adv()
    assert '"hub_domain": "advprint.local"' in t
    assert "fix-mdns-firewall" in t
