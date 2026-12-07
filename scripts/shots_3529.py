#!/usr/bin/env python3
"""AdvPrint Pro v3.5.29 - the release screenshots (THE SIMPLE CONNECT).

Boots a live hub, pairs a Chrome extension through the REAL
/connect/pair endpoint, registers a PENDING PC through the REAL
fleet flow, then drives the actual UI in headless Chromium:

  1. popup-simple-connect.png   - the popup's SIMPLE CONNECT card
                                  (the mode radio picked itself from
                                  the typed center-PC address)
  2. hub-connections-card.png   - Console > Fleet > Connections:
                                  the hub SHOWS THE LIST (the paired
                                  extension ONLINE + a PENDING PC
                                  with its Approve button)
  3. popup-connected-center.png - the green pill naming the center
                                  hub (Connected - hub v3.5.29 on
                                  windows (center hub))
  4. options-own-view.png       - the extension's OWN options view
                                  (my printer + my history on the
                                  center hub - nothing else)

Output: /home/z/my-project/download/ (the 4 PNGs).
"""
import json
import os
import sys
import tempfile
import threading
import time
import socket
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

import advprint  # noqa: E402

OUT = "/home/z/my-project/download"
EXT = os.path.join(ROOT, "extension")
V = "3.5.29"


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def boot_hub():
    port = _free_port()
    data = tempfile.mkdtemp(prefix="advprint-shots-3529-")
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
    import http.client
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


# the chrome.* mock injected before the extension scripts run
CHROME_MOCK = """
window.__shot = %s;
const STORE = Object.assign({
  token: "smoke-token-1",
  hubUrl: %s,
  hubMode: %s,
  centerUrl: %s,
  centerToken: %s,
  advSetupOpen: %s,
  advPrinterMem: {},
  advHistoryMem: {},
  enabled: true, queue: true
}, window.__shot.store || {});
window.chrome = {
  runtime: {
    id: "likldbkamojokkfdlcjibiljpgbbnohc",
    getManifest: () => ({ version: "3.5.29" }),
    openOptionsPage: () => {},
    sendMessage: (msg, cb) => {
      const P = window.__shot.reply || {};
      const key = msg && msg.type;
      const r = (key in P) ? P[key]
        : (key === "getCfg" ? { ok: true, cfg: STORE }
            : key === "hubPrinters"
              ? { ok: true, printers: ["HP Laser 103 107 108",
                                       "Microsoft Print to PDF"] }
              : { ok: false, error: "not mocked: " + key });
      if (cb) { setTimeout(() => cb(r), 10); return; }
      return Promise.resolve(r);
    }
  },
  storage: {
    onChanged: { addListener: () => {} },
    local: {
      get: async (d) => {
        const out = {};
        if (d && typeof d === "object" && !Array.isArray(d)) {
          for (const k of Object.keys(d)) out[k] = (k in STORE) ? STORE[k] : d[k];
        } else if (Array.isArray(d)) {
          for (const k of d) out[k] = STORE[k];
        } else if (typeof d === "string") out[d] = STORE[d];
        else out.advSetupOpen = STORE.advSetupOpen;
        return out;
      },
      set: async (o) => { Object.assign(STORE, o); },
      remove: async (k) => { (Array.isArray(k) ? k : [k])
        .forEach((x) => delete STORE[x]); }
    }
  }
};
window.fetch = async (url, opts) => {
  const u = String(url);
  const F = window.__shot.fetch || {};
  for (const k of Object.keys(F)) {
    if (u.indexOf(k) !== -1) {
      return { ok: true, status: 200, json: async () => F[k] };
    }
  }
  return { ok: false, status: 404, json: async () => ({}) };
};
"""

POPUP_PAGE_TMPL = None  # built from the real popup.html + the mock


def shoot(page, url, out, selector=None, pad=8, wait=900):
    page.goto(url)
    page.wait_for_timeout(wait)
    if selector:
        el = page.query_selector(selector)
        if el:
            el.screenshot(path=out)
            return
    page.screenshot(path=out, full_page=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    from playwright.sync_api import sync_playwright

    httpd, port = boot_hub()
    tok = advprint.CFG["token"]
    hub_url = "http://127.0.0.1:%d" % port
    ext_id = "likldbkamojokkfdlcjibiljpgbbnohc"

    # the REAL pairing flow: two extensions pair, one PC joins PENDING
    code, b = req(port, "POST", "/connect/pair", headers=base_headers(tok),
                  body={"ext_id": ext_id, "name": "Chrome extension",
                        "version": V})
    assert code == 200 and b["ok"], b
    code, b = req(port, "POST", "/connect/pair", headers=base_headers(tok),
                  body={"ext_id": ("a" * 8) + "b2b2c3c3",
                        "name": "Reception PC", "version": V})
    assert code == 200 and b["ok"], b
    req(port, "POST", "/config", headers=base_headers(tok),
        body={"fleet_approve": True, "fleet_role": "central",
              "fleet_node_name": "Center Hub"})
    code, b = req(port, "POST", "/fleet/register", headers=base_headers(tok),
                  body={"node_id": "0f11e22d0f11e22d", "name": "Billing-PC",
                        "host": "192.168.1.61", "port": 9235,
                        "version": V, "printers": ["Canon MF445dw"]})
    assert code == 200 and b.get("approved") is False, b

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        pg = browser.new_page(viewport={"width": 420, "height": 760},
                              device_scale_factor=2)

        # ---- shot 1+3: the REAL popup.html with the chrome.* mock
        #      injected INTO the same document (the honest rendering of
        #      the real UI - no iframe realm problems)
        def popup_shot(out, store, reply, fill_addr=None, wait=1400):
            mock = CHROME_MOCK % (
                json.dumps({"store": store, "reply": reply}),
                json.dumps(store.get("_hubUrl", "http://127.0.0.1:9235")),
                json.dumps(store.get("_hubMode", "auto")),
                json.dumps(store.get("_centerUrl", "")),
                json.dumps(store.get("_centerToken", "")),
                json.dumps(store.get("advSetupOpen", "0")))
            ph = open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
            ph = ph.replace('<script src="i18n.js"></script>',
                            "<script>" + mock + "</script>"
                            '<script src="i18n.js"></script>')
            tmp = os.path.join(EXT, "_shot_popup.html")
            open(tmp, "w", encoding="utf-8").write(ph)
            pg.goto("file://" + tmp)
            pg.wait_for_timeout(wait)
            if fill_addr:
                inp = pg.query_selector("#hubUrlInp")
                if inp:
                    inp.fill(fill_addr)
                    inp.dispatch_event("input")
                    pg.wait_for_timeout(400)
            el = pg.query_selector("body")
            if el:
                el.screenshot(path=out)
            else:
                pg.screenshot(path=out)
            os.remove(tmp)

        # shot 1: the SIMPLE CONNECT card, the address typed, the radio
        # picked itself -> Center / other PC
        popup_shot(os.path.join(OUT, "AdvPrint-Pro-v3.5.29-popup-simple-connect.png"),
                   {"_hubUrl": "", "_hubMode": "auto", "_centerUrl": "",
                    "_centerToken": "", "advSetupOpen": "1"},
                   {"hubStatus": {"ok": False, "reason": "offline",
                                  "error": "hub offline"}},
                   fill_addr="192.168.1.102:9235", wait=1500)

        # shot 3: connected through the center hub - green pill
        popup_shot(os.path.join(OUT, "AdvPrint-Pro-v3.5.29-popup-connected-center.png"),
                   {"_hubUrl": "http://192.168.1.102:9235",
                    "_hubMode": "center",
                    "_centerUrl": "http://192.168.1.102:9235",
                    "_centerToken": "center-token-1",
                    "advSetupOpen": "0"},
                   {"hubStatus": {
                       "ok": True, "version": V, "os": "windows",
                       "lan_used": False, "active_url":
                       "http://192.168.1.102:9235",
                       "active_is_center": True, "hub_mode": "center",
                       "self_ok": True, "self_share_lan": False,
                       "share_lan": False, "pending": 0,
                       "paused": False,
                       "default_token_warning": False},
                    "hubJobs": {"ok": True,
                                "jobs": [{"id": 41, "title":
                                          "lab-report-1183.pdf",
                                          "printer":
                                          "HP Laser 103 107 108",
                                          "status": "printed",
                                          "created_at":
                                          "2026-12-07T09:14:00"}]},
                    "retryInfo": {"ok": True, "count": 0}})

        # ---- shot 2: the hub console Fleet tab Connections card
        cpg = browser.new_page(viewport={"width": 1180, "height": 900},
                               device_scale_factor=2)
        cpg.goto(hub_url + "/?token=" + tok + "&view=self")
        cpg.wait_for_timeout(1600)
        cpg.click('[data-tab="fleet"]')
        cpg.wait_for_timeout(1600)
        card = cpg.query_selector("#fleetConnectCard")
        if card:
            cpg.wait_for_timeout(800)
            card.screenshot(path=os.path.join(
                OUT, "AdvPrint-Pro-v3.5.29-hub-connections-card.png"))
        else:
            cpg.screenshot(path=os.path.join(
                OUT, "AdvPrint-Pro-v3.5.29-hub-connections-card.png"))

        # ---- shot 4: the extension's OWN options view (center mode)
        mock = CHROME_MOCK % (
            json.dumps({
                "store": {"_hubUrl": "http://192.168.1.102:9235",
                          "hubUrl": "http://192.168.1.102:9235",
                          "token": "center-token-1"},
                "reply": {"hubPrinters": {
                              "ok": True,
                              "printers": ["HP Laser 103 107 108",
                                           "Microsoft Print to PDF"]},
                          "activeHub": {"ok": True,
                                        "key": "192.168.1.102:9235",
                                        "isCenter": True,
                                        "url": "http://192.168.1.102:9235"},
                          "extHistory": {"ok": True, "hub":
                                         "192.168.1.102:9235",
                                         "jobs": [
                                             {"ts": 1791736440000,
                                              "title": "lab-report-1183.pdf",
                                              "printer":
                                              "HP Laser 103 107 108",
                                              "status": "ok"},
                                             {"ts": 1791732840000,
                                              "title": "invoice-2026-114.pdf",
                                              "printer": "",
                                              "status": "ok"}]},
                          "historyClear": {"ok": True}},
                "fetch": {"/health": {"ok": True},
                          "/connect/status": {
                              "ok": True, "hub_name": "Center Hub",
                              "hub_version": V,
                              "hub_url": "http://192.168.1.102:9235",
                              "role": "standalone",
                              "default_printer": "HP Laser 103 107 108",
                              "printers_count": 2}}}),
            '"http://192.168.1.102:9235"',
            '"auto"', '""', '""', '"0"')
        tmp = os.path.join(EXT, "_shot_options.html")
        oh = open(os.path.join(EXT, "options.html"), encoding="utf-8").read()
        oh = oh.replace("<script src=\"options.js\"></script>",
                        "<script>" + mock + "</script>"
                        "<script src=\"options.js\"></script>")
        open(tmp, "w", encoding="utf-8").write(oh)
        opg = browser.new_page(viewport={"width": 560, "height": 900},
                               device_scale_factor=2)
        opg.goto("file://" + tmp)
        opg.wait_for_timeout(1500)
        win = opg.query_selector(".win")
        if win:
            win.screenshot(path=os.path.join(
                OUT, "AdvPrint-Pro-v3.5.29-options-own-view.png"))
        else:
            opg.screenshot(path=os.path.join(
                OUT, "AdvPrint-Pro-v3.5.29-options-own-view.png"))
        os.remove(tmp)

        browser.close()
    httpd.shutdown()
    for f in sorted(os.listdir(OUT)):
        if "3.5.29" in f:
            print("  %10d  %s" % (os.path.getsize(os.path.join(OUT, f)), f))
    print("shots done")
    return 0


def base_headers(tok):
    return {"X-AdvPrint-Token": tok}


if __name__ == "__main__":
    sys.exit(main())
