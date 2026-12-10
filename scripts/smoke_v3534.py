#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - v3.5.34 RELEASE SMOKE (stdlib only, no hub
# installed, no printer needed).
#
#   python3 scripts/smoke_v3534.py
#
# PART A boots the REAL engine in a subprocess with an
# ISOLATED data dir and verifies the loopback surfaces AND
# - THE LAN FIX - the LAN listener: /health, /send?token=
#   and /ui?token= answered through the machine's NON-
#   loopback address, exactly the way another phone / PC
#   on the network calls them (plus: no token = 401, wrong
#   token = 401). PART A2 seeds an OLD-STYLE config
#   (share_lan false, no marker) and verifies the one-time
#   migration flips LAN sharing ON. PART B imports the same
#   engine in-process (the way the pytest suite does), fakes
#   a REMOTE visitor the way a real other-PC browser arrives,
#   and verifies the /connect OPTION A page + /ui end-to-end.
# Exits 0 when every check passes.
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


def lan_ip():
    """This machine's NON-loopback IPv4 (no traffic is sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return None
    finally:
        s.close()


def get(url, token=None, accept_html=True):
    h = {}
    if token:
        h["X-AdvPrint-Token"] = token
    if accept_html:
        h["Accept"] = "text/html,application/xhtml+xml,*/*;q=0.8"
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


def wait_health(base, tries=80):
    for _ in range(tries):
        try:
            code, raw = get(base + "/health", accept_html=False)
            if code == 200:
                return json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            pass
        time.sleep(0.25)
    return None


def boot(data, port):
    env = dict(os.environ)
    env.update(ADVPRINT_DATA=data, ADVPRINT_PORT=str(port), HOME=data)
    env.pop("ADVPRINT_HOST", None)
    env.pop("ADVPRINT_TOKEN", None)
    return subprocess.Popen([sys.executable, ENGINE, "serve"], env=env,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)


def part_a():
    """Subprocess boot: loopback surfaces + THE LAN LISTENER."""
    print("  -- part A: real engine, isolated data dir --")
    data = tempfile.mkdtemp(prefix="advprint-smoke-3533-")
    port = free_port()
    proc = boot(data, port)
    base = "http://127.0.0.1:%d" % port
    ok = True
    token = fp = None
    health = None
    rip = lan_ip()
    try:
        health = wait_health(base)
        ok &= check("hub boots, /health answers", bool(health))
        ok &= check("version is 3.5.34",
                    bool(health) and health.get("version") == "3.5.34",
                    (health or {}).get("version"))
        cfg = json.load(open(os.path.join(data, "config.json")))
        token = cfg["token"]
        fp = hashlib.sha256(token.encode()).hexdigest()[:8]
        ok &= check("factory config: share_lan is TRUE",
                    cfg.get("share_lan") is True,
                    str(cfg.get("share_lan")))
        ok &= check("/health carries token_fp",
                    bool(health) and health.get("token_fp") == fp,
                    (health or {}).get("token_fp"))
        ok &= check("/health names the config file",
                    bool(health)
                    and health.get("config_file", "").endswith("config.json"))

        # ---------------- THE LAN FIX, proven the way the owner calls it
        print("  -- part A/l: the LAN listener (another phone / PC view) --")
        ok &= check("this machine has a non-loopback IPv4", bool(rip), rip)
        if rip:
            lanbase = "http://%s:%d" % (rip, port)
            code, raw = get(lanbase + "/health", accept_html=False)
            ok &= check("LAN address /health answers 200", code == 200,
                        "http code %s" % code)
            code, raw = get(lanbase + "/send?token=" + token)
            page = raw.decode("utf-8", "replace")
            ok &= check("LAN /send?token= serves the send portal",
                        code == 200 and "Send a PDF to print" in page,
                        "http code %s" % code)
            code, raw = get(lanbase + "/ui?token=" + token)
            page = raw.decode("utf-8", "replace")
            ok &= check("LAN /ui?token= serves the console",
                        code == 200 and ("<html" in page.lower()),
                        "http code %s" % code)
            code, raw = get(lanbase + "/send", accept_html=False)
            ok &= check("LAN /send WITHOUT token -> 401",
                        code == 401, "http code %s" % code)
            code, raw = get(lanbase + "/ui?token=wrong-token", accept_html=False)
            ok &= check("LAN /ui wrong token -> 401",
                        code == 401, "http code %s" % code)

        code, raw = get(base + "/api/local-token", accept_html=False)
        d = json.loads(raw.decode("utf-8", "replace"))
        ok &= check("GET /api/local-token 200 + token + fp",
                    code == 200 and d.get("token") == token
                    and d.get("token_fp") == fp)
        ok &= check("local-token names the dashboard link",
                    "/dashboard?token=" in (d.get("dashboard") or ""))
        # v3.5.34 carries the LAN PEERS REST - full roundtrip
        code, raw = get(base + "/api/peers", token=token, accept_html=False)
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
        code, raw = get(base + "/stats", token="wrong-token-123",
                        accept_html=False)
        text = raw.decode("utf-8", "replace")
        fp_wrong = hashlib.sha256(b"wrong-token-123").hexdigest()[:8]
        ok &= check("401 hint: sent fp vs hub fp",
                    code == 401 and fp_wrong in text and fp in text)
        out = subprocess.run([sys.executable, ENGINE, "doctor"], env=dict(
            os.environ, ADVPRINT_DATA=data, ADVPRINT_PORT=str(port),
            HOME=data),
            capture_output=True, text=True, timeout=120).stdout
        ok &= check("doctor: fingerprint row",
                    "Token fingerprint" in out)
        ok &= check("doctor: one-config scan row",
                    "Other config.json copies on this PC" in out)
        ok &= check("doctor: LAN sharing row",
                    "LAN sharing" in out, "")
        out = subprocess.run([sys.executable, ENGINE, "token"], env=dict(
            os.environ, ADVPRINT_DATA=data, ADVPRINT_PORT=str(port),
            HOME=data),
            capture_output=True, text=True, timeout=60).stdout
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


def part_a2():
    """Old-config migration: share_lan false + no marker -> ON once."""
    print("  -- part A2: the one-time LAN migration for old configs --")
    data = tempfile.mkdtemp(prefix="advprint-smoke-3533-mig-")
    port = free_port()
    old_cfg = {
        "token": "mig-token-abc123", "port": port, "share_lan": False,
        "host": "127.0.0.1",
    }
    with open(os.path.join(data, "config.json"), "w",
              encoding="utf-8") as f:
        json.dump(old_cfg, f)
    proc = boot(data, port)
    base = "http://127.0.0.1:%d" % port
    ok = True
    try:
        health = wait_health(base)
        ok &= check("old-config hub boots", bool(health))
        cfg = json.load(open(os.path.join(data, "config.json")))
        ok &= check("migration flipped share_lan ON once",
                    cfg.get("share_lan") is True, str(cfg.get("share_lan")))
        marker = os.path.join(data, ".lan-open-migrated-3532")
        ok &= check("migration marker written", os.path.isfile(marker))
        rip = lan_ip()
        if rip:
            try:
                code, raw = get("http://%s:%d/health" % (rip, port),
                                accept_html=False)
                ok &= check("migrated hub answers on the LAN address",
                            code == 200, "http code %s" % code)
            except Exception as e:
                ok &= check("migrated hub answers on the LAN address",
                            False, repr(e))
        # token kept: the migration never touches the existing token
        ok &= check("existing token survived the migration",
                    cfg.get("token") == "mig-token-abc123")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except Exception:
            proc.kill()
        shutil.rmtree(data, ignore_errors=True)
    return ok


def part_b():
    """In-process hub with a faked REMOTE visitor: /connect + /ui."""
    print("  -- part B: /connect OPTION A + /ui (remote visitor) --")
    sys.path.insert(0, os.path.join(ROOT, "tool", "unix", "hub"))
    import advprint
    data = tempfile.mkdtemp(prefix="advprint-smoke-3533-b-")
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
        ok &= check("remote invite serves the connect page", code == 200)
        ok &= check("page leads with OPTION A - SIMPLE CONNECT",
                    "OPTION A - SIMPLE CONNECT" in page)
        ok &= check("page carries the copy-token button",
                    'id="copyTok"' in page and 'id="optATok"' in page)
        ok &= check("page embeds the real token for the copy button",
                    token in page)
        ok &= check("Option B (peer-hub install) still documented",
                    "Option B - full hub install" in page)

        # remote visitor + ui_admin_mode=lan (factory default): /ui with
        # the token answers - the LAN console (token auth stays on top)
        advprint.CFG["ui_admin_mode"] = "lan"
        advprint.Handler._is_loopback = lambda self: False
        try:
            code, raw = get(base + "/ui?token=" + token)
            page = raw.decode("utf-8", "replace")
        finally:
            advprint.Handler._is_loopback = real_loopback
        ok &= check("remote /ui?token= serves the console (lan admin)",
                    code == 200 and "<html" in page.lower(),
                    "http code %s" % code)
        httpd.shutdown()
    finally:
        advprint.Handler._is_loopback = real_loopback
        shutil.rmtree(data, ignore_errors=True)
    return ok


def main():
    print("== AdvPrint Pro v3.5.34 release smoke ==")
    ok = part_a()
    ok &= part_a2()
    ok &= part_b()
    print("\n  %s" % ("ALL SMOKE CHECKS PASSED" if ok else
                      "SMOKE FAILED - fix the [!!] rows above"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
