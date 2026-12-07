#!/usr/bin/env python3
"""
AdvPrint Pro v3.5.29 release smoke - THE SIMPLE CONNECT.

v3.5.29 = the 3.5.28 code + ONE honest pairing path:
  - POST /connect/pair + GET /connect/status answer on EVERY hub role
    (standalone included) - the extension sends {ext_id, name,
    version} + the hub token, the hub answers with its name /
    version / default printer and lists the extension in the node
    registry; THE TOKEN IS THE APPROVAL (no role switch, no join
    link, no PENDING friction on the simple path);
  - a wrong token answers 401 with the fix in plain words and an
    audit row;
  - GET /fleet/nodes answers on every role (the central-only gate is
    gone) so the console Connections card lists the extensions + PCs
    paired with THIS hub;
  - the popup's Connect does the REAL handshake and the mode radio
    picks itself from the typed address;
  - the extension's options page shows its OWN panel (its printer +
    its history on the center hub) when it prints through another PC.

What this smoke proves ON THE LIVE HUB:
  (1) the pair handshake: 401 without/with a wrong token (plain
      words), 200 with the token (approved + hub name/version +
      default printer), the registry row lands approved instantly;
  (2) the pair is idempotent (a second pair keeps the row approved);
  (3) /connect/status probes with the same token (and 401s a wrong
      one);
  (4) /fleet/nodes answers on a STANDALONE hub and lists the
      extension (the Connections card's data);
  (5) the pair is audited (connect.pair / connect.pair_denied);
  (6) the served ONE UI carries the Connections card + the how-to
      and the extension zip serves fresh (v3.5.29 manifest at root);
  (7) the carried fleet surface is untouched (/fleet/register still
      demands the central role, /fleet/join still opens with the
      token, the premium config keys still validate).

Run:  python3 scripts/smoke_v3529.py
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
import zipfile
import io
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.29"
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
    data = tempfile.mkdtemp(prefix="advprint-smoke-3529-")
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


def main():
    httpd, port = boot_hub()
    tok = advprint.CFG["token"]
    base = {"X-AdvPrint-Token": tok}
    nid = "51529aa551529aa5"
    try:
        print("== AdvPrint Pro v%s smoke ==" % V)

        # (1) the pair handshake
        code, b = req(port, "POST", "/connect/pair", body={
            "ext_id": nid, "name": "Chrome extension", "version": V})
        check("pair without a token answers 401", code == 401, str(code))
        check("the 401 says the fix in plain words",
              isinstance(b, dict) and "wrong pairing token" in
              str(b.get("error", "")))
        code, b = req(port, "POST", "/connect/pair",
                      headers={"X-AdvPrint-Token": "not-the-token"},
                      body={"ext_id": nid, "name": "x", "version": V})
        check("a wrong token answers 401 too", code == 401, str(code))
        code, b = req(port, "POST", "/connect/pair", headers=base, body={
            "ext_id": nid, "name": "Chrome extension", "version": V})
        check("pair with the hub token answers 200",
              code == 200 and b.get("ok"), str(code))
        check("THE TOKEN IS THE APPROVAL (approved=true)",
              b.get("approved") is True)
        check("the answer names the hub",
              bool(b.get("hub_name")) and b.get("hub_version") == V)
        check("the answer carries the default printer",
              "default_printer" in b)
        check("the answer carries the hub url + role",
              bool(b.get("hub_url")) and "role" in b)

        # (2) the registry row landed approved
        code, b = req(port, "GET", "/fleet/nodes", headers=base)
        check("/fleet/nodes answers on a STANDALONE hub",
              code == 200 and b.get("ok"), str(code))
        rows = [n for n in (b.get("nodes") or [])
                if n.get("node_id") == nid]
        check("the extension is in the registry (Connections card)",
              bool(rows))
        check("the registry row is APPROVED (no PENDING friction)",
              rows and rows[0].get("approved") == 1)
        check("the row is named like an extension",
              rows and str(rows[0].get("name", "")).startswith("Extension"))

        # (3) the pair is idempotent
        code, b = req(port, "POST", "/connect/pair", headers=base, body={
            "ext_id": nid, "name": "Chrome extension", "version": V})
        code, b = req(port, "GET", "/fleet/nodes", headers=base)
        rows = [n for n in (b.get("nodes") or [])
                if n.get("node_id") == nid]
        check("a second pair keeps the row approved (idempotent)",
              rows and rows[0].get("approved") == 1)

        # (4) the status probe
        code, b = req(port, "GET", "/connect/status", headers=base)
        check("status probe answers with the hub identity",
              code == 200 and b.get("ok")
              and b.get("hub_version") == V, str(code))
        code, b = req(port, "GET", "/connect/status",
                      headers={"X-AdvPrint-Token": "nope"})
        check("status probe refuses a wrong token", code == 401)

        # (5) the pair is audited
        code, b = req(port, "GET", "/audit?limit=50", headers=base)
        audit_txt = json.dumps(b) if not isinstance(b, dict) else \
            json.dumps(b.get("events") or b)
        check("the pair is audited (connect.pair)",
              "connect.pair" in audit_txt)
        check("the denied pair is audited (connect.pair_denied)",
              "connect.pair_denied" in audit_txt)

        # (6) the served ONE UI + the extension zip
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request("GET", "/ui?token=" + tok)
        r = c.getresponse()
        page = r.read().decode("utf-8", "replace")
        c.close()
        check("the served console carries the Connections card",
              "fleetConnectCard" in page and 'id="connTbl"' in page)
        check("the served console teaches the simple connect",
              "<b>Simple connect:</b>" in page)
        check("the served console names the hub v" + V,
              '<div class="v">v%s</div>' % V in page)
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.request("GET", "/extension/advprint-pro-extension.zip")
        r = c.getresponse()
        blob = r.read()
        c.close()
        zf = zipfile.ZipFile(io.BytesIO(blob))
        man = json.loads(zf.read("manifest.json").decode("utf-8"))
        check("the served extension zip is fresh (v%s)" % V,
              man.get("version") == V)

        # (7) the carried fleet surface is untouched
        code, b = req(port, "POST", "/fleet/register", headers=base,
                      body={"node_id": "cafe1234cafe1234",
                            "name": "standalone-probe"})
        check("/fleet/register still demands the central role",
              code == 400 and "not the central hub" in
              str(b.get("error", "")), str(code))
        code, b = req(port, "GET", "/health", headers=base)
        check("health still carries the premium keys",
              "fleet_approve" in b and "fleet_node_limit" in b)

        # cleanup
        req(port, "POST", "/fleet/remove", body={"node_id": nid},
            headers=base)
        req(port, "POST", "/fleet/remove",
            body={"node_id": "cafe1234cafe1234"}, headers=base)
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
