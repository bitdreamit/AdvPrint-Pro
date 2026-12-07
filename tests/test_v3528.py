"""v3.5.28 - THE SETUP PANEL + THE ONE CHOICE PER HUB + MANAGED OWN
HISTORY (extension) + FLEET PREMIUM & SECURE (center hub).

The owner asked (3.5.28, base 3.5.27):
  "every thing existing 3.5.27 same need extra topup same but needed
   extar setup option like to connect center hub if no hub exists in
   this pc or uant connect diffrent hub used , if connect this
   exosting hub or other pc hub goes when option button clock , also
   default printer is on every extention own chouse so sepereated by
   ip of own network ip but bydefault center hub default printer but
   can choose own chose aso  and managed own history etch update
   3.5.28 bumpversion base 3.5.27 fleet need more premioum option and
   neded seture add"

This file locks the v3.5.28 release:
  1. the version bump surface carries 3.5.28 (both twins, byte
     identical, VERSION.txt / setup.nsi / deb / manifest / build-all
     step 25),
  2. THE SETUP PANEL - the popup's Setup toggle + hub panel (This PC
     hub | Center / other PC + address + token + Connect, remembered
     open state) and the background hubConnect / activeHub /
     extHistory handlers,
  3. THE ONE CHOICE PER HUB - the printer memory keyed by the ACTIVE
     hub's host:port (advPrinterMem),
  4. MANAGED OWN HISTORY PER HUB - advHistoryMem updated on every job,
  5. FLEET PREMIUM - fleet_approve / fleet_node_limit /
     fleet_history_days config + POST /fleet/approve + the live
     approval / limit / retention flows,
  6. FLEET SECURE - fleet_join_nonce + POST /fleet/rotate-join + the
     heartbeat rate limit + GET /fleet/audit (the fleet_audit table),
  7. THE CONSOLE - the Premium card, the State column, the audit
     trail, the rotate button,
  8. every carried guarantee is untouched (test_v3527 runs beside).
"""
import io
import json
import os
import re
import sys
import time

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
# 1. the version bump surface (3.5.28)
# ============================================================
def test_v3528_version_txt():
    assert V == "3.5.29"


def test_v3528_twins_carry_3528_and_are_identical():
    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()
    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()
    assert 'VERSION = "3.5.29"' in a
    assert 'VERSION = "3.5.29"' in b
    assert a == b, "the twins drifted - copy unix -> windows again"


def test_v3528_version_name_head():
    t = adv()
    i = t.index("VERSION_NAME = (")
    head = t[i:i + 160]
    assert "v3.5.29 (THE SIMPLE CONNECT" in head
    # the historic CARRIED-FROM chain still closes the string
    assert "CARRIED FROM v3.5.26 UNCHANGED" in t[i:i + 4200]


def test_v3528_installers_carry_3528():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.29" in nsi and "3.5.28" not in nsi
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "3.5.29" in ctrl and "3.5.28" not in ctrl
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.29"' in man and "3.5.28" not in man


def test_v3528_build_all_has_step_25():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "25. v3.5.28 THE SETUP PANEL" in ba
    assert "24. v3.5.27 THE FLEET" in ba


# ============================================================
# 2. THE SETUP PANEL (extension popup)
# ============================================================
def test_v3528_popup_has_the_setup_panel():
    html = ext("popup.html")
    # the pill toggle (the owner's demo: Setup / Hide + aria wiring)
    assert 'id="setup"' in html
    assert 'aria-expanded' in html and 'aria-controls="setupPanel"' in html
    assert 'id="setupPanel" hidden' in html
    # the hub panel: source picker + address + token + Connect
    assert 'name="hubSrc"' in html and 'value="local"' in html
    assert 'value="center"' in html
    assert 'id="hubUrlInp"' in html and 'id="hubTokInp"' in html
    assert 'id="bConnectHub"' in html
    assert "This PC hub" in html and "Center / other PC" in html
    # the version badge carries 3.5.28
    assert 'id="ver">v3.5.29<' in html


def test_v3528_popup_logic_wires_the_panel():
    js = ext("popup.js")
    assert 'id("setup")' in js or '$("setup")' in js
    assert "advSetupOpen" in js                 # remembered open state
    assert "hubConnect" in js and "activeHub" in js
    # the old #connect refresh link is gone (replaced by the toggle)
    assert '$("connect")' not in js


def test_v3528_background_handlers_and_status_fields():
    js = ext("background.js")
    assert 'case "hubConnect"' in js
    assert 'case "activeHub"' in js
    assert 'case "extHistory"' in js
    assert "active_is_center" in js and "active_url" in js
    assert "_localProbe = { t: 0, up: null }" in js   # probe cache reset
    # a hub switch releases the parked jobs like a token fix does
    assert "changes.centerUrl" in js and "changes.hubMode" in js


def test_v3528_i18n_setup_keys():
    i18n = ext("i18n.js")
    for k in ("popSetup", "popSetupHide", "popSetupThisPc",
              "popSetupCenter", "popSetupConnect", "popSetupBad",
              "popSetupFail", "popStatusCenter"):
        assert k in i18n, k
    # both locales carry the block
    assert i18n.count("popSetupThisPc") >= 2


# ============================================================
# 3. THE ONE CHOICE PER HUB (per network ip)
# ============================================================
def test_v3528_printer_memory_is_keyed_per_hub():
    js = ext("popup.js")
    assert "advPrinterMem" in js
    assert "hubKeyOf" in js
    assert "_activeHubKey" in js and "_activeIsCenter" in js
    bg = ext("background.js")
    assert "hubKeyOfUrl" in bg and "activeHubKey" in bg


def test_v3528_managed_own_history_per_hub():
    bg = ext("background.js")
    assert "advHistoryMem" in bg
    # rememberJob writes BOTH layers and tags the hub key on the record
    seg = bg[bg.index("async function rememberJob"):]
    seg = seg[:seg.index("\nasync function ", 1)]
    assert "advHistoryMem" in seg and "hubKeyOfUrl" in seg
    assert '"hub: key"' in seg.replace("hub: key", '"hub: key"') or \
        "hub: key" in seg
    # verifyJobs folds the truth into BOTH layers
    seg2 = bg[bg.index("async function verifyJobs"):]
    seg2 = seg2[:seg2.index("\nasync function ", 1)]
    assert "advHistoryMem" in seg2
    # historyClear wipes the active hub's slice
    seg3 = bg[bg.index('case "historyClear"'):]
    seg3 = seg3[:seg3.index("case ", 1)]
    assert "advHistoryMem" in seg3


# ============================================================
# 4. FLEET PREMIUM - the config surface
# ============================================================
def test_v3528_fleet_premium_config_keys_registered():
    for k in ("fleet_approve", "fleet_node_limit",
              "fleet_history_days", "fleet_join_nonce"):
        assert k in advprint.CONFIG_KEYS, k
    assert advprint.CONFIG_TYPES.get("fleet_approve") is bool
    assert advprint.CONFIG_TYPES.get("fleet_node_limit") is int
    assert advprint.CONFIG_TYPES.get("fleet_history_days") is int
    assert advprint.CONFIG_TYPES.get("fleet_join_nonce") is str
    t = adv()
    assert '"fleet_approve": False,' in t
    assert '"fleet_node_limit": 0,' in t
    assert '"fleet_history_days": 0,' in t
    assert '"fleet_join_nonce": "",' in t


def test_v3528_join_nonce_is_redacted():
    assert "fleet_join_nonce" in advprint.REDACT_KEYS
    advprint.CFG["fleet_join_nonce"] = "0123456789abcdef"
    try:
        red = advprint.redacted_config()
        shown = red.get("fleet_join_nonce") or ""
        assert "0123456789abcdef" not in shown
    finally:
        advprint.CFG["fleet_join_nonce"] = ""


def test_v3528_fleet_premium_helpers_exist():
    for fn in ("db_fleet_set_approved", "db_fleet_node_exists",
               "db_fleet_node_approved", "db_fleet_approved_count",
               "db_fleet_audit", "db_fleet_audit_list",
               "db_fleet_prune_history"):
        assert hasattr(advprint, fn), fn
    assert advprint.FLEET_BEAT_MIN_SECONDS >= 1.0
    assert advprint.FLEET_NODE_LIMIT_MAX >= 100


def test_v3528_fleet_nodes_table_has_approved_column(hub):
    # db_init ran for the session hub - the migration added the column
    import sqlite3
    db_file = advprint.db_path()
    conn = sqlite3.connect(db_file)
    try:
        cols = {r[1] for r in conn.execute(
            "PRAGMA table_info(fleet_nodes)").fetchall()}
        assert "approved" in cols
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        assert "fleet_audit" in tables
    finally:
        conn.close()


def test_v3528_fleet_db_helpers_unit():
    nid = "aaaa1111aaaa1111"
    advprint.db_fleet_remove_node(nid)          # clean slate
    assert advprint.db_fleet_node_exists(nid) is False
    advprint.db_fleet_upsert_node(nid, "Unit-PC", "192.168.1.77", 9235,
                                  "3.5.28", ["P1"], approved=0)
    assert advprint.db_fleet_node_exists(nid) is True
    assert advprint.db_fleet_node_approved(nid) == 0
    # the owner's decision survives every later heartbeat (the UPDATE
    # part of the upsert never touches approved)
    advprint.db_fleet_upsert_node(nid, "Unit-PC", "192.168.1.77", 9235,
                                  "3.5.28", ["P1"], approved=1)
    assert advprint.db_fleet_node_approved(nid) == 0
    advprint.db_fleet_set_approved(nid, True)
    assert advprint.db_fleet_node_approved(nid) == 1
    assert advprint.db_fleet_approved_count() >= 1
    nodes = advprint.db_fleet_nodes()
    row = [n for n in nodes if n["node_id"] == nid][0]
    assert row["approved"] == 1 and row["state"] == "approved"
    # unknown ids answer approved (pre-3.5.28 registries never block)
    assert advprint.db_fleet_node_approved("ffff0000ffff0000") == 1
    advprint.db_fleet_remove_node(nid)


def test_v3528_fleet_audit_cap_and_prune():
    for i in range(7):
        advprint.db_fleet_audit("unit.event", node_id="a" * 16,
                                details="row %d" % i)
    rows = advprint.db_fleet_audit_list(5)
    assert len(rows) == 5
    assert rows[0]["details"] >= rows[1]["details"] or rows[0][
        "id"] > rows[1]["id"]
    # the retention prune drops ingested rows older than N days
    old = {"id": 901, "created_at": "2020-01-01T08:00:00", "kind": "a4",
           "title": "old-row", "printer": "HP", "copies": 1,
           "status": "printed", "error": "", "source": "api",
           "origin_ip": "192.168.1.50"}
    new = dict(old, id=902, created_at="2099-01-01T08:00:00",
               title="new-row")
    nid = "bbbb2222bbbb2222"
    advprint.db_fleet_remove_node(nid)
    assert advprint.db_fleet_add_events(nid, "Prune-PC", [old, new]) == 2
    removed = advprint.db_fleet_prune_history(30)
    assert removed >= 1
    left = [r for r in advprint.db_fleet_jobs(500)
            if r["node_id"] == nid]
    assert [r["title"] for r in left] == ["new-row"]
    assert advprint.db_fleet_prune_history(0) == 0    # 0 = keep all
    advprint.db_fleet_remove_node(nid)


# ============================================================
# 5. FLEET PREMIUM + SECURE (live HTTP)
# ============================================================
@pytest.fixture
def central(hub):
    """Flip the live test hub to CENTRAL mode for the fleet tests
    and back to standalone afterwards (same pattern as test_v3527)."""
    code, body = hub.post("/config", body={"fleet_role": "central"})
    assert code == 200 and body["ok"], body
    yield hub
    hub.post("/config", body={"fleet_role": "standalone",
                              "fleet_central_url": "",
                              "fleet_token": "",
                              "fleet_approve": False,
                              "fleet_node_limit": 0,
                              "fleet_history_days": 0,
                              "fleet_join_nonce": ""})


def test_v3528_config_validation_premium(hub):
    # a bad nonce is refused
    code, body = hub.post("/config", body={"fleet_join_nonce": "xyz!!"})
    assert code == 400 and "fleet_join_nonce" in body["error"]
    # a bad limit is refused
    code, body = hub.post("/config", body={"fleet_node_limit": -1})
    assert code == 400 and "fleet_node_limit" in body["error"]
    code, body = hub.post("/config",
                          body={"fleet_node_limit": 100000})
    assert code == 400
    # bad retention is refused
    code, body = hub.post("/config", body={"fleet_history_days": -5})
    assert code == 400 and "fleet_history_days" in body["error"]
    # the good values stick
    code, body = hub.post("/config", body={
        "fleet_approve": True, "fleet_node_limit": 10,
        "fleet_history_days": 30,
        "fleet_join_nonce": "aabbccdd11223344"})
    assert code == 200 and body["ok"]
    code, body = hub.get("/health")
    assert body["fleet_approve"] is True
    assert body["fleet_node_limit"] == 10
    assert body["fleet_history_days"] == 30
    assert body["fleet_join_nonce_on"] is True
    # the nonce VALUE never reaches a /config reader
    code, body = hub.get("/config")
    assert "aabbccdd11223344" not in (body.get("fleet_join_nonce") or "")
    hub.post("/config", body={"fleet_approve": False,
                              "fleet_node_limit": 0,
                              "fleet_history_days": 0,
                              "fleet_join_nonce": ""})


def test_v3528_approval_flow_live(central):
    nid = "c1c24444c1c24444"
    advprint.db_fleet_remove_node(nid)
    try:
        # approve ON via the real /config endpoint
        code, body = central.post("/config", body={"fleet_approve": True})
        assert code == 200
        evs = [{"id": 11, "created_at": "2026-12-06T10:00:00",
                "kind": "a4", "title": "pending-doc", "printer": "HP",
                "copies": 1, "status": "printed", "error": "",
                "source": "api", "origin_ip": "192.168.1.60"}]
        # the join lands PENDING
        code, body = central.post("/fleet/register", body={
            "node_id": nid, "name": "Pending-PC", "host": "192.168.1.60",
            "port": 9235, "version": "3.5.28", "printers": ["HP"],
            "events": []})
        assert code == 200 and body["ok"] and body["approved"] is False
        # the beat is accepted (the node stays CONNECTED) but the rows
        # do NOT merge yet - the answer names the reason
        code, body = central.post("/fleet/heartbeat", body={
            "node_id": nid, "name": "Pending-PC", "host": "192.168.1.60",
            "port": 9235, "version": "3.5.28", "events": evs})
        assert code == 200 and body["ok"]
        assert body["approved"] is False and body["stored"] == 0
        assert "awaiting approval" in (body.get("note") or "")
        rows = [r for r in advprint.db_fleet_jobs(500)
                if r["node_id"] == nid]
        assert rows == []
        # the registry shows PENDING + the pending counter
        code, body = central.get("/fleet/nodes")
        node = [n for n in body["nodes"]
                if n["node_id"] == nid][0]
        assert node["approved"] == 0 and node["state"] == "pending"
        assert body["pending"] >= 1 and "premium" in body
        assert body["premium"]["approve"] is True
        # /health serves a CACHED snapshot (the background refresher is
        # not running under pytest) - rebuild it, then read the field
        advprint.build_health_snapshot()
        code, body = central.get("/health")
        assert body["fleet_pending"] >= 1
        # APPROVE -> the same rows merge on the next beat
        code, body = central.post("/fleet/approve",
                                  body={"node_id": nid, "approve": True})
        assert code == 200 and body["ok"] and body["approved"] is True
        code, body = central.post("/fleet/heartbeat", body={
            "node_id": nid, "name": "Pending-PC", "host": "192.168.1.60",
            "port": 9235, "version": "3.5.28", "events": evs})
        assert code == 200 and body["ok"] and body["stored"] == 1
        rows = [r for r in advprint.db_fleet_jobs(500)
                if r["node_id"] == nid]
        assert rows and rows[0]["title"] == "pending-doc"
        # DENY again -> the owner's click survives the next beat
        code, body = central.post("/fleet/approve",
                                  body={"node_id": nid, "approve": False})
        assert code == 200 and body["approved"] is False
        code, body = central.post("/fleet/heartbeat", body={
            "node_id": nid, "name": "Pending-PC", "host": "192.168.1.60",
            "port": 9235, "version": "3.5.28", "events": evs})
        assert code == 200 and body["stored"] == 0
        node = [n for n in
                central.get("/fleet/nodes")[1]["nodes"]
                if n["node_id"] == nid][0]
        assert node["approved"] == 0
    finally:
        advprint.db_fleet_remove_node(nid)
        central.post("/config", body={"fleet_approve": False})


def test_v3528_node_limit_live(central):
    a, b = "d1dd5555d1dd5555", "d2ee6666d2ee6666"
    advprint.db_fleet_remove_node(a)
    advprint.db_fleet_remove_node(b)
    # the suite's other fleet tests may have left nodes in the
    # registry - size the limit around the CURRENT approved count so
    # the test is order-independent
    pre = advprint.db_fleet_approved_count()
    try:
        code, body = central.post("/config",
                                  body={"fleet_node_limit": pre + 1})
        assert code == 200
        # the first node joins fully (approved count == pre + 1)
        code, body = central.post("/fleet/register", body={
            "node_id": a, "name": "First-PC", "host": "192.168.1.70",
            "port": 9235, "version": "3.5.28", "events": []})
        assert code == 200 and body["approved"] is True
        # a NEW node beyond the limit is refused with a readable 403
        code, body = central.post("/fleet/register", body={
            "node_id": b, "name": "Extra-PC", "host": "192.168.1.71",
            "port": 9235, "version": "3.5.28", "events": []})
        assert code == 403 and "node limit" in body["error"]
        assert advprint.db_fleet_node_exists(b) is False
        # raising the limit lets it in
        central.post("/config", body={"fleet_node_limit": pre + 5})
        code, body = central.post("/fleet/register", body={
            "node_id": b, "name": "Extra-PC", "host": "192.168.1.71",
            "port": 9235, "version": "3.5.28", "events": []})
        assert code == 200
        # 0 = unlimited again
        central.post("/config", body={"fleet_node_limit": 0})
        code, body = central.post("/fleet/register", body={
            "node_id": "d3ff7777d3ff7777", "name": "Third-PC",
            "host": "192.168.1.72", "port": 9235,
            "version": "3.5.28", "events": []})
        assert code == 200
        advprint.db_fleet_remove_node("d3ff7777d3ff7777")
    finally:
        advprint.db_fleet_remove_node(a)
        advprint.db_fleet_remove_node(b)
        central.post("/config", body={"fleet_node_limit": 0})


def test_v3528_heartbeat_rate_limit_live(central):
    nid = "e5aa8888e5aa8888"
    advprint.db_fleet_remove_node(nid)
    try:
        base = {"node_id": nid, "name": "Fast-PC",
                "host": "192.168.1.80", "port": 9235,
                "version": "3.5.28"}
        ev1 = [dict(id=21, created_at="2026-12-06T11:00:00", kind="a4",
                    title="beat-1", printer="HP", copies=1,
                    status="printed", error="", source="api",
                    origin_ip="192.168.1.80")]
        ev2 = [dict(id=22, created_at="2026-12-06T11:01:00", kind="a4",
                    title="beat-2", printer="HP", copies=1,
                    status="printed", error="", source="api",
                    origin_ip="192.168.1.80")]
        # first beat accepted
        code, body = central.post("/fleet/heartbeat",
                                  body=dict(base, events=ev1))
        assert code == 200 and body["ok"]
        # a CHANGED payload within the window is refused 429
        code, body = central.post("/fleet/heartbeat",
                                  body=dict(base, events=ev2))
        assert code == 429 and "rate limited" in body["error"]
        assert body.get("retry_after", 0) >= 1
        # an IDENTICAL payload is a retry - still ingests (idempotent)
        code, body = central.post("/fleet/heartbeat",
                                  body=dict(base, events=ev1))
        assert code == 200 and body["ok"]
    finally:
        advprint.db_fleet_remove_node(nid)


def test_v3528_rotate_join_link_live(central):
    tok = central.token
    # standard join works without a nonce
    code, body = central.get("/fleet/join?token=" + tok, token=None)
    assert code == 200
    # rotate -> the answer carries the fresh nonce + the new link
    code, body = central.post("/fleet/rotate-join", body={})
    assert code == 200 and body["ok"] and body["nonce"]
    assert body["join_url"].startswith("http://")
    assert "nonce=" in body["join_url"]
    nonce = body["nonce"]
    # the OLD-style link (no nonce) is dead
    code, body = central.get("/fleet/join?token=" + tok, token=None)
    html = body.decode("utf-8", "replace") if isinstance(body, bytes) \
        else str(body)
    assert code == 403 and "NOT current" in html
    # the NEW link (with the nonce) opens
    code, body = central.get(
        "/fleet/join?token=" + tok + "&nonce=" + nonce, token=None)
    assert code == 200
    # a WRONG nonce is dead too
    code, body = central.get(
        "/fleet/join?token=" + tok + "&nonce=" + "0" * 24, token=None)
    assert code == 403
    # switching the nonce off restores the standard join
    central.post("/config", body={"fleet_join_nonce": ""})
    code, body = central.get("/fleet/join?token=" + tok, token=None)
    assert code == 200


def test_v3528_fleet_audit_endpoint_live(central):
    code, body = central.get("/fleet/audit?limit=50")
    assert code == 200 and body["ok"]
    evs = body["events"]
    assert isinstance(evs, list) and evs, "the flow tests above fed events"
    kinds = {e["event"] for e in evs}
    assert "fleet.register" in kinds
    fields = {"at", "event", "node_id", "node_name", "ip", "details"}
    assert fields <= set(evs[0].keys())


# ============================================================
# 6. THE CONSOLE (Premium card, State column, audit, rotate)
# ============================================================
def test_v3528_console_premium_card():
    con = console()
    assert 'id="fleetApprove"' in con
    assert 'id="fleetLimitSel"' in con
    assert 'id="fleetKeepSel"' in con
    assert "Premium controls" in con
    assert "Approve new PCs manually" in con
    assert 'id="fleetPendingNote"' in con


def test_v3528_console_state_column_and_buttons():
    con = console()
    assert "<th>State</th>" in con
    assert "data-fleetapprove" in con and "data-fleetdeny" in con
    assert "APPROVED" in con and "PENDING" in con


def test_v3528_console_audit_and_rotate():
    con = console()
    assert 'id="fleetAuditTbl"' in con
    assert "Fleet audit trail" in con
    assert 'id="fleetRotateBtn"' in con
    assert 'id="fleetNonceChip"' in con
    assert '"/fleet/audit?limit=120"' in con
    assert '"/fleet/rotate-join"' in con
    assert '"/fleet/approve"' in con


def test_v3528_console_embedded_in_hub():
    t = adv()
    assert 'id="fleetRotateBtn"' in t
    assert 'id="fleetAuditTbl"' in t
    assert 'id="fleetApprove"' in t
    # the docs-button count is unchanged (no new docs tab)
    block = t.split('CONSOLE_HTML = r"""')[1].split('"""')[0]
    assert block.count('data-docs="') == 18


def test_v3528_health_and_nodes_carry_premium(central):
    code, body = central.get("/health")
    for k in ("fleet_approve", "fleet_node_limit",
              "fleet_history_days", "fleet_join_nonce_on",
              "fleet_pending"):
        assert k in body, k
    code, body = central.get("/fleet/nodes")
    assert "pending" in body and "premium" in body
    assert body["join_url"].startswith("http://")


# ============================================================
# 7. the fleet_join_url carries the nonce when set
# ============================================================
def test_v3528_join_url_nonce():
    old = advprint.CFG.get("fleet_join_nonce")
    try:
        advprint.CFG["fleet_join_nonce"] = ""
        assert "&nonce=" not in advprint.fleet_join_url()
        advprint.CFG["fleet_join_nonce"] = "aabbccdd11223344"
        u = advprint.fleet_join_url()
        assert "&nonce=aabbccdd11223344" in u
    finally:
        advprint.CFG["fleet_join_nonce"] = old or ""


# ============================================================
# 8. the fleet functions keep their v3.5.27 contract
# ============================================================
def test_v3528_carried_fleet_contract_untouched():
    t = adv()
    assert '"fleet_role": "standalone",' in t
    assert '"fleet_keep_local": True,' in t
    assert '"fleet_share_history": True,' in t
    assert 'def fleet_share_paused()' in t
    assert 'def fleet_heartbeat_once()' in t
    assert 'def fleet_sync_tick()' in t
    assert 'def fleet_proxy_history(' in t
    assert "FLEET_HEARTBEAT_SECONDS = 20.0" in t
    assert "FLEET_ROWS_MAX = 5000" in t
    assert '"/fleet/join",  # v3.5.27 THE FLEET' in t
