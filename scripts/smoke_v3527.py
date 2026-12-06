#!/usr/bin/env python3
"""
AdvPrint Pro v3.5.27 release smoke - THE FLEET.

v3.5.27 = the 3.5.26 code + THE FLEET (fleet_role standalone | central
| node; the join page; the node registry; the merged history; the
20 s node heartbeat; with/without own setup) + THE EXTENSION WITHOUT A
LOCAL HUB (the hub-address setting in the extension options).

What this smoke proves ON THE LIVE HUB:
  (1) /health carries the fleet_* surface;
  (2) role = central -> the join URL + the node registry + the
      fleet/remove round-trip;
  (3) /fleet/register + /fleet/heartbeat (token-checked) upsert the
      ingested history (stable ids, statuses converge);
  (4) the center's /jobs + /fleet/history MERGE the fleet rows
      (id F<n>, node_name badge);
  (5) the join page answers 403 without the exact token and 200 with
      it (the copyable join link);
  (6) node mode: the heartbeat client marks the center unreachable
      for a dead address and /jobs?fleet=1 proxies the error;
  (7) "without own setup": fleet_keep_local=false pauses the node's
      own IPP printer surface (404) while connected;
  (8) disconnect returns to standalone;
  (9) the served ONE UI carries the Fleet tab (roles, join link,
      nodes table, switches, fleet history) + the history badge;
 (10) the carried surfaces (extension ZIP v3.5.27, default domain,
      masked fleet_token) are untouched.

Run:  python3 scripts/smoke_v3527.py
"""
import http.client
import io
import json
import os
import socket
import sys
import tempfile
import threading
import time
import zipfile
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.27"
ZIP_ROUTE = "/extension/advprint-pro-extension.zip"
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
    data = tempfile.mkdtemp(prefix="advprint-smoke-3527-")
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


def req(port, method, path, body=None, headers=None, host=None):
    """JSON request -> (status, parsed-or-text)."""
    st, _, _, raw = raw_req(port, method, path, body, headers, host)
    try:
        return st, json.loads(raw.decode("utf-8"))
    except Exception:
        return st, raw.decode("utf-8", "replace")


def raw_req(port, method, path, body=None, headers=None, host=None,
            raw_body=None):
    """Raw request -> (status, headers-dict, content-type, body-bytes)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    hdrs = dict(headers or {})
    hdrs["X-AdvPrint-Token"] = advprint.CFG["token"]
    if host:
        hdrs["Host"] = host
    data = raw_body
    if data is None and body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
    conn.request(method, path, data, hdrs)
    r = conn.getresponse()
    raw = r.read()
    ct = (r.getheader("Content-Type") or "")
    hd = {k.lower(): v for k, v in r.getheaders()}
    conn.close()
    return r.status, hd, ct, raw


def main():
    httpd, port = boot_hub()
    token = advprint.CFG["token"]
    base = "http://127.0.0.1:%d" % port
    try:
        # ---------- (1) the /health fleet surface ----------
        st, h1 = req(port, "GET", "/health")
        check("health answers", st == 200, str(st))
        check("health: fleet_role = standalone",
              h1.get("fleet_role") == "standalone",
              repr(h1.get("fleet_role")))
        check("health: fleet_status.off",
              (h1.get("fleet_status") or {}).get("status") == "off", "")
        check("health: no join URL while standalone",
              h1.get("fleet_join_url") is None, "")
        check("health: fleet_share_paused False",
              h1.get("fleet_share_paused") is False, "")
        check("health: the fleet token is masked in /config",
              token not in str(req(port, "GET", "/config")[1]
                              .get("fleet_token")), "")

        # ---------- (5) the join page ----------
        st, page = raw_req(port, "GET", "/fleet/join?token=WRONG")[:2]
        stx, _, _, page_wrong = raw_req(port, "GET",
                                        "/fleet/join?token=WRONG")
        check("join page 403 without the exact token", stx == 403, str(stx))
        stj, _, _, page_join = raw_req(port, "GET",
                                       "/fleet/join?token=" + token)
        check("join page 200 with the exact token", stj == 200, str(stj))
        check("join page carries the copyable link + steps",
              ("/fleet/join?token=" + token) in page_join.decode("utf-8")
              and b"<textarea" in page_join, "")

        # ---------- (2) role = central ----------
        st, body = req(port, "POST", "/config",
                       body={"fleet_role": "central"})
        check("config: fleet_role central accepted", st == 200, str(st))
        check("config: the response note names the next click",
              "join link" in (body.get("note") or ""), "")
        st, h2 = req(port, "GET", "/health")
        check("health: fleet_role central now",
              h2.get("fleet_role") == "central", "")
        check("health: the join URL is live",
              (h2.get("fleet_join_url") or "").startswith("http://")
              and "/fleet/join?token=" in h2.get("fleet_join_url", ""), "")
        check("health: fleet_nodes counters present",
              h2.get("fleet_nodes") == {"total": 0, "online": 0},
              repr(h2.get("fleet_nodes")))
        st, nodes = req(port, "GET", "/fleet/nodes")
        check("fleet/nodes answers empty", st == 200
              and nodes.get("nodes") == [], repr(nodes)[:80])

        # ---------- (3) register + heartbeat upsert ----------
        nid = "0123abcd0123abcd"
        st, reg = req(port, "POST", "/fleet/register", body={
            "node_id": nid, "name": "Reception-PC",
            "host": "192.168.1.50", "port": 9235, "version": V,
            "printers": ["HP Laser"], "events": []})
        check("fleet/register accepted", st == 200 and reg.get("ok"),
              repr(reg)[:100])
        _zu = ((reg.get("central") or {}).get("ext", {})
               .get("zip_url") or "")
        check("the center describes itself (ext zip_url)",
              _zu.startswith("http://") and _zu.endswith(ZIP_ROUTE),
              repr(reg.get("central"))[:120])
        evs = [
            {"id": 1, "created_at": "2026-12-06T09:00:00", "kind": "a4",
             "title": "invoice", "printer": "HP Laser", "copies": 1,
             "status": "queued", "error": "", "source": "api",
             "origin_ip": "192.168.1.50"},
            {"id": 1, "created_at": "2026-12-06T09:00:04", "kind": "a4",
             "title": "invoice", "printer": "HP Laser", "copies": 1,
             "status": "printed", "error": "", "source": "api",
             "origin_ip": "192.168.1.50"},
            {"id": 2, "created_at": "2026-12-06T09:05:00", "kind": "a4",
             "title": "report", "printer": "HP Laser", "copies": 2,
             "status": "printed", "error": "", "source": "extension",
             "origin_ip": "192.168.1.50"},
        ]
        st, hb = req(port, "POST", "/fleet/heartbeat", body={
            "node_id": nid, "name": "Reception-PC",
            "host": "192.168.1.50", "port": 9235, "version": V,
            "events": evs})
        check("fleet/heartbeat ingests events",
              st == 200 and hb.get("stored") == 3, repr(hb)[:100])
        st, hb2 = req(port, "POST", "/fleet/heartbeat", body={
            "node_id": nid, "name": "Reception-PC",
            "host": "192.168.1.50", "port": 9235, "version": V,
            "events": evs})
        rows = advprint.db_fleet_jobs(50)
        check("the re-push UPSERTS (no duplicates)",
              len(rows) == 2
              and [r["status"] for r in rows
                   if r["job_local_id"] == 1] == ["printed"],
              repr([(r["job_local_id"], r["status"]) for r in rows]))
        st, nodes = req(port, "GET", "/fleet/nodes")
        nm = [n for n in nodes.get("nodes", [])
              if n["name"] == "Reception-PC"]
        check("the node is ONLINE in the registry",
              nm and nm[0]["online"] is True
              and nm[0]["printers"] == ["HP Laser"], repr(nodes)[:120])

        # ---------- (4) the merged history ----------
        st, jobs = req(port, "GET", "/jobs?limit=50")
        fleet_rows = [j for j in jobs.get("jobs", [])
                      if j.get("origin") == "fleet"]
        check("the center's /jobs MERGES fleet rows",
              bool(fleet_rows)
              and all(str(j["id"]).startswith("F") for j in fleet_rows)
              and all(j.get("node_name") == "Reception-PC"
                      for j in fleet_rows), repr(fleet_rows)[:120])
        own = [j for j in jobs.get("jobs", [])
               if j.get("origin") != "fleet"]
        check("own rows keep numeric ids",
              all(str(j["id"]).isdigit() for j in own), "")
        st, fh = req(port, "GET", "/fleet/history?limit=50")
        check("/fleet/history merged + node list",
              st == 200 and any(j.get("origin") == "fleet"
                                for j in fh.get("jobs", []))
              and "Reception-PC" in fh.get("nodes", []), repr(fh)[:120])

        # ---------- (12) fleet/remove ----------
        st, rm = req(port, "POST", "/fleet/remove",
                     body={"node_id": nid})
        check("fleet/remove deletes the node + rows", st == 200
              and rm.get("ok") and advprint.db_fleet_jobs(50) == [],
              repr(rm)[:80])
        # re-register for the node-mode part
        req(port, "POST", "/fleet/register", body={
            "node_id": nid, "name": "Reception-PC",
            "host": "192.168.1.50", "port": 9235, "version": V,
            "printers": ["HP Laser"], "events": evs})

        # ---------- (6) node mode ----------
        st, body = req(port, "POST", "/config", body={
            "fleet_role": "node",
            "fleet_central_url": "http://127.0.0.1:1",
            "fleet_token": "center-token-xyz"})
        check("config: node role + dead center accepted", st == 200, "")
        advprint.fleet_heartbeat_once()
        fst = advprint.fleet_status_public()
        check("the heartbeat client marks a dead center",
              fst["status"] == "error"
              and bool(fst["last_error"]),
              repr(fst)[:120])
        st, pr = req(port, "GET", "/jobs?fleet=1")
        check("/jobs?fleet=1 proxies the error", st == 502
              and "unreachable" in (pr.get("error") or ""), repr(pr)[:100])

        # ---------- (7) without own setup ----------
        st, body = req(port, "POST", "/config",
                       body={"fleet_keep_local": False})
        check("config: fleet_keep_local false accepted", st == 200, "")
        check("the share-pause gate engages",
              advprint.fleet_share_paused() is True
              and advprint.ipp_printer_enabled() is False, "")
        st, e = req(port, "GET", "/ipp/print")
        check("the node's own IPP surface answers 404 while paused",
              st == 404, str(st))
        st, body = req(port, "POST", "/config",
                       body={"fleet_keep_local": True})
        check("own setup restored", advprint.ipp_printer_enabled()
              is True, "")

        # ---------- (8) disconnect ----------
        st, body = req(port, "POST", "/config", body={
            "fleet_role": "standalone", "fleet_central_url": "",
            "fleet_token": ""})
        st, h4 = req(port, "GET", "/health")
        check("disconnect returns to standalone",
              h4.get("fleet_role") == "standalone"
              and h4.get("fleet_central") is None, "")

        # ---------- (9) the ONE UI carries the Fleet tab ----------
        stx, _, _, ui = raw_req(port, "GET", "/ui")
        ui = ui.decode("utf-8", "replace")
        for marker in ('data-tab="fleet"', 'id="p-fleet"',
                       'id="fleetRoles"', 'id="fleetJoinLink"',
                       'id="fleetNodesTbl"', 'id="fleetKeepLocal"',
                       'id="fleetShareHist"', 'id="fleetHistTbl"',
                       "function renderFleet()",
                       "function loadFleetData()",
                       'j.origin === "fleet"', "esc(j.node_name)",
                       'v3.5.27'):
            check("console carries %s" % marker, marker in ui, "")
        check("the Fleet Docs button rides the fleet panel",
              'data-docs="d-lan"' in ui.split('id="p-fleet"')[1][:400], "")

        # ---------- (10) carried surfaces ----------
        stz, hdz, ctz, zb = raw_req(port, "GET", ZIP_ROUTE)
        check("carried: the extension ZIP answers",
              stz == 200 and zb[:2] == b"PK"
              and "zip" in ctz, "%s %s" % (stz, ctz))
        try:
            zf = zipfile.ZipFile(io.BytesIO(zb))
            man = json.loads(zf.read("manifest.json").decode("utf-8"))
            check("carried: the embedded ZIP carries v3.5.27",
                  man.get("version") == V, repr(man.get("version")))
        except zipfile.BadZipFile as ex:
            check("carried: the embedded ZIP carries v3.5.27",
                  False, str(ex))
        st, h5 = req(port, "GET", "/health")
        check("carried: the default domain is advprint.local",
              h5.get("hub_domain_cfg") == "advprint.local",
              repr(h5.get("hub_domain_cfg")))
        st, info = req(port, "GET", "/extension/info")
        check("carried: /extension/info zip_url",
              st == 200 and info.get("zip_url", "").endswith(ZIP_ROUTE),
              "")
    finally:
        try:
            httpd.shutdown()
        except Exception:
            pass

    print("")
    print("SMOKE RESULT: %d ok, %d failed" % (len(OK), len(FAIL)))
    if FAIL:
        for f in FAIL:
            print("  FAILED: " + f)
        return 1
    print("ALL GREEN - v%s THE FLEET verified on the live hub" % V)
    return 0


if __name__ == "__main__":
    sys.exit(main())
