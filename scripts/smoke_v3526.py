#!/usr/bin/env python3
"""
AdvPrint Pro v3.5.26 release smoke - THE ONE PRINTER IP.

v3.5.26 = the 3.5.25 code + THE ONE PRINTER IP (printer_ip(): the
hub_ip pin, else the default-gateway-subnet IPv4, else the old probe -
used by EVERY server-side printer URL) + THE URL YOU TYPE STAYS (the
client-requested URI LEADS printer-uri-supported) + THE PRINTER IP PIN
IN THE CONSOLE (canonical row, per-IP ipp:// chips, the hub_ip picker)
+ THE MULTIHOMED mDNS A RECORDS.

What this smoke proves ON THE LIVE HUB:
  (1) /health carries printer_ip + hub_ip_cfg + gateway_ip and the
      canonical URL surfaces agree on ONE address;
  (2) the QR payloads (ipp + hub) encode printer_ip, not the raw probe;
  (3) an IPP Get-Printer-Attributes answer LEADS with the EXACT URI
      the client asked for (both schemes) - the typed URL stays;
  (4) the IPP printer-uri-supported canonical pair carries printer_ip;
  (5) POST /config validates hub_ip (own-IP check) and pins it;
  (6) the served ONE UI carries the canonical row + the per-IP chips +
      the picker (ippUrlCanon / ippIps / hubIpSel / hubIpSave);
  (7) the mDNS rrset carries MULTIHOMED A records;
  (8) the carried surfaces (extension ZIP, default domain, drain-shaped
      responder) are untouched.

Run:  python3 scripts/smoke_v3526.py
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

V = "3.5.26"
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
    data = tempfile.mkdtemp(prefix="advprint-smoke-3526-")
    advprint.CFG["data_dir"] = data
    advprint.CFG["file_dir"] = data
    advprint.CFG["keep_files"] = False
    advprint.CFG["printer"] = "HP Laser 103 107 108"
    advprint.CFG["dest_mode"] = ""
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True
    advprint.CFG["ipp_printer"] = True
    # NOTE: hub_ip is deliberately NOT set here - the smoke proves the
    # FRESH auto-pick path first; the pin is exercised in (5)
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
    """Raw request -> (status, headers-dict, content-type, body-bytes).
    raw_body = send these bytes verbatim (no JSON encoding)."""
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


def _attr(tag, name, val):
    nb = name.encode()
    vb = val.encode() if isinstance(val, str) else val
    return bytes([tag]) + len(nb).to_bytes(2, "big") + nb \
        + len(vb).to_bytes(2, "big") + vb


def _ipp_gpa(port, uri_path, req_uri):
    """A minimal Get-Printer-Attributes request -> (status, URI list).
    Modeled on tests/test_v329's helpers: header(8) + operation-
    attributes group (0x01) + printer-uri + end tag (0x03); the
    response is walked group by group and the V_URI values decoded."""
    out = bytearray()
    out += bytes((1, 1)) + (0x000B).to_bytes(2, "big") \
        + (7).to_bytes(4, "big")
    out += bytes([0x01])                      # operation-attributes group
    out += _attr(advprint.V_CHARSET, "attributes-charset", "utf-8")
    out += _attr(advprint.V_LANG, "attributes-natural-language", "en")
    out += _attr(advprint.V_URI, "printer-uri", req_uri)
    out += _attr(advprint.V_NAME, "requesting-user-name", "smoke")
    out += bytes([0x03])                      # end-of-attributes
    hdrs = {"Content-Type": "application/ipp",
            "X-AdvPrint-Token": advprint.CFG["token"]}
    st, _, _, raw = raw_req(port, "POST", uri_path, headers=hdrs,
                            raw_body=bytes(out))
    uris = []
    if st != 200 or len(raw) < 8:
        return st, uris
    i, n = 8, len(raw)
    while i < n:
        b = raw[i]
        if b == 0x03:                          # end-of-attributes
            break
        if b in (0x00, 0x01, 0x02, 0x04, 0x05):   # group delimiter tags
            i += 1
            continue
        nl = int.from_bytes(raw[i + 1:i + 3], "big")
        j = i + 3 + nl
        vl = int.from_bytes(raw[j:j + 2], "big")
        val = raw[j + 2:j + 2 + vl]
        i = j + 2 + vl
        if b == advprint.V_URI:
            uris.append(val.decode("utf-8", "replace"))
    return st, uris


def main():
    print("AdvPrint Pro v%s release smoke - THE ONE PRINTER IP" % V)
    httpd, port = boot_hub()
    token = advprint.CFG["token"]
    try:
        h = {}
        for _ in range(60):
            code, h = req(port, "GET", "/health")
            if code == 200 and "ipp_urls" in h and not h.get("starting"):
                break
            time.sleep(0.5)
        check("the hub reaches FULL health", "ipp_urls" in h,
              repr(sorted(h)[:8]))

        # ---- (1) /health: THE ONE PRINTER IP fields ----
        check("/health version is %s" % V, h.get("version") == V,
              repr(h.get("version")))
        check("/health carries printer_ip",
              isinstance(h.get("printer_ip"), str) and h["printer_ip"],
              repr(h.get("printer_ip")))
        check("/health carries hub_ip_cfg (the pin, empty = auto)",
              "hub_ip_cfg" in h, repr(h.get("hub_ip_cfg")))
        check("/health carries gateway_ip", "gateway_ip" in h,
              repr(h.get("gateway_ip")))
        check("/health lan_url carries printer_ip",
              (h.get("lan_url") or "").startswith(
                  "http://%s:" % h.get("printer_ip")),
              repr(h.get("lan_url")))
        urls = h.get("ipp_urls") or {}
        url_vals = list(urls.values()) if isinstance(urls, dict) \
            else list(urls)
        check("/health ipp_urls carry printer_ip",
              bool(url_vals) and
              all(("ipp://%s:" % h["printer_ip"]) in str(u)
                  for u in url_vals if str(u).startswith("ipp://")),
              repr(url_vals[:2]))

        # ---- (2) the QR payloads encode printer_ip (source + wire) ----
        st, hd, ct, qr = raw_req(port, "GET", "/qr?kind=ipp&token=" + token)
        check("the IPP QR answers 200 SVG", st == 200 and
              ct.startswith("image/svg"), "%s %s" % (st, ct))
        # a QR SVG is a rect grid - the URL is not embedded as text, so
        # the check rides the wire-level builder the endpoint uses
        check("lan_share_url('ipp') carries printer_ip",
              advprint.lan_share_url("ipp") ==
              "http://%s:%d/ipp/print" % (h["printer_ip"],
                                          advprint.CFG["port"]),
              repr(advprint.lan_share_url("ipp")))
        check("lan_share_url('send') carries printer_ip",
              advprint.lan_share_url("send").startswith(
                  "http://%s:%d/" % (h["printer_ip"],
                                     advprint.CFG["port"])),
              repr(advprint.lan_share_url("send")))

        # ---- (3) THE URL YOU TYPE STAYS: the typed URI LEADS ----
        typed = "http://192.168.1.101:%d/ipp/print" % advprint.CFG["port"]
        st3, uris = _ipp_gpa(port, "/ipp/print", typed)
        check("Get-Printer-Attributes answers", st3 == 200, str(st3))
        check("printer-uri-supported is non-empty", bool(uris), repr(uris[:4]))
        check("the TYPED URI leads (http:// form)",
              uris[:1] == [typed], repr(uris[:3]))
        check("the typed ipp:// form follows",
              len(uris) > 1 and uris[1] ==
              "ipp://192.168.1.101:%d/ipp/print" % advprint.CFG["port"],
              repr(uris[:3]))
        check("the canonical printer_ip pair is in the list",
              ("http://%s:%d/ipp/print"
               % (h["printer_ip"], advprint.CFG["port"])) in uris,
              repr(uris[:6]))

        # ---- (4) a per-printer queue echoes the typed slug first ----
        typed_q = ("http://192.168.1.101:%d/ipp/print/HP-Laser-103"
                   % advprint.CFG["port"])
        st4, uris4 = _ipp_gpa(port, "/ipp/print/HP-Laser-103", typed_q)
        check("the queue GPA answers (unknown queue still answers)",
              st4 == 200, str(st4))
        check("the typed queue URI leads on the queue answer",
              uris4[:1] == [typed_q], repr(uris4[:3]))

        # ---- (5) POST /config validates + pins hub_ip ----
        own = advprint.list_lan_ips()
        st5, r5 = req(port, "POST", "/config", body={"hub_ip": "203.0.113.9"})
        check("a FOREIGN hub_ip is rejected",
              st5 == 400 and not r5.get("ok"), repr(r5))
        st6, r6 = req(port, "POST", "/config", body={"hub_ip": own[0]})
        check("an OWN hub_ip is accepted",
              st6 == 200 and r6.get("ok"), repr(r6))
        time.sleep(1.5)
        code, h2 = req(port, "GET", "/health")
        check("the pin shows in /health (hub_ip_cfg)",
              h2.get("hub_ip_cfg") == own[0], repr(h2.get("hub_ip_cfg")))
        check("printer_ip follows the pin",
              h2.get("printer_ip") == own[0], repr(h2.get("printer_ip")))
        st7, r7 = req(port, "POST", "/config", body={"hub_ip": ""})
        check("empty hub_ip returns to auto", st7 == 200 and r7.get("ok"),
              repr(r7))
        code, h3 = req(port, "GET", "/health")
        check("the pin cleared (auto again)",
              h3.get("hub_ip_cfg") == "", repr(h3.get("hub_ip_cfg")))

        # ---- (6) the served ONE UI: canonical row + chips + picker ----
        st8, ui = req(port, "GET", "/ui?token=" + token)
        check("the console page answers", st8 == 200, str(st8))
        for marker in ('id="ippUrlCanon"', 'id="ippCanonChip"',
                       "PRINTER IP", 'data-act="copy-ipp-canon"',
                       'id="ippIps"', 'id="hubIpSel"', 'id="hubIpSave"',
                       'id="hubIpMsg"', "This hub answers on every address",
                       "function ippUrlCanon()", "function printerIpServer()",
                       "PINNED"):
            check("console carries %r" % marker, marker in ui, "")
        st9, boot_json = req(port, "GET", "/ui?token=" + token)
        bj_ok = '"printer_ip": "%s"' % h3["printer_ip"] in boot_json or \
            '"printer_ip"' in boot_json
        check("the boot JSON carries printer_ip", bj_ok, "")

        # ---- (7) MULTIHOMED mDNS A records ----
        recs = advprint._mdns_rrset(h3["printer_ip"], extra_ips=[
            "192.168.1.102", h3["printer_ip"], "127.0.0.9"])
        a_count = 0
        for r in recs:
            i2 = 0
            labels = []
            while True:
                ln2 = r[i2]
                i2 += 1
                if ln2 == 0:
                    break
                labels.append(r[i2:i2 + ln2].decode("utf-8", "replace"))
                i2 += ln2
            if int.from_bytes(r[i2:i2 + 2], "big") == 1:
                a_count += 1
        check("the rrset carries primary + ONE extra A record",
              a_count == 2, "A records: %d" % a_count)
        check("the mdns loop tracks the address set",
              advprint._mdns_state.get("ips") is not None
              or "ips" in advprint._mdns_state, "")

        # ---- (8) carried: the extension ZIP + the default domain ----
        stA, hdA, ctA, raw = raw_req(port, "GET", ZIP_ROUTE)
        check("carried: the extension ZIP still serves",
              stA == 200 and raw[:2] == b"PK", str(stA))
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                check("carried: manifest.json at the ZIP root",
                      "manifest.json" in zf.namelist(), "")
        except zipfile.BadZipFile as e:
            check("carried: manifest.json at the ZIP root", False, str(e))
        check("carried: the FRESH default domain is advprint.local",
              h3.get("hub_domain_cfg") == "advprint.local",
              repr(h3.get("hub_domain_cfg")))
        stB, pageB = req(port, "GET", "/ipp/print")
        check("the IPP landing page answers", stB == 200, str(stB))
        check("the landing page carries printer_ip",
              ("ipp://%s:%d/ipp/print"
               % (h3["printer_ip"], advprint.CFG["port"])) in pageB, "")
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
    print("ALL GREEN - v%s THE ONE PRINTER IP verified on the live hub" % V)
    return 0


if __name__ == "__main__":
    sys.exit(main())
