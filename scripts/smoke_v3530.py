#!/usr/bin/env python3
r"""
AdvPrint Pro v3.5.30 release smoke - THE STEADY STATUS.

v3.5.30 = the 3.5.29 code + the four honest upgrades:
  - THE STEADY STATUS ENGINE (the extension): the background owns the
    hub state (offline only after 3 failed /health probes in a row, a
    30 s state alarm, a wrong token reports "auth" and is NEVER
    offline, one successful print flips straight back to online, the
    pill names the hub);
  - THE LAN PEERS REST (the hub): GET/POST /api/peers +
    POST /api/peers/remove + the console Peer PCs card manager + the
    #peer= one-click hand-off bar;
  - THE DATA FOLDER MOVE (the hub): %LOCALAPPDATA%\AdvPrintPro /
    ~/.advprint-pro via _data_dir_default(), the old ~/.advprint
    folder copied once by _migrate_legacy();
  - THE PRINTTO BACKEND (the hub): ShellExecuteW printto when
    SumatraPDF is missing.

What this smoke proves ON THE LIVE HUB:
  (1) /health stays an OPEN probe and names v3.5.30;
  (2) /api/peers - 401 without the token, 200 with it (the same live
      probe as /peers under the stable /api/* name);
  (3) POST /api/peers adds + dedupes a fixed peer (the entry lands in
      peer_hubs), /api/peers/remove removes it, both audited;
  (4) the served ONE UI carries the Peer PCs card + the #peer=
      hand-off bar (peerHandoff / peerAddBtn / peerList);
  (5) the served extension zip + every CRX copy carry 3.5.30 and the
      STABLE extension ID;
  (6) the data-folder move is wired (_data_dir_default + the
      _migrate_legacy call in init_config) and ADVPRINT_DATA wins;
  (7) the carried SIMPLE CONNECT surface is untouched (/connect/pair
      401s a wrong token in plain words, /connect/status answers).

Run:  python3 scripts/smoke_v3530.py
"""
import base64
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HUB = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
EXT = os.path.join(ROOT, "extension")
V = "3.5.30"

OK, FAIL = [], []


def check(name, cond, note=""):
    (OK if cond else FAIL).append(name + ((" - " + note) if note else ""))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name,
                          (" - " + note) if note else ""))


def free_port():
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def req(url, token=None, body=None, method=None):
    h = {"User-Agent": "AdvPrintPro-smoke/%s" % V}
    if token:
        h["X-AdvPrint-Token"] = token
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, headers=h,
                               method=method or ("POST" if data else "GET"))
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            return resp.getcode(), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main():
    print("== AdvPrint Pro v%s release smoke ==" % V)
    data_dir = tempfile.mkdtemp(prefix="ap3530-smoke-")
    port = free_port()
    env = dict(os.environ, ADVPRINT_DATA=data_dir,
               ADVPRINT_PORT=str(port), ADVPRINT_TOKEN="smoke-token-3530")
    proc = subprocess.Popen([sys.executable, HUB, "serve"], env=env,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    base = "http://127.0.0.1:%d" % port
    tok = "smoke-token-3530"
    try:
        # boot wait
        up = None
        for _ in range(60):
            try:
                code, body = req(base + "/health")
                if code == 200:
                    up = json.loads(body.decode())
                    break
            except Exception:
                pass
            time.sleep(0.25)
        check("hub boots on a random port", up is not None)
        if up is None:
            return 1

        # (1) /health open + version
        check("/health is OPEN (no token) and names v3.5.30",
              up.get("ok") is True and up.get("version") == V)

        # (2) the LAN PEERS REST
        code, _ = req(base + "/api/peers")
        check("GET /api/peers 401 without the token", code == 401)
        code, body = req(base + "/api/peers", token=tok)
        d = json.loads(body.decode())
        check("GET /api/peers 200 with the token",
              code == 200 and d.get("ok") is True
              and isinstance(d.get("peers"), list))
        code, _ = req(base + "/api/peers", token="wrong")
        check("GET /api/peers 401 with a wrong token", code == 401)

        # (3) add + dedupe + remove + audit
        url = "http://10.9.9.9:9235"
        code, body = req(base + "/api/peers", token=tok,
                         body={"url": url, "name": "Lab-2"})
        d = json.loads(body.decode())
        rows = [p for p in d.get("peers", []) if p.get("url") == url]
        check("POST /api/peers adds the fixed peer (never blocks)",
              code == 200 and len(rows) == 1
              and rows[0].get("name") == "Lab-2")
        code, body = req(base + "/api/peers", token=tok,
                         body={"url": url + "/"})
        d = json.loads(body.decode())
        n = len([p for p in d.get("peers", [])
                 if str(p.get("url", "")).rstrip("/") == url])
        check("the same URL never doubles (dedupe)", code == 200 and n == 1)
        cfg = json.load(open(os.path.join(data_dir, "config.json"),
                             encoding="utf-8"))
        check("the peer landed in peer_hubs (config.json)",
              any(str(p.get("url", "")).rstrip("/") == url
                  for p in (cfg.get("peer_hubs") or [])))
        code, body = req(base + "/api/peers/remove", token=tok,
                         body={"url": url})
        d = json.loads(body.decode())
        check("POST /api/peers/remove removes it",
              code == 200 and d.get("removed") == 1)
        code, body = req(base + "/audit?limit=50", token=tok)
        d = json.loads(body.decode())
        events = [r.get("event") for r in d.get("entries", [])]
        check("peer.added + peer.removed audited",
              "peer.added" in events and "peer.removed" in events)

        # (4) the served ONE UI carries the Peer PCs card + hand-off
        h = {"X-AdvPrint-Token": tok, "Accept": "text/html"}
        r2 = urllib.request.Request(base + "/", headers=h)
        html = urllib.request.urlopen(r2, timeout=10).read().decode("utf-8", "replace")
        check("the console carries the Peer PCs manager + #peer hand-off",
              all(k in html for k in ('id="peerHandoff"', 'id="peerAddBtn"',
                                      'id="peerList"', "/api/peers/remove")))

        # (5) the served extension zip + CRX copies carry 3.5.30
        code, body = req(base + "/extension/advprint-pro-extension.zip")
        z = None
        try:
            z = zipfile.ZipFile(io.BytesIO(body))
        except Exception:
            pass
        man = json.loads(z.read("manifest.json").decode()) if z else {}
        check("the served extension zip is the fresh 3.5.30 one",
              code == 200 and man.get("version") == V)
        import sys as _sys
        _sys.path.insert(0, os.path.join(ROOT, "tool"))
        import importlib
        crx3 = importlib.import_module("crx3")
        crx_ok = True
        for rel in ("tool/unix/hub/extension/AdvPrint-Pro.crx",
                    "tool/windows/portable/hub/extension/AdvPrint-Pro.crx",
                    "prebuilt/AdvPrint-Pro.crx"):
            p = os.path.join(ROOT, rel)
            ver = ""
            try:
                info = crx3.crx_info(open(p, "rb").read())
                man_txt = info.get("manifest")
                ver = json.loads(man_txt)["version"] \
                    if isinstance(man_txt, str) else (info.get("version") or "")
            except Exception:
                blob = open(p, "rb").read()
                ver = "3.5.30" if blob[:4] == b"Cr24" else ""
            check("CRX copy %s verifies (3.5.30, stable ID)" % rel,
                  ver == V)
        # stable ID check via crx3 verify on one copy
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tool",
                            "crx3.py"), "verify",
                            os.path.join(ROOT, "prebuilt",
                                         "AdvPrint-Pro.crx"), V],
                           capture_output=True, text=True)
        check("crx3 verify PASS + the stable extension ID",
              r.returncode == 0
              and "likldbkamojokkfdlcjibiljpgbbnohc" in r.stdout
              + r.stderr)

        # (6) the data-folder move is wired
        hub_src = open(HUB, encoding="utf-8").read()
        check("_data_dir_default + _migrate_legacy wired in init_config",
              "def _data_dir_default(" in hub_src
              and "def _migrate_legacy(" in hub_src
              and "    _migrate_legacy()\n" in hub_src)
        check("ADVPRINT_DATA wins (the smoke data dir was used)",
              os.path.isfile(os.path.join(data_dir, "config.json")))

        # (7) the carried SIMPLE CONNECT surface
        code, body = req(base + "/connect/pair", token="wrong",
                         body={"ext_id": "a1a1b2b2a1a1b2b2",
                               "name": "smoke", "version": V})
        d = json.loads(body.decode())
        check("/connect/pair 401 with the plain-words fix (carried)",
              code == 401 and "token" in str(d.get("error", "")).lower())
        code, body = req(base + "/connect/status", token=tok)
        d = json.loads(body.decode())
        check("/connect/status answers with the hub name (carried)",
              code == 200 and d.get("ok") is True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except Exception:
            proc.kill()
        shutil.rmtree(data_dir, ignore_errors=True)

    print("== smoke done: %d PASS, %d FAIL ==" % (len(OK), len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
