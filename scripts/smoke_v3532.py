#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - v3.5.32 RELEASE SMOKE (stdlib only, no hub
# installed, no printer needed).
#
#   python3 scripts/smoke_v3532.py
#
# PART A boots the REAL engine in a subprocess with an
# ISOLATED data dir and verifies the loopback surfaces.
# PART B imports the same engine in-process (the way the
# pytest suite does), fakes a REMOTE visitor the way a real
# other-PC browser arrives, and verifies the /connect OPTION
# A page end-to-end. Exits 0 when every check passes.
# ============================================================
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def get(url, token=None):
    h = {"X-AdvPrint-Token": token} if token else {}
    r = urllib.request.Request(url, headers=h)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(r, timeout=8) as resp:
            return resp.getcode(), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def check(name, ok, detail=""):
    print("  [%s] %-46s %s" % ("OK" if ok else "!!", name, detail))
    return ok


def part_a():
    """Subprocess boot: the loopback surfaces of the REAL engine."""
    print("  -- part A: real engine, isolated data dir --")
    data = tempfile.mkdtemp(prefix="advprint-smoke-3532-")
    port = free_port()
    env = dict(os.environ)
    env.update(ADVPRINT_DATA=data, ADVPRINT_PORT=str(port),
               ADVPRINT_HOST="127.0.0.1", HOME=data)
    proc = subprocess.Popen([sys.executable, ENGINE, "serve"], env=env,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    base = "http://127.0.0.1:%d" % port
    ok = True
    token = fp = None
    health = None
    try:
        for _ in range(60):
            try:
                code, raw = get(base + "/health")
                if code == 200:
                    health = json.loads(raw.decode("utf-8", "replace"))
                    break
            except Exception:
                pass
            time.sleep(0.25)
        ok &= check("hub boots, /health answers", bool(health))
        ok &= check("version is 3.5.32",
                    bool(health) and health.get("version") == "3.5.32",
                    (health or {}).get("version"))
        cfg = json.load(open(os.path.join(data, "config.json")))
        token = cfg["token"]
        fp = hashlib.sha256(token.encode()).hexdigest()[:8]
        ok &= check("/health carries token_fp",
                    bool(health) and health.get("token_fp") == fp,
                    (health or {}).get("token_fp"))
        ok &= check("/health names the config file",
                    bool(health)
                    and health.get("config_file", "").endswith("config.json"))
        code, raw = get(base + "/api/local-token")
        d = json.loads(raw.decode("utf-8", "replace"))
        ok &= check("GET /api/local-token 200 + token + fp",
                    code == 200 and d.get("token") == token
                    and d.get("token_fp") == fp)
        ok &= check("local-token names the dashboard link",
                    "/dashboard?token=" in (d.get("dashboard") or ""))
        # v3.5.32: THE LAN PEERS REST is back - full roundtrip
        code, raw = get(base + "/api/peers", token=token)
        ok &= check("GET /api/peers 200", code == 200)
        req = urllib.request.Request(
            base + "/api/peers",
            data=json.dumps({"url": "http://192.168.1.77:9235",
                             "name": "SmokeLab"}).encode(),
            headers={"X-AdvPrint-Token": token,
                     "Content-Type": "application/json"}, method="POST")
        with urllib.request.build_opener(urllib.request.ProxyHandler(
                {})).open(req, timeout=8) as resp:
            d2 = json.loads(resp.read().decode("utf-8", "replace"))
        ok &= check("POST /api/peers adds the peer",
                    d2.get("ok") is True and any(
                        p.get("url") == "http://192.168.1.77:9235"
                        for p in d2.get("peers") or []))
        req = urllib.request.Request(
            base + "/api/peers/remove",
            data=json.dumps({"url": "http://192.168.1.77:9235"}).encode(),
            headers={"X-AdvPrint-Token": token,
                     "Content-Type": "application/json"}, method="POST")
        with urllib.request.build_opener(urllib.request.ProxyHandler(
                {})).open(req, timeout=8) as resp:
            d3 = json.loads(resp.read().decode("utf-8", "replace"))
        ok &= check("POST /api/peers/remove drops the peer",
                    d3.get("ok") is True and d3.get("removed") == 1)
        code, raw = get(base + "/stats", token="wrong-token-123")
        text = raw.decode("utf-8", "replace")
        fp_wrong = hashlib.sha256(b"wrong-token-123").hexdigest()[:8]
        ok &= check("401 hint: sent fp vs hub fp",
                    code == 401 and fp_wrong in text and fp in text)
        out = subprocess.run([sys.executable, ENGINE, "doctor"], env=env,
                             capture_output=True, text=True,
                             timeout=120).stdout
        ok &= check("doctor: fingerprint row",
                    "Token fingerprint (v3.5.31)" in out)
        ok &= check("doctor: one-config scan row",
                    "Other config.json copies on this PC" in out)
        out = subprocess.run([sys.executable, ENGINE, "token"], env=env,
                             capture_output=True, text=True,
                             timeout=60).stdout
        ok &= check("CLI token prints the fingerprint",
                    "Token fingerprint:" in out and fp in out)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except Exception:
            proc.kill()
        shutil.rmtree(data, ignore_errors=True)
    return ok


def part_b():
    """In-process hub with a faked REMOTE visitor: /connect OPTION A."""
    print("  -- part B: /connect OPTION A (remote visitor) --")
    sys.path.insert(0, os.path.join(ROOT, "tool", "unix", "hub"))
    import advprint
    data = tempfile.mkdtemp(prefix="advprint-smoke-3532-b-")
    port = free_port()
    advprint.CFG["data_dir"] = data
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.db_init()
    token = advprint.CFG["token"]
    ok = True
    real_loopback = advprint.Handler._is_loopback
    try:
        from http.server import ThreadingHTTPServer
        httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
        httpd.daemon_threads = True
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % port

        # LAN sharing must be ON for the invite page (any visitor)
        advprint.CFG["share_lan"] = True

        # loopback visitor -> the self-invite explainer (by design)
        code, raw = get(base + "/connect?t=%s&n=Lab" % token)
        page = raw.decode("utf-8", "replace")
        ok &= check("loopback invite gets the self-explainer",
                    code == 200 and "ON the hub PC" in page)

        # a REMOTE visitor (another PC's browser) -> OPTION A first
        advprint.Handler._is_loopback = lambda self: False
        try:
            code, raw = get(base + "/connect?t=%s&n=Lab" % token)
            page = raw.decode("utf-8", "replace")
        finally:
            advprint.Handler._is_loopback = real_loopback
            advprint.CFG["share_lan"] = False
        ok &= check("remote invite serves the connect page", code == 200)
        ok &= check("page leads with OPTION A - SIMPLE CONNECT",
                    "OPTION A - SIMPLE CONNECT" in page)
        ok &= check("page carries the copy-token button",
                    'id="copyTok"' in page and 'id="optATok"' in page)
        ok &= check("page embeds the real token for the copy button",
                    token in page)
        ok &= check("Option B (peer-hub install) still documented",
                    "Option B - full hub install" in page)
        httpd.shutdown()
    finally:
        advprint.Handler._is_loopback = real_loopback
        shutil.rmtree(data, ignore_errors=True)
    return ok


def main():
    print("== AdvPrint Pro v3.5.32 release smoke ==")
    ok = part_a()
    ok &= part_b()
    print("\n  %s" % ("ALL SMOKE CHECKS PASSED" if ok else
                      "SMOKE FAILED - fix the [!!] rows above"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
