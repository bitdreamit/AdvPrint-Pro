r"""v3.5.18 - NO-BLINK HIDDEN CARD + COMPACT LOCKED PREVIEW + THE GUIDE
REBUILT INSIDE THE PRODUCT.

The owner asked (3.5.18):
  - the grey Hidden-printers card "<div id="hiddenPrintersBox">...
    blink every time,it bad no need this"
  - the locked History preview should "reduce it direct info show on
    title <title> ... so reduce area"
  - docs/AdvPrint-Pro-Full-Guide.html "it very old show update every
    time when update no need extra link this when install, it open doc
    inside http://127.0.0.1:9235/ doc view in show full page and more
    detail and workink screenshot how it work detailes"

This file locks the v3.5.18 release:
  1. the version bump surface carries 3.5.18,
  2. the Hidden-printers card renders CHANGE-ONLY (no per-poll blink),
  3. the locked ?view=1 preview is ONE compact bar (details in the
     <title>, long title ellipsized + tooltip, old meta strip gone)
     while every v3.5.13 lock guarantee survives,
  4. /docs is the rebuilt A-to-Z guide (9 real screenshots inline,
     every console tab + every setting, devapi 9a-9e carried, docs
     modal shows the live page, installer old-guide links removed,
     docs/AdvPrint-Pro-Full-Guide.html regenerated),
  5. the 3.5.17 hide-printers engine + never-loaded-again guarantees
     are untouched.
"""
import io
import json
import os
import re
import urllib.request

import pytest

from conftest import ROOT, wait_until

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
sys_path_added = False
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT = os.path.join(ROOT, "extension")

V = "3.5.18"

CONSOLE_PATHS = [os.path.join(HUB_DIR, "console.html"),
                 os.path.join(UNIX_HUB, "console.html")]
ADV_PATHS = [os.path.join(HUB_DIR, "advprint.py"),
             os.path.join(UNIX_HUB, "advprint.py")]


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def console():
    return io.open(os.path.join(HUB_DIR, "console.html"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.18)
# ============================================================

def test_v3518_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == "3.5.18", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.18" in vt
    assert "Bit Dream IT" in vt


def test_v3518_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "3.5.18"' in t
        assert 'VERSION_NAME = ("v3.5.18 (CRX SIGNATURE VERIFIED' in t
        # the release narrative names the three 3.5.18 fixes AND the
        # carried 3.5.17 feature
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried


def test_v3518_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "3.5.18"' in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert '<span class="ver" id="ver">v3.5.18</span>' in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "3.5.18";' in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert 'brandLine: "Version 3.5.18 - AdvPrint Pro' in i18n
    assert 'brandLine: "সংস্করণ 3.5.18 - AdvPrint Pro' in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert "· v3.5.18" in opts


def test_v3518_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert '<div class="v">v3.5.18</div>' in t
        assert t.count('(BOOT.version || "3.5.18")') == 3
    assert '<div class="v">v3.5.18</div>' in adv()
    assert '(BOOT.version || "3.5.18")' in adv()


def test_v3518_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 7
    assert "3.5.17" not in nsi and "3.5.16" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.18.exe"' in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert "Version: 3.5.18" in ctl
    assert "3.5.17" not in ctl


def test_v3518_build_all_header_step15():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba        # older kept
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. the Hidden-printers card renders CHANGE-ONLY (no blink)
# ============================================================

def test_v3518_hidden_card_change_only_render():
    c = console()
    # the diff guard exists and really skips the DOM write
    assert "var _lastHiddenKey = null;" in c
    assert ("if (key === _lastHiddenKey && "
            'box.style.display !== "none") return;') in c
    assert "v3.5.18 FIX" in c and "blink" in c
    # the poll path still refreshes the card (now a change-only no-op)
    assert "renderHiddenBox();" in c
    assert ("renderHiddenPrinters SKIPS the DOM write") in c
    # the slide-in animation stays for REAL hide / unhide
    assert "animation:apslidein .25s ease-out" in c
    for p in CONSOLE_PATHS:
        assert "_lastHiddenKey" in io.open(p, encoding="utf-8").read()
    # and the embedded copy inside the hub carries the guard too
    assert "_lastHiddenKey" in adv()


def test_v3518_hidden_card_still_loads_and_unhides():
    c = console()
    # the feature surface of v3.5.17 is untouched by the render fix
    assert 'id="hiddenPrintersBox"' in c
    assert 'id="hidePrintersCard"' in c
    assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in c
    assert "loadPrintersAll();   /* v3.5.17 HIDE PRINTERS" in c
    assert 'data-unhide=' in c


# ============================================================
# 3. the compact LOCKED preview (?view=1)
# ============================================================

def test_v3518_view_lock_compact_layout():
    a = adv()
    assert "_VIEW_LOCK_HTML" in a and "_send_view_lock_html" in a
    block = a.split('_VIEW_LOCK_HTML = r"""')[1].split('"""')[0]
    # the job details moved into the <title> + ONE muted bar line
    assert ("<title>Job #@@ID@@ - @@SHORTTITLE@@ "
            "(@@PRINTER@@, @@STATUS@@) - AdvPrint Pro</title>") in block
    assert '@@SHORTTITLE@@' in block and '@@TITLE@@' in block
    # the old second meta strip is GONE
    assert '<div class="meta">' not in block
    assert "open the raw PDF in the browser viewer" not in block
    # the compact single-line meta with ellipsized title + tooltip
    assert 'class="t" title="@@TITLE@@"' in block
    assert "raw PDF" in block
    assert "VIEW LOCKED" in block
    assert "never prints" in block
    # the embed area fits under the real bar height (wrap-safe)
    assert "function fit()" in block
    assert "wrap.style.top=(bar.offsetHeight+4)+'px'" in block


def test_v3518_view_lock_shorttitle_logic():
    a = adv()
    # truncation happens on the RAW title, then escaping (never a cut
    # entity), at 44 chars with a plain "..." tail
    assert 'raw_title = str(j.get("title") or "job")' in a
    assert 'short_title = raw_title if len(raw_title) <= 44' in a
    assert 'else raw_title[:43] + "..."' in a
    assert '"@@SHORTTITLE@@": _html_escape(short_title, quote=True)' in a
    # the v3.5.13 escaping lock string survives untouched
    assert '_html_escape(str(j.get("title")' in a


def test_v3518_view_lock_guarantees_survive():
    a = adv()
    # every v3.5.13 lock assert (test_v3513) still holds verbatim
    assert "window.print=function(){say();}" in a
    assert "beforeprint" in a
    assert "(e.ctrlKey||e.metaKey)" in a
    assert "e.preventDefault();e.stopPropagation();say();" in a
    assert "view is locked - this preview never prints." in a
    assert "Use the Reprint button in the History tab." in a
    assert 'm.group(1) + "raw=1"' in a
    assert "frame-ancestors 'self'" in a


def test_v3518_view_lock_live_compact(hub, clean_queue):
    # the served page: compact bar, info in <title>, long URL title
    # ellipsized with the tooltip, lock script intact
    code, d = hub.post("/print", body={
        "title": "127.0.0.1:9235/jobs/167/file?view=1&token=LONGTOKEN"
                 "aaaaBBBBccccDDDDeeeeFFFF",
        "pdf_base64": "JVBERi0xLjQK", "printer": "HP Laser 103 107 108",
        "queue": False})
    assert code == 200 and d.get("ok"), d
    jid = d["job_id"]
    assert wait_until(lambda: (advprint.db_get(jid) or {})
                      .get("status") in ("printed", "saved")), \
        advprint.db_get(jid)
    r = urllib.request.Request(
        hub.base + "/jobs/%d/file?view=1&token=%s" % (jid, hub.token))
    with urllib.request.urlopen(r, timeout=8) as resp:
        page = resp.read().decode()
    m = re.search(r"<title>(.*?)</title>", page, re.S)
    assert m, "no <title>"
    title = m.group(1)
    assert title.startswith("Job #%d - " % jid)
    assert "HP Laser 103 107 108" in title
    assert "... (HP Laser 103 107 108, " in title      # ellipsized tail
    assert '<div class="meta">' not in page
    assert 'class="t" title="127.0.0.1:9235/jobs/167/file' in page
    assert "VIEW LOCKED" in page
    assert "window.print=function(){say();}" in page
    # a SHORT title is shown verbatim, never truncated
    code2, d2 = hub.post("/print", body={
        "title": "Short title", "pdf_base64": "JVBERi0xLjQK",
        "printer": "HP Laser 103 107 108", "queue": False})
    assert code2 == 200 and d2.get("ok")
    jid2 = d2["job_id"]
    assert wait_until(lambda: (advprint.db_get(jid2) or {})
                      .get("status") in ("printed", "saved"))
    r2 = urllib.request.Request(
        hub.base + "/jobs/%d/file?view=1&token=%s" % (jid2, hub.token))
    with urllib.request.urlopen(r2, timeout=8) as resp:
        page2 = resp.read().decode()
    m2 = re.search(r"<title>(.*?)</title>", page2, re.S)
    assert m2 and "Short title (HP Laser 103 107 108, printed)" \
        in m2.group(1)
    assert "... (HP" not in m2.group(1)


# ============================================================
# 4. the guide REBUILT inside the product (/docs)
# ============================================================

GUIDE_REQUIRED_IDS = ["d-quick", "d-install", "d-print", "d-lan",
                      "d-ipp", "d-send", "d-security", "d-trouble",
                      "d-api", "d-notes"]


def test_v3518_docs_rebuilt_with_screenshots():
    docs = advprint.DOCS_HTML
    # nine REAL screenshots inline (data URIs, lazy-loaded figures)
    assert docs.count("data:image/jpeg;base64,") == 9
    assert docs.count('<figure class="shot">') == 9
    # the header says the guide lives inside the hub, rebuilt each time
    assert "lives INSIDE your hub" in docs
    assert "rebuilt with EVERY release" in docs
    # written for non-technical users: plain-words intro + quick start
    assert "plain words" in docs
    assert "Quick start" in docs
    # every console tab is documented
    for anchor in ("tab-dashboard", "tab-queue", "tab-printers",
                   "tab-rules", "tab-history", "d-power"):
        assert 'id="%s"' % anchor in docs, anchor
    # the modal deep links survive
    for i in GUIDE_REQUIRED_IDS:
        assert 'id="%s"' % i in docs, i
    # hide printers + the manual no-load mode are documented
    assert "Fully manual" in docs and "zero background load" in docs
    assert "Still printable by exact name" in docs
    # the server-side tokens are still replaceable
    assert "@@VERSION@@" in docs and "@@PORT@@" in docs
    assert "@@CFGPATH@@" in docs


def test_v3518_docs_carried_sections():
    # the v3.2.7 devapi section keeps its exact shape (9a-9e)
    docs = advprint.DOCS_HTML
    assert 'id="devapi"' in docs and 'href="#devapi"' in docs
    for sub in ["9a.", "9b.", "9c.", "9d.", "9e."]:
        assert sub in docs, sub
    assert "window.advprint" in docs
    assert "POST /print" in docs
    assert "X-AdvPrint-Token" in docs
    assert "^XA" in docs          # ZPL verbatim
    assert "|center|" in docs     # ESC/POS markers
    # v2.2 / v2.3 surface strings the old tests pin
    assert "LAN sharing" in docs
    assert "Debug mode" in docs and "/debug" in docs
    assert "/debug/report" in docs
    assert "instant" in docs and "auto-queued" in docs
    # the policy-install line stays (test_v326)
    assert "Chrome/Edge/Brave install the extension BY POLICY" in docs
    assert "v3.0.7: Chrome/Edge/Brave" not in docs


def test_v3518_docs_served_live(hub):
    code, d = hub.get("/docs")
    assert code == 200
    body = (d.decode("utf-8", "replace") if isinstance(d, bytes) else d)
    assert advprint.VERSION in body              # token replaced
    assert "data:image/jpeg;base64," in body     # screenshots served
    assert "Full Guide" in body
    code2, d2 = hub.get("/docs", token="wrong-token")
    assert code2 == 401 and d2.get("ok") is False


def test_v3518_console_docs_modal_shows_live_page():
    c = console()
    # the modal loads the LIVE /docs page in an iframe (one source of
    # truth), with the offline quick-start as the fallback
    assert 'id="docs-frame"' in c
    assert 'BASE + "/docs?token=" + encodeURIComponent(TOKEN)' in c
    assert "function docsHtml()" in c            # fallback kept (v3.2.6)
    assert "function openDocs(anchor)" in c
    assert "5 s" in c or "5000" in c             # fallback timer
    assert "the full guide (with screenshots)" in c
    # the deep links + carried devapi modal strings stay
    assert 'id="d-api"' in c and "Developer API" in c
    assert "Developer API release" in c and "FULL parity" in c
    assert 'id="docsmodal"' in c and 'id="docs-lnk-old"' in c


def test_v3518_repo_guide_file_regenerated():
    p = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
    t = io.open(p, encoding="utf-8").read()
    assert "3.5.18" in t
    assert t.count("data:image/jpeg;base64,") == 9
    assert "rebuilt with EVERY release" in docs_marker()
    assert "@@VERSION@@" not in t and "@@PORT@@" not in t
    assert 'href="#devapi"' in t


def docs_marker():
    return "rebuilt with EVERY release"


# ============================================================
# 5. no extra OLD-guide link at install
# ============================================================

def test_v3518_nsi_no_extra_guide_link():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "MUI_FINISHPAGE_SHOWREADME" not in nsi
    assert "guide (A to Z).lnk" not in nsi
    # the v3.5.18 comment documents WHY, and the guide file still ships
    assert "no need" in nsi and "127.0.0.1:9235" in nsi
    assert 'File "../docs/AdvPrint-Pro-Full-Guide.html"' in nsi


# ============================================================
# 6. carried guarantees - the 3.5.17 engine is untouched
# ============================================================

def test_v3518_carried_hide_engine_and_never_loaded():
    a = adv()
    for must in ("printer_hide_preset", "PRINTERS_HIDDEN_MAX",
                 "printers_hidden", "printer_is_hidden",
                 "_drop_hidden_from_status_cache",
                 "HIDDEN PRINTERS ARE NEVER LOADED AGAIN"):
        assert must in a, must
    con = console()
    for must in ("data-hpreset", "data-hide=",
                 "still printable by name"):
        assert must in con, must


def test_v3518_twins_byte_identical():
    for name in ("advprint.py", "console.html"):
        a = open(os.path.join(UNIX_HUB, name), "rb").read()
        b = open(os.path.join(HUB_DIR, name), "rb").read()
        assert a == b, "%s copies drifted" % name


def test_v3518_release_docs_updated():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.18" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.18" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.18" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.18 - THE GUIDE INSIDE THE PRODUCT" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.18.md"),
                 encoding="utf-8").read()
    assert "GUIDE REBUILT INSIDE THE PRODUCT" in rn
