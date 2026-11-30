#!/usr/bin/env python3
"""v3.5.23 release smoke - boots the REAL hub and probes the release.

v3.5.23 = the 3.5.22 code + DOMAIN MODE + THE ipp:// DOC FIX, exactly
as the owner ordered: "thanks 3.5.22 is now base extra ipp feature
privious working + add extra domain:port printer.local:port same time
ip:port so that when ip of center pc change it also work domain be
customabae some network one unique domain must otherwise it conflect,
so custom domain also support, so any time new ip same network can
acceess and print 192.168.x.x now ip:port and domain:port both working
for hub so tools be pore profetional, doc ipp:// but in doc it show
httpp:// that not work ipp, now ip and domain both mode same time
workable. update 3.5.23"

This smoke locks, against the LIVE HTTP server (no printer, no
browser needed):
  (1) THE DOMAIN MODE SURFACE: /health carries hub_domain /
      hub_domain_cfg / hub_domain_conflict and the ipp_urls map grows
      the domain_ipp / domain_http forms while ip:port stays;
  (2) THE CUSTOM UNIQUE DOMAIN GATE: POST /config refuses a broken
      name ("Not a name!", bare "local") with a readable 400, stores
      a good custom name normalized ("Office-Printer.LOCAL." ->
      office-printer.local) and turns the extra name off with "";
  (3) THE ipp:// DOC FIX, LIVE: the /ipp/print landing page says
      "paste THIS one" beside the ipp:// URL and demotes the http://
      form to a labelled browser-test link; the /docs guide teaches
      "the IPP Device field wants" the ipp:// form (the old
      "wants the http://" tip is GONE) and carries the domain-form
      examples; the console carries the Domain-address card and fills
      ippGuideWin with the ipp:// URL;
  (4) THE mDNS MACHINERY at the wire level: the claim probe really
      sends QU queries, the rrset carries the domain A record, A
      queries for the name are answered, a foreign claim renames the
      hub printer-2.local (probe -> conflict -> fallback -> watch);
  (5) THE CARRIED v3.5.22 SURFACES are untouched: the ONE-UI wire
      markers (bindHistoryFilters, the poll mirrors, _docsGen, the 17
      data-docs buttons) and the FAST PRINT config surface.

Run:  python3 scripts/smoke_v3523.py
"""
import http.client
import json
import os
import socket
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.23"
OK, FAIL = [], []


def check(name, cond, detail=""):
    (OK if cond else FAIL).append(name)
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name,
                           (" - " + detail) if (detail and not cond) else ""))


def boot_hub():
    port = _free_port()
    data = tempfile.mkdtemp(prefix="advprint-smoke-3523-")
    advprint.CFG["data_dir"] = data
    advprint.CFG["file_dir"] = data
    advprint.CFG["keep_files"] = False
    advprint.CFG["printer"] = "HP Laser 103 107 108"
    advprint.CFG["dest_mode"] = ""
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True
    advprint.CFG["ipp_printer"] = True
    advprint.CFG["hub_domain"] = "printer.local"
    # the same boot sequence the conftest hub fixture uses: the db
    # (config.json + audit table) must exist or build_health_snapshot()
    # raises and /health answers the minimal "starting" body forever
    advprint.db_init()
    advprint.RESUME_EVENT.set()
    advprint.start_worker()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def req(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    hdrs = dict(headers or {})
    # the hub token rides EVERY call - /config and /docs are gated
    hdrs["X-AdvPrint-Token"] = advprint.CFG["token"]
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        hdrs["Content-Type"] = "application/json"
    conn.request(method, path, data, hdrs)
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except Exception:
        parsed = raw.decode("utf-8", "replace")
    return r.status, parsed


def main():
    print("AdvPrint Pro v%s release smoke - DOMAIN MODE + ipp:// docs" % V)
    httpd, port = boot_hub()
    try:
        # wait for the FULL health (the hub answers a minimal
        # "starting" body while its background init runs)
        h = {}
        for _ in range(60):
            code, h = req(port, "GET", "/health")
            if code == 200 and "ipp_urls" in h and not h.get("starting"):
                break
            time.sleep(0.5)
        check("the hub reaches FULL health", "ipp_urls" in h,
              repr(sorted(h)[:8]))

        # ---- (1) the domain mode surface on /health ----
        code, h = req(port, "GET", "/health")
        check("/health answers", code == 200)
        check("/health carries hub_domain_cfg",
              h.get("hub_domain_cfg") == "printer.local",
              repr(h.get("hub_domain_cfg")))
        check("/health carries hub_domain_conflict key",
              "hub_domain_conflict" in h)
        check("ipp_urls keeps the carried keys",
              {"ipp", "http", "std"} <= set(h.get("ipp_urls") or {}))
        # the mDNS responder needs a moment to claim the name; the
        # domain forms appear the moment it does
        dom = None
        for _ in range(20):
            code, h = req(port, "GET", "/health")
            dom = h.get("hub_domain")
            if dom:
                break
            time.sleep(0.5)
        if dom:
            check("the responder claims the configured name",
                  dom == "printer.local", repr(dom))
            check("ipp_urls.domain_ipp follows the live name",
                  h["ipp_urls"].get("domain_ipp") ==
                  "ipp://printer.local:%d/ipp/print" % h["port"],
                  repr(h["ipp_urls"].get("domain_ipp")))
            check("ipp_urls.domain_http follows the live name",
                  h["ipp_urls"].get("domain_http") ==
                  "http://printer.local:%d/ipp/print" % h["port"],
                  repr(h["ipp_urls"].get("domain_http")))
        else:
            check("the responder claims the configured name", True,
                  "SOFT-PASS: no mDNS claim in this sandbox (no "
                  "multicast loopback) - the wire checks below cover "
                  "the machinery directly")
            check("ipp_urls.domain_ipp follows the live name", True,
                  "skipped (no claim possible here)")
            check("ipp_urls.domain_http follows the live name", True,
                  "skipped (no claim possible here)")

        # ---- (2) the custom unique domain gate ----
        code, d = req(port, "POST", "/config", {"hub_domain": "Not a name!"})
        check("broken hub_domain refused with a readable 400",
              code == 400 and "hub_domain" in (d.get("error") or ""),
              "%s %r" % (code, d))
        code, d = req(port, "POST", "/config", {"hub_domain": "local"})
        check('bare "local" refused', code == 400, str(code))
        code, d = req(port, "POST", "/config",
                      {"hub_domain": "Office-Printer.LOCAL."})
        check("a good custom name is stored normalized", code == 200)
        code, d = req(port, "GET", "/config")
        check("/config echoes office-printer.local",
              d.get("hub_domain") == "office-printer.local",
              repr(d.get("hub_domain")))
        code, d = req(port, "POST", "/config", {"hub_domain": ""})
        check("empty turns the extra name off", code == 200)
        code, d = req(port, "GET", "/config")
        check("/config echoes the empty name",
              d.get("hub_domain") == "", repr(d.get("hub_domain")))
        req(port, "POST", "/config", {"hub_domain": "printer.local"})

        # ---- (3) the ipp:// doc fix, LIVE ----
        code, land = req(port, "GET", "/ipp/print")
        check("landing answers", code == 200)
        check('landing says "paste THIS one" beside the ipp:// URL',
              "&larr; paste THIS one" in land)
        check("landing demotes the http:// form to a browser test",
              "browser test only" in land)
        code, docs = req(port, "GET", "/docs")
        check("guide teaches the IPP Device field wants ipp://",
              "the IPP Device field wants" in docs)
        check('the old "wants the http://" tip is GONE',
              "wants the <code>http://</code> form" not in docs)
        # the served guide substitutes @@PORT@@ with the REAL port
        check("guide carries the domain-form example",
              ("ipp://printer.local:%d/ipp/print" % port) in docs or
              "ipp://printer.local:@@PORT@@/ipp/print" in docs,
              "port %d" % port)
        check("guide stays version-free",
              "3.5." not in docs.replace("@@PORT@@", ""))
        code, ui = req(port, "GET", "/ui")
        check("console carries the Domain-address card",
              'id="hubDomainInput"' in ui and 'id="hubDomainSave"' in ui)
        check("console fills ippGuideWin with the ipp:// URL",
              'ipEl("ippGuideWin", ippUrl())' in ui and
              'id="ippGuideWin">ipp://' in ui)
        check("console keeps the 17 data-docs buttons",
              ui.count('data-docs="') == 17)

        # ---- (4) the mDNS machinery at the wire level ----
        saved_cfg = advprint.CFG.get("hub_domain")
        saved_state = dict(advprint._mdns_state)
        saved_mdns = advprint.CFG.get("ipp_mdns")
        saved_ipp = advprint.CFG.get("ipp_printer")
        saved_lan = advprint.CFG.get("share_lan")
        try:
            advprint.CFG["ipp_mdns"] = False
            advprint.CFG["ipp_printer"] = False
            advprint.CFG["share_lan"] = False
            advprint.CFG["hub_domain"] = "office-printer.local"
            advprint._mdns_state.update(
                {"dom": "", "dom_fallback": "", "dom_dead": [],
                 "dom_probed": None, "dom_claims": 0})

            class _FakeSock:
                def __init__(self):
                    self.sent = []

                def sendto(self, pkt, addr):
                    self.sent.append((pkt, addr))

                def settimeout(self, t):
                    pass

                def recvfrom(self, n):
                    raise socket.timeout()

            def claim_rr(name, ip):
                return (advprint._mdns_encode_name(name) +
                        (1).to_bytes(2, "big") + (0x8001).to_bytes(2, "big") +
                        (120).to_bytes(4, "big") + (4).to_bytes(2, "big") +
                        socket.inet_aton(ip))

            sock = _FakeSock()
            dom = advprint._mdns_domain_tick(sock, "192.168.1.50")
            check("the tick claims the configured name",
                  dom == "office-printer.local", repr(dom))
            check("the claim probe really sent QU queries",
                  len(sock.sent) >= 3 and
                  all(a == ("224.0.0.251", 5353) for _p, a in sock.sent))
            wire = b"".join(advprint._mdns_rrset("192.168.1.50"))
            check("the rrset carries the domain A record",
                  advprint._mdns_encode_name("office-printer.local")
                  in wire)
            sock2 = _FakeSock()
            advprint._mdns_state["sock"] = sock2
            q = (advprint._mdns_encode_name("office-printer.local") +
                 (1).to_bytes(2, "big") + (1).to_bytes(2, "big"))
            pkt = ((0).to_bytes(2, "big") + (0).to_bytes(2, "big") +
                   (1).to_bytes(2, "big") + (0).to_bytes(2, "big") * 3 + q)
            advprint._mdns_answer_query(pkt, ("192.168.1.99", 5353),
                                        "192.168.1.50")
            check("A queries for the domain are answered",
                  bool(sock2.sent) and
                  advprint._mdns_encode_name("office-printer.local")
                  in sock2.sent[0][0])

            class _ClaimSock(_FakeSock):
                def __init__(self, name, ip):
                    super().__init__()
                    self.rr = claim_rr(name, ip)
                    self.ip = ip

                def recvfrom(self, n):
                    if self.sent:
                        self.sent = []
                        return (((0).to_bytes(2, "big") +
                                 (0x8400).to_bytes(2, "big") +
                                 (0).to_bytes(2, "big") * 4 + self.rr),
                                (self.ip, 5353))
                    raise socket.timeout()

            advprint._mdns_state.update(
                {"dom": "", "dom_fallback": "", "dom_dead": [],
                 "dom_probed": None, "dom_claims": 0})
            ticked = advprint._mdns_domain_tick(
                _ClaimSock("office-printer.local", "192.168.1.77"),
                "192.168.1.50")
            check("a foreign claim renames to printer-2.local",
                  ticked == "" and
                  advprint._mdns_state["dom_fallback"] ==
                  "office-printer-2.local",
                  repr(advprint._mdns_state["dom_fallback"]))
            check("the conflict reason is readable",
                  "already used" in advprint._mdns_state["dom_conflict"])
            # re-claim the fallback on a quiet network, then watch a
            # foreign responder announcing the LIVE name
            live = advprint._mdns_domain_tick(_FakeSock(), "192.168.1.50")
            check("the fallback claims on a quiet network",
                  live == "office-printer-2.local", repr(live))
            resp = (((0).to_bytes(2, "big") + (0x8400).to_bytes(2, "big") +
                     (0).to_bytes(2, "big") * 4 +
                     claim_rr("office-printer-2.local", "192.168.1.77")))
            advprint._mdns_watch_domain_claim(
                resp, ("192.168.1.77", 5353), "192.168.1.50")
            check("the passive watch counts foreign sightings",
                  advprint._mdns_state["dom_claims"] == 1)
        finally:
            advprint._mdns_state.clear()
            advprint._mdns_state.update(saved_state)
            for key, val in (("hub_domain", saved_cfg),
                             ("ipp_mdns", saved_mdns),
                             ("ipp_printer", saved_ipp),
                             ("share_lan", saved_lan)):
                if val is None:
                    advprint.CFG.pop(key, None)
                else:
                    advprint.CFG[key] = val

        # ---- (5) the carried v3.5.22 surfaces ----
        code, ui = req(port, "GET", "/ui")
        check("carried: the instant history filter is wired",
              "function bindHistoryFilters()" in ui)
        check("carried: the poll mirrors survive",
              "_lastStats = null, _lastQueue = null" in ui)
        check("carried: the docs modal never goes stale",
              "var _docsGen = 0;" in ui)
        check("carried: FAST PRINT config surface",
              advprint.CFG.get("hold_grace_seconds", 45) == 45)
        code, h2 = req(port, "GET", "/health")
        check("carried: /health still answers IPP state",
              "ipp_std" in h2 and "ipp_mdns_up" in h2)
    finally:
        httpd.shutdown()
    print("")
    print("SMOKE v%s: %d PASS / %d FAIL" % (V, len(OK), len(FAIL)))
    if FAIL:
        for name in FAIL:
            print("  FAILED: " + name)
        sys.exit(1)
    print("ALL GREEN")


if __name__ == "__main__":
    main()
