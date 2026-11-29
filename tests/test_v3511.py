r"""v3.5.11 - SECURITY HARDENING (the v3.5.10 source audit fixes)

The external audit of the v3.5.10 tree found S1-S8 security issues and
B1-B3 quality issues. v3.5.11 applies every fix that cannot break an
existing client or workflow; this file locks ALL of them:

  S2  chunk-size grammar (1-8 hex digits) + chunked = LARGE pre-auth
  S4  config.json 0600, data dir 0700, unit NoNewPrivileges/PrivateTmp
  S5  Referrer-Policy: no-referrer on every response
  S6  raw print spool via tempfile.mkstemp (unpredictable name)
  S7  window.print hook requires userActivation + per-tab rate limit
  S8  db_update() UPDATE-column allow-list
  B1  /print auto_queued is a REAL boolean (+ held_reason field)
  B3  no-op esc2() gone from console + embedded copy; *.pem git-ignored
  bump  version coherence 3.5.11 across the full bump surface
"""
import http.client
import json
import os
import re
import socket
import stat
import time
import urllib.parse
import urllib.request

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "VERSION.txt"),
                                     encoding="utf-8").read()).group(0)
EXT_ID = "likldbkamojokkfdlcjibiljpgbbnohc"

ADV_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]
CONSOLE_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html"),
]
EXT = os.path.join(ROOT, "extension")

sys_path = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import advprint  # noqa: E402


def adv():
    return open(ADV_PATHS[0], encoding="utf-8").read()


def console():
    return open(CONSOLE_PATHS[0], encoding="utf-8").read()


# ---------------- version coherence 3.5.11 ------------------------------

def test_v3511_hub_version():
    # v3.5.12: dynamic version (reads VERSION.txt) - the release notes
    # strings stay asserted, the version number itself must NOT be pinned
    # or every later bump would break this file (same pattern as
    # test_v353 / test_v359).
    assert advprint.VERSION == V
    assert advprint.VERSION_NAME.startswith("v%s (" % V)
    assert "SECURITY HARDENING" in advprint.VERSION_NAME
    # carried guarantees stay in the release string
    assert "ONE POWER SWITCH" in advprint.VERSION_NAME
    assert "POPUP + CONSOLE + OPTIONS" in advprint.VERSION_NAME
    assert "UNBREAKABLE DEB BUILD" in advprint.VERSION_NAME


def test_v3511_full_bump_surface():
    m = json.load(open(os.path.join(EXT, "manifest.json"), encoding="utf-8"))
    assert m["version"] == V
    nsi = open(os.path.join(ROOT, "installer", "setup.nsi"),
               encoding="utf-8").read()
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    assert 'VIProductVersion "%s.0"' % V in nsi
    assert '"DisplayVersion" "%s"' % V in nsi
    control = open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in control
    popup = open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('id="ver">v%s<' % V) in popup
    api = open(os.path.join(EXT, "content", "api.js"), encoding="utf-8").read()
    assert ('_apVerFallback = "%s"' % V) in api
    c = console()
    assert ('<div class="stat"><div class="d">hub</div>'
            '<div class="v">v%s</div>' % V) in c
    assert c.count('(BOOT.version || "%s")' % V) == 3


def test_v3511_twins_still_identical():
    assert open(ADV_PATHS[0], "rb").read() == open(ADV_PATHS[1], "rb").read()
    assert open(CONSOLE_PATHS[0], "rb").read() == \
        open(CONSOLE_PATHS[1], "rb").read()


# ---------------- S2: chunked body hardening ---------------------------

class _Rfile(object):
    """readline() serves the queued header lines; read(n) serves the
    queued payload bytes - exactly what a real socket does."""

    def __init__(self, lines, payload=b""):
        self._lines = list(lines)
        self._payload = payload

    def readline(self, n=-1):
        return self._lines.pop(0) if self._lines else b""

    def read(self, n=-1):
        n = 0 if n is None or n < 0 else n
        out, self._payload = self._payload[:n], self._payload[n:]
        return out


class _Headers(dict):
    def get(self, k, default=None):
        return super().get(k, default)


def _raw_handler(lines, payload=b"", te="chunked"):
    class _H(object):
        pass
    h = _H()
    h.rfile = _Rfile(lines, payload)
    h.headers = _Headers({"Transfer-Encoding": te})
    return h


def test_v3511_chunk_size_grammar():
    # legal single chunk works end-to-end (whitespace is stripped first);
    # stream shape = size CRLF / payload / CRLF / terminating size / CRLF
    h = _raw_handler([b"5\r\n", b"\r\n", b"0\r\n", b"\r\n"], b"hello")
    assert advprint.read_raw_body(h) == b"hello"
    h = _raw_handler([b"  ff  \r\n", b"\r\n", b"0\r\n", b"\r\n"], b"A" * 255)
    assert advprint.read_raw_body(h) == b"A" * 255
    # the audit's exploit classes: negative / 0x / signed / oversized digits
    for bad in (b"-5\r\n", b"0x10\r\n", b"+a\r\n", b"ffffffffff\r\n"):
        h = _raw_handler([bad], b"hello")
        with pytest.raises(ValueError):
            advprint.read_raw_body(h)


def test_v3511_chunked_oversize_rejected():
    # an 8-digit size above MAX_BODY dies BEFORE any byte is read
    big = "%x" % (advprint.MAX_BODY + 1)
    h = _raw_handler([(big + "\r\n").encode()])
    with pytest.raises(ValueError):
        advprint.read_raw_body(h)


def test_v3511_preauth_gate_treats_chunked_as_large(hub):
    """A tokenless chunked POST must be refused by the PRE-AUTH gate with
    the 'body was not read' answer - before 3.5.11 a chunked request had
    no Content-Length and slipped through the gate as a 0-byte body."""
    port = urllib.parse.urlparse(hub.base).port
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    conn.putrequest("POST", "/print", skip_accept_encoding=True)
    conn.putheader("Transfer-Encoding", "chunked")
    conn.putheader("Content-Type", "application/json")
    conn.endheaders()
    conn.send(b"2\r\n{}\r\n0\r\n\r\n")     # tiny body - gate fires anyway
    r = conn.getresponse()
    body = r.read()
    conn.close()
    assert r.status == 401
    assert b"not read" in body, "chunked request must die in the preauth gate"


# ---------------- B1: auto_queued boolean + held_reason ----------------

def test_v3511_auto_queued_is_bool(hub, clean_queue, monkeypatch):
    advprint.CFG["hold_offline"] = True
    monkeypatch.setattr(advprint, "printers_status",
                        lambda force=False: {"GhostOff": "offline"})
    # v3.5.21: the worker's hold check reads the cached layer too
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")
    code, d = hub.post("/print", {"text": "audit B1", "title": "b1",
                                  "printer": "GhostOff", "queue": False})
    assert code == 200 and d["ok"] is True
    assert d["auto_queued"] is True           # was the hold-reason STRING
    assert isinstance(d["auto_queued"], bool)
    # the worker may hold the job milliseconds AFTER the response lands -
    # poll briefly, then assert the row + the response field agree
    row = {"status": None, "held_reason": None}
    for _ in range(50):
        row = advprint.db_get(d["job_id"]) or row
        if row["status"] == "held" and row.get("held_reason"):
            break
        time.sleep(0.05)
    assert row["status"] in ("queued", "held")   # never printing directly
    if row["status"] == "held":
        assert "offline" in str(row.get("held_reason") or "")


def test_v3511_held_reason_response_field(hub, clean_queue, monkeypatch):
    """held_reason must NEVER travel inside auto_queued. The worker can
    hold the job before OR after the response is built - both orders are
    legal. The invariant: when the response exposes held_reason it must
    equal the row's reason, and auto_queued stays a clean boolean."""
    advprint.CFG["hold_offline"] = True
    monkeypatch.setattr(advprint, "printers_status",
                        lambda force=False: {"GhostOff": "offline"})
    # v3.5.21: the worker's hold check reads the cached layer too
    monkeypatch.setattr(advprint, "printer_ready_fast",
                        lambda name="": "offline")
    code, d = hub.post("/print", {"text": "held text", "title": "hr",
                                  "printer": "GhostOff", "queue": False})
    assert code == 200
    assert isinstance(d["auto_queued"], bool)
    assert d["auto_queued"] is True
    row = advprint.db_get(d["job_id"]) or {}
    if d.get("held_reason") is not None:
        # response was built AFTER the hold -> reason must match the row
        assert d["held_reason"] == row.get("held_reason")
        assert "offline" in d["held_reason"]
    else:
        # response was built BEFORE the hold (worker raced us) - the
        # reason text must appear in the ROW, never in the boolean
        for _ in range(50):
            row = advprint.db_get(d["job_id"]) or {}
            if row.get("status") == "held" and row.get("held_reason"):
                break
            time.sleep(0.05)
        assert row.get("status") == "held"
        assert "offline" in str(row.get("held_reason") or "")
        assert d["auto_queued"] is True          # boolean stayed clean


# ---------------- S8: db_update column allow-list ----------------------

def test_v3511_db_update_allowlist(hub):
    rows = advprint.db_list(limit=1)
    jid = rows[0]["id"] if rows else advprint.db_add(
        "a4", "allowlist", "p", 1, "", "api", "127.0.0.1")
    with pytest.raises(ValueError):
        advprint.db_update(jid, evil_column="pwn")
    with pytest.raises(ValueError):
        advprint.db_update(jid, **{"1=1": "x"})
    advprint.db_update(jid, error="v3511-allowed")     # still works
    assert advprint.db_get(jid)["error"] == "v3511-allowed"
    assert "evil_column" not in advprint.JOB_UPDATE_COLUMNS
    assert "status" in advprint.JOB_UPDATE_COLUMNS
    assert "held_reason" in advprint.JOB_UPDATE_COLUMNS


# ---------------- S4: token file + data dir permissions ----------------

@pytest.mark.skipif(os.name != "posix", reason="POSIX permission bits")
def test_v3511_config_json_0600():
    keys = {k: advprint.CFG[k] for k in advprint.CONFIG_KEYS
            if k in advprint.CFG}
    advprint.write_config_file(keys)
    mode = stat.S_IMODE(os.stat(advprint.config_path()).st_mode)
    assert mode == 0o600, "config.json holds the token - must be 0600"


@pytest.mark.skipif(os.name != "posix", reason="POSIX permission bits")
def test_v3511_data_dir_0700():
    advprint.ensure_dirs()
    mode = stat.S_IMODE(os.stat(advprint.CFG["data_dir"]).st_mode)
    assert mode == 0o700


def test_v3511_unit_hardening_markers():
    u = open(os.path.join(ROOT, "installer", "deb", "data",
                          "advprint.service"), encoding="utf-8").read()
    assert "NoNewPrivileges=yes" in u
    assert "PrivateTmp=yes" in u


# ---------------- S5: Referrer-Policy on every response ----------------

def test_v3511_referrer_policy_header(hub):
    r = urllib.request.Request(hub.base + "/health")
    with urllib.request.urlopen(r, timeout=10) as resp:
        assert resp.headers.get("Referrer-Policy") == "no-referrer"
    # token-bearing JSON answers carry it too
    r2 = urllib.request.Request(hub.base + "/stats?token=" +
                                urllib.parse.quote(hub.token))
    with urllib.request.urlopen(r2, timeout=10) as resp2:
        assert resp2.headers.get("Referrer-Policy") == "no-referrer"


def test_v3511_referrer_policy_in_cors_headers():
    assert ("Referrer-Policy", "no-referrer") in advprint.CORS_HEADERS


# ---------------- S6: raw spool temp file ------------------------------

def test_v3511_raw_spool_uses_mkstemp():
    a = adv()
    assert 'tempfile.mkstemp(prefix="advprint-raw-", suffix=".prn")' in a
    assert "advprint-raw-%s.prn" not in a      # predictable name is gone


def test_v3511_raw_print_cleanup(hub, monkeypatch):
    """The CUPS raw path must spool through a real mkstemp file and delete
    it - monkeypatch resolve_dest / which / subprocess.run instead of lp."""
    calls = []

    def fake_run(cmd, **kw):
        calls.append(list(cmd))
        class R:
            returncode = 0
            stdout = "printed"
            stderr = ""
        return R()

    monkeypatch.setattr(advprint, "resolve_dest",
                        lambda p: ("name", "StubPrinter"))
    monkeypatch.setattr(advprint.shutil, "which", lambda n: "/usr/bin/lp")
    monkeypatch.setattr(advprint.subprocess, "run", fake_run)
    # the conftest hub fixture REPLACES advprint.print_raw with a stub -
    # drive the REAL CUPS path via the saved original
    hub.real_print_raw(b"\x1b@hello", printer="StubPrinter")
    assert calls and calls[0][0] == "lp"
    spool = calls[0][-1]
    assert os.path.basename(spool).startswith("advprint-raw-")
    assert spool.endswith(".prn")
    assert not os.path.exists(spool), "spool file must be deleted"


# ---------------- S7: gesture gate + rate limit ------------------------

def test_v3511_hook_requires_user_activation():
    h = open(os.path.join(EXT, "content", "hook.js"), encoding="utf-8").read()
    assert "navigator.userActivation" in h
    assert "hasGesture" in h
    # no gesture -> native dialog fallback, not silent printing
    assert "native.apply(window, arguments)" in h


def test_v3511_background_rate_limit():
    b = open(os.path.join(EXT, "background.js"), encoding="utf-8").read()
    assert "const HOOK_PRINT_MAX = 3;" in b
    assert "const HOOK_PRINT_WINDOW_MS = 10000;" in b
    assert "function hookPrintAllow(" in b
    # v3.5.12: the call site now passes the CONFIGURABLE limits - the
    # tab-id expression and the rate-limit call are unchanged in spirit
    assert "hookPrintAllow(tab && tab.id != null ? tab.id : -1" in b
    assert "rlMax, rlWin * 1000" in b


def test_v3511_extension_js_still_parses():
    node = None
    for cand in ("node", "/usr/bin/node", "/usr/local/bin/node"):
        try:
            import subprocess
            subprocess.run([cand, "--version"], capture_output=True)
            node = cand
            break
        except OSError:
            continue
    if node is None:
        pytest.skip("node not available for the JS syntax gate")
    import subprocess
    for f in ("background.js", "popup.js"):
        out = subprocess.run([node, "--check", os.path.join(EXT, f)],
                             capture_output=True, text=True)
        assert out.returncode == 0, "%s no longer parses:\n%s" % (f, out.stderr)


# ---------------- B3: esc2 dead code + key hygiene ---------------------

def test_v3511_esc2_gone():
    c = console()
    assert "esc2" not in c
    assert "esc2" not in advprint.CONSOLE_HTML      # embedded copy too


def test_v3511_signing_key_gitignored():
    gi = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read()
    assert "*.pem" in gi
    assert "extension-signing/" in gi


# ---------------- carried guarantees ----------------------------------

def test_v3511_power_switch_untouched():
    b = open(os.path.join(EXT, "background.js"), encoding="utf-8").read()
    assert "const EXT_PREF_SYNC_ALARM = \"advprintExtPrefSync\";" in b
    assert "if (_extPrefPushPending) return;" in b
    c = console()
    assert "function renderQueueMode(jobs){" in c
    assert 'id="qmodeHead"' in c


def test_v3511_ext_id_stable():
    assert EXT_ID in adv()
    assert advprint.EXT_CRX_ID == EXT_ID


def test_v3511_release_notes_exist():
    # v3.5.12: this test documents THE v3.5.11 release notes - the file
    # name is pinned to 3.5.11 (immutable release history) instead of
    # following the current VERSION.txt
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.11.md")
    assert os.path.exists(p)
    body = open(p, encoding="utf-8").read()
    for probe in ("S2", "S4", "S6", "S7", "S8", "B1", "held_reason",
                  "mkstemp", "userActivation", "JOB_UPDATE_COLUMNS"):
        assert probe in body, "release notes lost: " + probe
