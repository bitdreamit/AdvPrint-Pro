#!/usr/bin/env python3
"""
AdvPrint Pro v3.5.28 release smoke - THE SETUP PANEL + PER-HUB MEMORY +
FLEET PREMIUM & SECURE.

v3.5.28 = the 3.5.27 code + THE SETUP PANEL (the popup's Setup toggle:
This PC hub | Center / other PC + address + token + Connect; the panel
auto-hides on success; the state is remembered) + THE ONE CHOICE PER
HUB (the printer memory keyed by the ACTIVE hub's host:port) + MANAGED
OWN HISTORY PER HUB (advHistoryMem, updated on every job) + FLEET
PREMIUM (fleet_approve / fleet_node_limit / fleet_history_days +
POST /fleet/approve) + FLEET SECURE (fleet_join_nonce +
POST /fleet/rotate-join + the heartbeat rate limit + GET /fleet/audit).

What this smoke proves ON THE LIVE HUB:
  (1) /health carries the premium + secure surface (fleet_approve,
      fleet_node_limit, fleet_history_days, fleet_join_nonce_on,
      fleet_pending);
  (2) the join nonce: rotate -> the old-style link 403s, the fresh
      link with &nonce= opens, switch-off restores the standard join;
  (3) the approval flow: fleet_approve ON -> a new node lands PENDING,
      its history does NOT merge, /fleet/approve makes it live, Deny
      stops the merge again (the decision survives the next beat);
  (4) the node limit: a register beyond the limit is refused 403;
  (5) the heartbeat rate limit: a CHANGED payload within the window is
      refused 429 (+retry_after), an identical retry still ingests;
  (6) GET /fleet/audit lists the fleet events (register/approve/deny);
  (7) /fleet/nodes carries pending + premium + per-node approved/state;
  (8) the served ONE UI carries the premium card (approve switch, node
      limit, retention, rotate button, nonce chip, audit table,
      State column);
  (9) the carried surfaces (extension ZIP v3.5.28, fleet/history
      merge, masked tokens) are untouched.

Run:  python3 scripts/smoke_v3528.py
"""
import base64
import http.client
import json
import os
import re
import socket
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.28"
OK, FAIL = [], []


def check(name, cond, detail=""):
    (OK if cond else FAIL).append(name)
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name,
                           (" - " + detail) if (detail and not cond) else ""))


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def boot_hub():
    port = _free_port()
    data = tempfile.mkdtemp(prefix="advprint-smoke-3528-")
    advprint.CFG["data_dir"] = data
    advprint.CFG["file_dir"] = data
    advprint.CFG["keep_files"] = False
    advprint.CFG["printer"] = "HP Laser 103 107 108"
    advprint.CFG["dest_mode"] = ""
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True
    advprint.CFG["ipp_printer"] = True
    advprint.db_init()
    advprint.RESUME_EVENT.set()
    advprint.start_worker()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def req(port, method, path, body=None, headers=None):
    h = dict(headers or {})
    h.setdefault("X-AdvPrint-Token", advprint.CFG["token"])
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h.setdefault("Content-Type", "application/json")
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.request(method, path, data, h)
    r = c.getresponse()
    raw = r.read()
    c.close()
    try:
        return r.status, json.loads(raw.decode("utf-8"))
    except Exception:
        return r.status, raw


def tokened(port, token):
    return {"X-AdvPrint-Token": token}


def main():
    httpd, port = boot_hub()
    tok = advprint.CFG["token"]
    base = {"X-AdvPrint-Token": tok}
    try:
        print("== AdvPrint Pro v%s smoke ==" % V)

        # (1) the premium + secure /health surface
        code, h = req(port, "GET", "/health", headers=base)
        check("health carries fleet_approve", "fleet_approve" in h)
        check("health carries fleet_node_limit", "fleet_node_limit" in h)
        check("health carries fleet_history_days",
              "fleet_history_days" in h)
        check("health carries fleet_join_nonce_on",
              "fleet_join_nonce_on" in h)
        check("health carries fleet_pending", "fleet_pending" in h)
        check("health fleet defaults are OFF/0",
              h["fleet_approve"] is False and h["fleet_node_limit"] == 0
              and h["fleet_history_days"] == 0
              and h["fleet_join_nonce_on"] is False)

        # central mode for the fleet surface
        code, b = req(port, "POST", "/config",
                      body={"fleet_role": "central"}, headers=base)
        assert b.get("ok"), b

        # (2) the join nonce - rotate kills the old links
        code, b = req(port, "GET",
                      "/fleet/join?token=" + tok)
        check("standard join opens before rotate", code == 200)
        code, b = req(port, "POST", "/fleet/rotate-join", body={},
                      headers=base)
        check("rotate-join answers", code == 200 and b.get("ok"))
        nonce = b.get("nonce") or ""
        check("rotate answers a fresh nonce", bool(nonce))
        check("join_url carries the nonce",
              "nonce=" in (b.get("join_url") or ""))
        code, b = req(port, "GET", "/fleet/join?token=" + tok)
        check("old-style link is DEAD after rotate", code == 403)
        code, b = req(port, "GET", "/fleet/join?token=" + tok
                      + "&nonce=" + nonce)
        check("fresh link with nonce opens", code == 200)
        code, b = req(port, "GET", "/fleet/join?token=" + tok
                      + "&nonce=" + "0" * 24)
        check("wrong nonce is DEAD", code == 403)
        code, b = req(port, "POST", "/config",
                      body={"fleet_join_nonce": ""}, headers=base)
        code, b = req(port, "GET", "/fleet/join?token=" + tok)
        check("switch-off restores the standard join", code == 200)

        # (3) the approval flow
        code, b = req(port, "POST", "/config", body={"fleet_approve": True},
                      headers=base)
        assert b.get("ok")
        nid = "feedfacefeedface"
        evs = [{"id": 1, "created_at": "2026-12-06T12:00:00", "kind": "a4",
                "title": "smoke-doc", "printer": "HP Laser", "copies": 1,
                "status": "printed", "error": "", "source": "api",
                "origin_ip": "192.168.1.90"}]
        code, b = req(port, "POST", "/fleet/register", body={
            "node_id": nid, "name": "Smoke-PC", "host": "192.168.1.90",
            "port": 9235, "version": V, "printers": ["HP Laser"],
            "events": []})
        check("PENDING join answers approved=false",
              code == 200 and b.get("approved") is False)
        beat = {"node_id": nid, "name": "Smoke-PC",
                "host": "192.168.1.90", "port": 9235, "version": V,
                "events": evs}
        code, b = req(port, "POST", "/fleet/heartbeat", body=beat)
        check("pending beat stores NOTHING + explains",
              code == 200 and b.get("stored") == 0
              and "awaiting approval" in (b.get("note") or ""))
        code, b = req(port, "POST", "/fleet/approve",
                      body={"node_id": nid, "approve": True}, headers=base)
        check("approve answers ok", code == 200 and b.get("ok"))
        code, b = req(port, "POST", "/fleet/heartbeat", body=beat)
        check("approved beat stores the rows", b.get("stored") == 1)
        code, b = req(port, "POST", "/fleet/approve",
                      body={"node_id": nid, "approve": False}, headers=base)
        check("deny answers ok", code == 200 and b.get("approved") is False)
        code, b = req(port, "POST", "/fleet/heartbeat", body=beat)
        check("denied beat stores NOTHING again",
              code == 200 and b.get("stored") == 0)
        code, b = req(port, "GET", "/fleet/nodes", headers=base)
        node = [n for n in b.get("nodes", [])
                if n.get("node_id") == nid]
        check("registry shows the pending state",
              node and node[0].get("state") == "pending")
        check("/fleet/nodes carries pending + premium",
              "pending" in b and isinstance(b.get("premium"), dict))

        # (4) the node limit (approval OFF - the limit counts APPROVED
        # nodes, so the pending state above must not interfere)
        req(port, "POST", "/config", body={"fleet_approve": False},
            headers=base)
        pre = advprint.db_fleet_approved_count()
        req(port, "POST", "/config",
            body={"fleet_node_limit": pre + 1}, headers=base)
        code, b = req(port, "POST", "/fleet/register", body={
            "node_id": "cafe1234cafe1234", "name": "Limit-PC",
            "host": "192.168.1.91", "port": 9235, "version": V,
            "events": []})
        check("the first node still joins", code == 200)
        code, b = req(port, "POST", "/fleet/register", body={
            "node_id": "beef5678beef5678", "name": "Over-PC",
            "host": "192.168.1.92", "port": 9235, "version": V,
            "events": []})
        check("a node beyond the limit is refused 403",
              code == 403 and "node limit" in (b.get("error") or ""))
        req(port, "POST", "/config", body={"fleet_node_limit": 0},
            headers=base)

        # (5) the heartbeat rate limit
        beat2 = dict(beat, events=[dict(evs[0], id=2, title="smoke-2")])
        code, b = req(port, "POST", "/fleet/heartbeat", body=beat2)
        check("changed payload inside the window -> 429",
              code == 429 and "rate limited" in (b.get("error") or ""))
        check("429 carries retry_after", b.get("retry_after", 0) >= 1)
        code, b = req(port, "POST", "/fleet/heartbeat", body=beat)
        check("identical retry still ingests (idempotent)",
              code == 200 and b.get("ok"))

        # (6) the fleet audit trail
        code, b = req(port, "GET", "/fleet/audit?limit=100", headers=base)
        evnames = {e.get("event") for e in b.get("events", [])}
        check("audit lists the fleet events",
              code == 200 and "fleet.register" in evnames
              and "fleet.approve" in evnames and "fleet.deny" in evnames)

        # (7) health premium mirrors the flipped switches
        advprint.build_health_snapshot()
        code, h = req(port, "GET", "/health", headers=base)
        check("health premium follows the center",
              h["fleet_pending"] >= 1)

        # (8) the served ONE UI carries the premium card
        code, ui = req(port, "GET", "/ui", headers=base)
        ui = ui.decode("utf-8", "replace") if isinstance(ui, bytes) \
            else str(ui)
        for marker in ('id="fleetApprove"', 'id="fleetLimitSel"',
                       'id="fleetKeepSel"', 'id="fleetRotateBtn"',
                       'id="fleetNonceChip"', 'id="fleetAuditTbl"',
                       "<th>State</th>", "Premium controls"):
            check("console carries %s" % marker, marker in ui)

        # (9) the carried surfaces
        code, b = req(port, "GET", "/health", headers=base)
        ext = b.get("extension") or {}
        check("extension served + fresh",
              ext.get("served") is True and ext.get("version") == V
              and ext.get("stale") is False)
        code, z = req(port, "GET",
                      "/extension/advprint-pro-extension.zip")
        check("extension ZIP serves 200 + v%s" % V, code == 200)
        if code == 200:
            zf = __import__("zipfile").ZipFile(
                __import__("io").BytesIO(z))
            man = json.loads(zf.read("manifest.json").decode())
            check("served extension is v%s" % V,
                  man.get("version") == V)
        code, b = req(port, "GET", "/fleet/history?limit=50", headers=base)
        check("fleet history merges the node rows",
              code == 200 and b.get("ok")
              and any(j.get("node_id") == nid
                      for j in b.get("jobs", [])))
        code, b = req(port, "GET", "/config", headers=base)
        check("the join nonce stays masked in /config",
              nonce not in (b.get("fleet_join_nonce") or ""))

        # cleanup
        req(port, "POST", "/fleet/remove", body={"node_id": nid},
            headers=base)
        req(port, "POST", "/fleet/remove",
            body={"node_id": "cafe1234cafe1234"}, headers=base)
        req(port, "POST", "/config", body={"fleet_role": "standalone"},
            headers=base)
    finally:
        httpd.shutdown()

    print("")
    print("== %d passed, %d failed ==" % (len(OK), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print("   FAILED: " + f)
        return 1
    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
