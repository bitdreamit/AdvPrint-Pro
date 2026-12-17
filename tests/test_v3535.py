"""v3.5.35 - THE DEAD-HISTORY FIX - release lock tests.

The owner asked (3.5.35):
   #19/#20 Sample label, #21 Sample label-reprint (ZDesigner ZD230,
   RAW) show DEAD in the history with a Reprint button - in history
   it show Dead - while the same workflow logs ok:true / "printing
   immediately (queue mode off)" / "Printed ... in 995ms".

This file locks the v3.5.35 release:
  1. the extension version surface says 3.5.35 (manifest, popup,
     options, api fallback, pair version, i18n brand lines),
  2. THE SETUP-PHASE AUTO-RETRY: RawSpoolSetupError exists and the
     three winspool SETUP calls raise it; a live hub retries a raw
     job that failed in the setup phase (and PRINTS it on the
     retry), while a mid-stream WritePrinter failure still lands in
     the dead-letter list without a retry,
  3. THE REASON ON EVERY ROW: the ONE-UI history row and the classic
     console history render the stored error text,
  4. THE SHORT-WRITE GUARD: raw_print_windows verifies the spooler
     accepted every byte,
  5. the hub twins are byte-identical, say 3.5.35 (VERSION +
     VERSION_NAME head), embed the 3.5.35 extension ZIP
     (EXT_ZIP_B64) and serve a signed 3.5.35 CRX with the stable
     extension ID,
  6. the installer + starters + docs say 3.5.35.
"""
import base64
import io
import json
import os
import re
import subprocess
import sys
import zipfile

import pytest

import advprint
from conftest import ROOT, wait_until  # noqa: E402

EXT = os.path.join(ROOT, "extension")
WINHUB = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIXHUB = os.path.join(ROOT, "tool", "unix", "hub")
ZPL = "^XA^PW399^LL203^FO30,30^FDAadd^FS^FO30,58^BCN,70,N,N,N^FD2612151001-2H^FS^XZ"


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------- 1
def test_extension_version_surface():
    manifest = json.loads(read(EXT, "manifest.json"))
    assert manifest["version"] == "3.5.35"
    assert 'id="ver">v3.5.35<' in read(EXT, "popup.html")
    assert "_apVerFallback = \"3.5.35\"" in read(EXT, "content", "api.js")
    assert 'version: "3.5.35" })' in read(EXT, "background.js")
    assert "v3.5.35" in read(EXT, "options.html")
    i18n = read(EXT, "i18n.js")
    assert "Version 3.5.35 - AdvPrint Pro" in i18n
    assert "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.35 - AdvPrint Pro" in i18n


# ---------------------------------------------------------------- 2
def test_setup_calls_raise_rawspoolsetuperror():
    src = read(WINHUB, "advprint.py")
    assert "class RawSpoolSetupError(RuntimeError):" in src
    # the THREE setup-phase calls raise it (OpenPrinterW inside
    # raw_print_windows + StartDocPrinter + StartPagePrinter)
    assert src.count("raise RawSpoolSetupError(") == 3
    # the classification in _retry_or_dead
    assert "setup_only = isinstance(err, RawSpoolSetupError)" in src
    assert 'no_auto_retry = ((str(job.get("kind") or "") == "raw"\n' \
           "                      and not setup_only)" in src


def test_short_write_guard():
    src = read(WINHUB, "advprint.py")
    assert "want = min(chunk, len(data) - off)   # v3.5.35: short-write" \
           " guard" in src
    assert '"WritePrinter accepted only %d of %d bytes"' in src
    assert "if written.value != want:" in src


def test_setup_failure_retries_and_prints(hub, clean_queue, cfg_reset,
                                          monkeypatch):
    advprint.CFG["dedupe_minutes"] = 0              # this ZPL is ours only
    cfgsnap = advprint.CFG.get("retry_base_seconds")
    advprint.CFG["retry_base_seconds"] = 0          # retry fires at once
    calls = {"n": 0}

    def flaky_raw(data, printer="", job_id=None, title="raw"):
        calls["n"] += 1
        if calls["n"] == 1:
            raise advprint.RawSpoolSetupError(
                "printer 'ZDesigner ZD230-203dpi ZPL' not reachable"
                " (winspool error 2 - the Windows print spooler refused"
                " the RAW job before any byte was sent; usually the"
                " spooler or the driver was busy for a moment)")
        hub.raw_printed.append((bytes(data), printer))
        return printer or "StubPrinter"

    monkeypatch.setattr(advprint, "print_raw", flaky_raw)
    try:
        code, d = hub.post("/print", {"lang": "zpl", "text": ZPL,
                                      "title": "Sample label",
                                      "printer": "ZDesigner ZD230-203dpi ZPL"})
        assert code == 200 and d.get("ok") and d.get("kind") == "raw"
        jid = d["job_id"]
        # the retry PRINTED the label
        assert wait_until(lambda: len(hub.raw_printed) >= 1), \
            "the setup-phase retry never printed"
        job = advprint.db_get(jid)
        assert job["status"] == "printed", job
        assert int(job.get("attempts") or 0) == 1     # ONE retry, no dead
        assert calls["n"] == 2
    finally:
        advprint.CFG["retry_base_seconds"] = cfgsnap


def test_midstream_failure_still_dies_without_retry(hub, clean_queue,
                                                    cfg_reset, monkeypatch):
    advprint.CFG["dedupe_minutes"] = 0              # this ZPL is ours only

    def midstream_raw(data, printer="", job_id=None, title="raw"):
        raise RuntimeError("WritePrinter failed (error 21)")

    monkeypatch.setattr(advprint, "print_raw", midstream_raw)
    code, d = hub.post("/print", {"lang": "zpl", "text": ZPL,
                                  "title": "Sample label",
                                  "printer": "ZDesigner ZD230-203dpi ZPL"})
    assert code == 200 and d.get("ok") and d.get("kind") == "raw"
    jid = d["job_id"]
    ok = wait_until(lambda: (advprint.db_get(jid) or {})
                    .get("status") == "dead")
    assert ok, "a mid-stream failure must dead-letter (no auto-retry)"
    job = advprint.db_get(jid)
    assert int(job.get("attempts") or 0) == 1
    assert "WritePrinter failed" in (job.get("error") or "")
    # ...and the dead row carries the reason for the history UI
    assert job.get("error")


# ---------------------------------------------------------------- 3
def test_reason_shows_on_history_rows():
    one_ui = read(ROOT, "tool", "unix", "hub", "console.html")
    assert 'var _why = String(j.error || j.held_reason || "");' in one_ui
    assert "td[6].innerHTML = chip(j.status) + (_why" in one_ui
    for twin in (WINHUB, UNIXHUB):
        src = read(twin, "advprint.py")
        assert '(j.held_reason?" - "+esc(j.held_reason):(j.error?" - "+' in src
        assert 'esc(String(j.error).slice(0,160)):""))' in src


# ---------------------------------------------------------------- 4
def test_retry_message_is_the_visible_reason():
    src = read(WINHUB, "advprint.py")
    # the queued retry keeps the reason text the rows now render
    assert 'error="retry %d/%d in %ds: %s"' in src


# ---------------------------------------------------------------- 5
def test_hub_twins_and_embedded_extension():
    win = read(WINHUB, "advprint.py")
    unix = read(UNIXHUB, "advprint.py")
    assert win == unix, "the hub twins must stay byte-identical"
    assert 'VERSION = "3.5.35"' in win
    assert win.count('VERSION_NAME = ("v3.5.35 (THE DEAD-HISTORY FIX') == 1
    # the embedded extension ZIP is the matching one
    m = re.search(r'EXT_ZIP_B64 = "([^"]+)"', win, re.S)
    assert m, "EXT_ZIP_B64 missing"
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1)))) as zf:
        man = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert man["version"] == "3.5.35"
    # the served CRX verifies against the release key at 3.5.35
    for twin in (WINHUB, UNIXHUB):
        crx = os.path.join(twin, "extension", "AdvPrint-Pro.crx")
        out = subprocess.run(
            [sys.executable, os.path.join(ROOT, "tool", "crx3.py"),
             "verify", crx, "3.5.35"],
            capture_output=True, text=True).stdout
        assert "PASS" in out, crx
        assert "likldbkamojokkfdlcjibiljpgbbnohc" in out


# ---------------------------------------------------------------- 6
def test_installer_and_docs_say_3535():
    assert "3.5.35" in read(ROOT, "VERSION.txt")
    assert "v3.5.35" in read(ROOT, "START-HERE.txt")
    assert "3.5.35" in read(ROOT, "run_hub.bat")
    assert "3.5.35" in read(ROOT, "run_hub.sh")
    nsi = read(ROOT, "installer", "setup.nsi")
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.35.exe"' in nsi
    assert 'VIProductVersion "3.5.35.0"' in nsi
    assert "## What's new in v3.5.35" in read(ROOT, "README.md")
    assert "## v3.5.35 - THE DEAD-HISTORY FIX" in read(ROOT,
                                                       "CHANGELOG.md")
    assert os.path.isfile(os.path.join(ROOT, "docs",
                                       "RELEASE-NOTES-v3.5.35.md"))
