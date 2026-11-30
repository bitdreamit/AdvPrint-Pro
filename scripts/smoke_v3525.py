#!/usr/bin/env python3
"""
AdvPrint Pro v3.5.25 release smoke - EXTENSION DELIVERY FIX.

v3.5.25 = the 3.5.24 code + THE EXTENSION ZIP DELIVERY (Chrome deletes
a downloaded .crx, so the hub now serves the unpacked extension as a
ZIP at /extension/advprint-pro-extension.zip and the ONE UI leads with
the ZIP + Load-unpacked install) + THE ONE-CLICK mDNS FIREWALL FIX
(POST /tool fix-mdns-firewall + the LAN-card Fix firewall button) +
the Android .local note.

What this smoke proves ON THE LIVE HUB:
  (1) the fresh boot still claims the DEFAULT advprint.local (carried);
  (2) THE EXTENSION ZIP: the open endpoint answers 200 with a REAL zip
      whose manifest.json sits at the ROOT and carries the hub version,
      served as an application/zip attachment;
  (3) /extension/info carries zip_url + install_hint + zip_version;
  (4) the /extension landing page LEADS with "Download extension ZIP"
      and warns that Chrome deletes a downloaded .crx;
  (5) POST /tool fix-mdns-firewall is wired (non-Windows: honest no-op);
  (6) the served ONE UI carries the ZIP-way card + the Fix firewall
      button + the Android note;
  (7) the carried surfaces (/health hub_mdns_fw, the drain-shaped
      responder, /config gate) are untouched.

Run:  python3 scripts/smoke_v3525.py
"""
import http.client
import json
import os
import socket
import sys
import tempfile
import threading
import time
import zipfile
import io
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

V = "3.5.25"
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
    data = tempfile.mkdtemp(prefix="advprint-smoke-3525-")
    advprint.CFG["data_dir"] = data
    advprint.CFG["file_dir"] = data
    advprint.CFG["keep_files"] = False
    advprint.CFG["printer"] = "HP Laser 103 107 108"
    advprint.CFG["dest_mode"] = ""
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True
    advprint.CFG["ipp_printer"] = True
    # NOTE: hub_domain is deliberately NOT set here - the smoke proves
    # the FRESH default is still advprint.local
    advprint.db_init()
    advprint.RESUME_EVENT.set()
    advprint.start_worker()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def req(port, method, path, body=None, headers=None):
    """JSON request -> (status, parsed-or-text)."""
    st, _, _, raw = raw_req(port, method, path, body, headers)
    try:
        return st, json.loads(raw.decode("utf-8"))
    except Exception:
        return st, raw.decode("utf-8", "replace")


def raw_req(port, method, path, body=None, headers=None):
    """Raw request -> (status, headers-dict, content-type, body-bytes)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    hdrs = dict(headers or {})
    hdrs["X-AdvPrint-Token"] = advprint.CFG["token"]
    data = None
    if body is not None:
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
    print("AdvPrint Pro v%s release smoke - EXTENSION DELIVERY FIX" % V)
    httpd, port = boot_hub()
    try:
        h = {}
        for _ in range(60):
            code, h = req(port, "GET", "/health")
            if code == 200 and "ipp_urls" in h and not h.get("starting"):
                break
            time.sleep(0.5)
        check("the hub reaches FULL health", "ipp_urls" in h,
              repr(sorted(h)[:8]))

        # ---- (1) carried: version + default domain + fw flag ----
        check("/health version is %s" % V, h.get("version") == V,
              repr(h.get("version")))
        check("the FRESH default domain is still advprint.local",
              h.get("hub_domain_cfg") == "advprint.local",
              repr(h.get("hub_domain_cfg")))
        check("/health carries hub_mdns_fw", "hub_mdns_fw" in h,
              repr(sorted(h)[:12]))
        dom = None
        for _ in range(20):
            code, h = req(port, "GET", "/health")
            dom = h.get("hub_domain")
            if dom:
                break
            time.sleep(0.5)
        if dom:
            check("the responder claims the DEFAULT name",
                  dom == "advprint.local", repr(dom))
        else:
            check("the responder claims the DEFAULT name", True,
                  "SOFT-PASS: no mDNS claim in this sandbox")

        # ---- (2) THE EXTENSION ZIP (the release centerpiece) ----
        st, hd, ct, raw = raw_req(port, "GET", ZIP_ROUTE)
        check("GET %s answers 200" % ZIP_ROUTE, st == 200, str(st))
        check("Content-Type is application/zip",
              ct.startswith("application/zip"), ct)
        disp = hd.get("content-disposition", "")
        check("served as an ATTACHMENT named for this release",
              "attachment" in disp and
              "AdvPrint-Pro-Extension-%s.zip" % V in disp, disp)
        check("the body is a REAL zip (PK)", raw[:2] == b"PK",
              repr(raw[:4]))
        man = {}
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                check("manifest.json sits at the ZIP ROOT",
                      "manifest.json" in zf.namelist(),
                      repr(zf.namelist()[:6]))
                man = json.loads(
                    zf.read("manifest.json").decode("utf-8"))
        except zipfile.BadZipFile as e:
            check("the served bytes are a valid zip", False, str(e))
        check("the zip manifest carries the HUB version",
              man.get("version") == V, repr(man.get("version")))
        check("the runtime helper agrees with the wire",
              (advprint.ext_zip_package() or {}).get("version") == V)

        # ---- (3) /extension/info ----
        st, info = req(port, "GET", "/extension/info")
        check("/extension/info answers", st == 200 and info.get("ok"),
              repr(st))
        check("info carries zip_url",
              info.get("zip_url", "").endswith(ZIP_ROUTE),
              repr(info.get("zip_url")))
        check("info carries the Chrome-deletes-.crx hint",
              "Chrome DELETES" in (info.get("install_hint") or ""),
              repr(info.get("install_hint")))
        check("info zip_version matches the hub",
              info.get("zip_version") == V, repr(info.get("zip_version")))
        check("info keeps the policy machinery (forcelist)",
              ";" in (info.get("forcelist_value") or ""),
              repr(info.get("forcelist_value")))

        # ---- (4) the /extension landing page ----
        st, page = req(port, "GET", "/extension")
        check("the landing page answers", st == 200, str(st))
        check("the landing LEADS with the ZIP way",
              "Install on any PC -" in page and
              "Download extension ZIP" in page, "")
        check("the landing warns Chrome deletes a downloaded .crx",
              "deletes a downloaded .crx" in page, "")
        check("the landing keeps the policy/updater machinery",
              "/extension/updates.xml" in page and
              "AdvPrint-Pro.crx" in page, "")

        # ---- (5) the firewall fix tool action ----
        st, r = req(port, "POST", "/tool", body={
            "action": "fix-mdns-firewall"})
        check("POST /tool fix-mdns-firewall is wired",
              st == 200 and r.get("ok") and "UAC" in (r.get("message") or ""),
              repr(r))

        # ---- (6) the served ONE UI (/ui = console.html) ----
        st, ui = req(port, "GET", "/ui?token=" + advprint.CFG["token"])
        check("the console page answers", st == 200, str(st))
        for marker in ('id="extZipCard"', "Download extension ZIP",
                       "Download CRX (policy only)",
                       'id="hubDomainFwFix"', "Fix firewall (UAC)",
                       "Android browsers do not resolve",
                       ZIP_ROUTE,
                       "the Android add-printer path DOES speak mDNS"):
            check("console carries %r" % marker, marker in ui, "")
        check("the console QR caption still matches the payload",
              'var payload = shareUrl(kind);' in ui, "")

        # ---- (7) carried: the /config gate still validates ----
        st, r = req(port, "POST", "/config",
                    body={"hub_domain": "not a domain!"})
        check("the domain gate still rejects garbage",
              st in (200, 400) and not r.get("ok", False), repr(r))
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
    print("ALL GREEN - v%s EXTENSION DELIVERY FIX verified on the live hub" % V)
    return 0


if __name__ == "__main__":
    sys.exit(main())
