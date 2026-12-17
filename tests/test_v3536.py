"""v3.5.36 - THE RAW-SPOOL FIX - release lock tests.

The owner asked (3.5.36):
   #23 2026-12-17 16:36:23 Sample label ZDesigner ZD230-203dpi ZPL RAW
   DEAD argument 3: TypeError: expected LP_c_void_p instance instead
   of pointer to DOCINFO1

This file locks the v3.5.36 release:
  1. the extension version surface says 3.5.36 (manifest, popup,
     options, api fallback, pair version, i18n brand lines),
  2. THE PROTOTYPE: StartDocPrinterW arg 3 is POINTER(DOCINFO1), the
     DOCINFO1 members are real c_wchar_p strings (struct-owned
     buffers), the old cast-to-c_void_p use-after-free pattern is
     gone, a ctypes-rejected SETUP call converts to RawSpoolSetupError,
  3. FUNCTIONAL: raw_print_windows spools a ZPL label end-to-end
     against a simulated winspool with REAL ctypes conversion
     semantics (the same check that produced the owner's error text);
     setup-phase failures retry, mid-stream failures dead-letter,
  4. the live hub retries a setup-phase failure and PRINTS on the
     retry; a mid-stream failure still lands in the dead-letter list,
  5. the hub twins are byte-identical, say 3.5.36 (VERSION +
     VERSION_NAME head), embed the 3.5.36 extension ZIP
     (EXT_ZIP_B64) and serve a signed 3.5.36 CRX with the stable
     extension ID,
  6. the installer + starters + docs say 3.5.36.
"""
import base64
import ctypes
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from ctypes import wintypes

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


def raw_print_windows_src():
    src = read(WINHUB, "advprint.py")
    m = re.search(r"def raw_print_windows.*?(?=\ndef )", src, re.S)
    assert m, "raw_print_windows not found"
    return m.group(0)


# ---------------------------------------------------------------- 1
def test_extension_version_surface():
    manifest = json.loads(read(EXT, "manifest.json"))
    assert manifest["version"] == "3.5.36"
    assert 'id="ver">v3.5.36<' in read(EXT, "popup.html")
    assert "_apVerFallback = \"3.5.36\"" in read(EXT, "content", "api.js")
    assert 'version: "3.5.36" })' in read(EXT, "background.js")
    assert "v3.5.36" in read(EXT, "options.html")
    i18n = read(EXT, "i18n.js")
    assert "Version 3.5.36 - AdvPrint Pro" in i18n
    assert "\u09b8\u0982\u09b8\u09cd\u0995\u09b0\u09a3 3.5.36 - AdvPrint Pro" in i18n


# ---------------------------------------------------------------- 2
def test_prototype_arg3_is_pointer_docinfo1():
    body = raw_print_windows_src()
    # arg 3 is a real DOCINFO1 pointer (NOT the old LP_c_void_p)
    assert ("StartDocPrinterW.argtypes = [ctypes.c_void_p, wintypes.DWORD,\n"
            "                                 ctypes.POINTER(DOCINFO1)]"
            in body)
    assert "ctypes.POINTER(DOCINFO1)]" in body
    # DOCINFO1 members are real wide strings, assigned as Python strings
    assert '("pDocName", ctypes.c_wchar_p)' in body
    assert '("pDatatype", ctypes.c_wchar_p)' in body
    assert '("pOutputFile", ctypes.c_wchar_p)' in body
    assert 'di.pDocName = title or "AdvPrint raw"' in body
    assert 'di.pDatatype = "RAW"' in body
    # the old use-after-free cast pattern is gone
    assert "cast(ctypes.c_wchar_p" not in body
    # restype declared
    assert "StartDocPrinterW.restype = wintypes.DWORD" in body
    # OpenPrinterW keeps its correct POINTER(c_void_p) usage (2 places)
    assert body.count("ctypes.POINTER(ctypes.c_void_p)") == 2


def test_setup_raises_count_includes_argumenterror_guard():
    src = read(WINHUB, "advprint.py")
    # three explicit SETUP raises + the new belt-and-braces guard
    assert src.count("raise RawSpoolSetupError(") == 4
    assert "except ctypes.ArgumentError as exc:" in src
    assert "winspool call rejected in the setup phase" in src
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


# ---------------------------------------------------------------- 3
class _FakeSpool:
    """A fake winspool.drv whose members are CFUNCTYPE callbacks.

    ctypes applies the SAME argument conversion (argtypes) for a
    CFUNCTYPE call as for a CDLL call, so the conversion rules
    raw_print_windows assigns are exercised for real - the exact check
    that produced 'argument 3: TypeError: expected LP_c_void_p
    instance instead of pointer to DOCINFO1' on Windows."""

    def __init__(self, spy, behavior):
        class Spool:
            pass
        spool = Spool()
        self.spy = spy
        self.behavior = behavior
        self.writes = []
        self.closed = []

        @ctypes.CFUNCTYPE(wintypes.BOOL, wintypes.LPWSTR,
                          ctypes.POINTER(ctypes.c_void_p),
                          ctypes.POINTER(ctypes.c_void_p))
        def open_printer_w(name, ph, pdef):
            ph[0] = ctypes.c_void_p(0x1)
            return 1

        spool.OpenPrinterW = open_printer_w
        # bare prototype: the function under test ASSIGNS argtypes
        spool.StartDocPrinterW = ctypes.CFUNCTYPE(
            wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
            ctypes.c_void_p)(
            lambda h, lvl, pdi: self.behavior["doc_result"])

        spool.StartPagePrinter = ctypes.CFUNCTYPE(wintypes.BOOL,
                                                  ctypes.c_void_p)(
            lambda h: self.behavior["page_result"])

        def write_printer(h, buf, n, pwritten):
            pw = ctypes.cast(pwritten, ctypes.POINTER(wintypes.DWORD))
            self.writes.append(ctypes.string_at(buf, n) if buf else b"")
            partial = self.behavior["write_partial"]
            pw[0] = partial if partial else n
            return self.behavior["write_result"]

        spool.WritePrinter = ctypes.CFUNCTYPE(
            wintypes.BOOL, ctypes.c_void_p, ctypes.c_void_p,
            wintypes.DWORD, ctypes.POINTER(wintypes.DWORD))(write_printer)

        spool.EndPagePrinter = ctypes.CFUNCTYPE(wintypes.BOOL,
                                                ctypes.c_void_p)(lambda h: 1)
        spool.EndDocPrinter = ctypes.CFUNCTYPE(wintypes.BOOL,
                                               ctypes.c_void_p)(lambda h: 1)
        spool.ClosePrinter = ctypes.CFUNCTYPE(wintypes.BOOL,
                                              ctypes.c_void_p)(
            lambda h: self.closed.append(True) or 1)
        self.spool = spool


@pytest.fixture()
def fake_spool(monkeypatch):
    """Patch ctypes.WinDLL (+ get_last_error on Linux) and yield the
    fake spool plus a behavior dict the tests can drive."""
    behavior = {"doc_result": 7, "page_result": 1, "write_result": 1,
                "write_partial": 0}
    fake = _FakeSpool({}, behavior)
    real_windll = getattr(ctypes, "WinDLL", None)
    real_gle = getattr(ctypes, "get_last_error", None)

    monkeypatch.setattr(ctypes, "WinDLL",
                        lambda name, use_last_error=False: fake.spool,
                        raising=False)
    if real_gle is None:
        monkeypatch.setattr(ctypes, "get_last_error", lambda: 87,
                            raising=False)
    yield fake, behavior


def test_raw_print_windows_spools_end_to_end(fake_spool):
    fake, behavior = fake_spool
    zpl = ZPL.encode("ascii")
    name = advprint.raw_print_windows(zpl, "ZDesigner ZD230-203dpi ZPL",
                                      job_id=99, title="Sample label")
    assert name == "ZDesigner ZD230-203dpi ZPL"
    total = sum(len(w) for w in fake.writes)
    assert total == len(zpl), "every byte must reach WritePrinter"
    assert fake.closed == [True], "the printer must be closed"


def test_startdocprinter_zero_is_setup_error(fake_spool):
    fake, behavior = fake_spool
    behavior["doc_result"] = 0
    with pytest.raises(advprint.RawSpoolSetupError):
        advprint.raw_print_windows(b"^XA^XZ", "P1", title="t")


def test_writeprinter_zero_stays_midstream_runtimeerror(fake_spool):
    fake, behavior = fake_spool
    behavior["write_result"] = 0
    with pytest.raises(RuntimeError) as e:
        advprint.raw_print_windows(b"^XA^XZ", "P1", title="t")
    assert not isinstance(e.value, advprint.RawSpoolSetupError)
    assert "WritePrinter failed" in str(e.value)


def test_short_write_fails_loudly(fake_spool):
    fake, behavior = fake_spool
    behavior["write_partial"] = 3
    with pytest.raises(RuntimeError) as e:
        advprint.raw_print_windows(b"^XA^FDLOT^FS^XZ", "P1", title="t")
    assert "accepted only 3 of 15 bytes" in str(e.value)


def test_the_old_pattern_reproduces_the_owners_error():
    """The OLD prototype + byref(DOCINFO1) raises EXACTLY the error the
    owner saw - proving this release locks the right root cause."""
    class DOCINFO1(ctypes.Structure):
        _fields_ = [("pDocName", ctypes.c_wchar_p),
                    ("pDatatype", ctypes.c_wchar_p),
                    ("pOutputFile", ctypes.c_wchar_p)]
    proto = ctypes.CFUNCTYPE(wintypes.DWORD, ctypes.c_void_p,
                             wintypes.DWORD,
                             ctypes.POINTER(ctypes.c_void_p))
    fn = proto(lambda h, lvl, pdi: 1)
    di = DOCINFO1()
    with pytest.raises(ctypes.ArgumentError) as e:
        fn(None, 1, ctypes.byref(di))
    assert "expected LP_c_void_p instance instead of pointer to " \
           "DOCINFO1" in str(e.value)


# ---------------------------------------------------------------- 4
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
                "StartDocPrinter failed (winspool error 87 - the driver"
                " rejected the RAW job before any byte was sent)")
        hub.raw_printed.append((bytes(data), printer))
        return printer or "StubPrinter"

    monkeypatch.setattr(advprint, "print_raw", flaky_raw)
    try:
        code, d = hub.post("/print", {"lang": "zpl", "text": ZPL,
                                      "title": "Sample label",
                                      "printer": "ZDesigner ZD230-203dpi ZPL"})
        assert code == 200 and d.get("ok") and d.get("kind") == "raw"
        jid = d["job_id"]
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
    assert job.get("error")            # the row carries the reason


# ---------------------------------------------------------------- 5
def test_hub_twins_and_embedded_extension():
    win = read(WINHUB, "advprint.py")
    unix = read(UNIXHUB, "advprint.py")
    assert win == unix, "the hub twins must stay byte-identical"
    assert 'VERSION = "3.5.36"' in win
    assert win.count('VERSION_NAME = ("v3.5.36 (THE RAW-SPOOL FIX') == 1
    m = re.search(r'EXT_ZIP_B64 = "([^"]+)"', win, re.S)
    assert m, "EXT_ZIP_B64 missing"
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1)))) as zf:
        man = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert man["version"] == "3.5.36"
    for twin in (WINHUB, UNIXHUB):
        crx = os.path.join(twin, "extension", "AdvPrint-Pro.crx")
        out = subprocess.run(
            [sys.executable, os.path.join(ROOT, "tool", "crx3.py"),
             "verify", crx, "3.5.36"],
            capture_output=True, text=True).stdout
        assert "PASS" in out, crx
        assert "likldbkamojokkfdlcjibiljpgbbnohc" in out


# ---------------------------------------------------------------- 6
def test_installer_and_docs_say_3536():
    assert "3.5.36" in read(ROOT, "VERSION.txt")
    assert "v3.5.36" in read(ROOT, "START-HERE.txt")
    assert "3.5.36" in read(ROOT, "run_hub.bat")
    assert "3.5.36" in read(ROOT, "run_hub.sh")
    nsi = read(ROOT, "installer", "setup.nsi")
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.36.exe"' in nsi
    assert 'VIProductVersion "3.5.36.0"' in nsi
    assert "## What's new in v3.5.36" in read(ROOT, "README.md")
    assert "## v3.5.36 - THE RAW-SPOOL FIX" in read(ROOT,
                                                    "CHANGELOG.md")
    assert os.path.isfile(os.path.join(ROOT, "docs",
                                       "RELEASE-NOTES-v3.5.36.md"))
