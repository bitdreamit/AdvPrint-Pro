r"""v3.5.19 - THE MODERN VERSION-FREE GUIDE + INSTALL FINISH PAGE
1-RUN 2-OPEN-THE-GUIDE.

The owner asked (3.5.19):
  - the guide should use the modern design "ui doc like this modarn
    design in guide you can designed like this or more beter";
  - "no version related info needed fresh document (Hide - v3.5.17:
    no need like this) more profetional";
  - "when install complate 1.run 2.open doc goes
    http://127.0.0.1:9235/docs details";
  - "update 3.5.18 to 3.5.19".

This file locks the v3.5.19 release:
  1. the version bump surface carries 3.5.19,
  2. /docs is the owner's MODERN design (gradient hero, glass top
     bar, start cards, About panel, collapsible address grid,
     window-framed screenshots, section rail, pager) AND a FRESH,
     VERSION-FREE document (no version badge/title, no release talk,
     no "(v3.5.x)" annotations, NO release-notes section; the
     DOCS_SLUGS release-notes entry is gone so /docs/release-notes
     answers the friendly 404),
  3. the setup finish page IS the install-complete flow: 1. Run
     AdvPrint Pro + 2. Open the full guide at
     http://127.0.0.1:9235/docs (both ticked by default),
  4. the console matches the fresh guide (About panel without the
     stale Release notes button, fallback without version notes),
  5. every carried guarantee (no-blink card, compact locked preview,
     hide engine, per-section addresses) is untouched.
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

# v3.5.20: the carried release test follows the CURRENT version
# (read from VERSION.txt) - the feature locks below stay pinned.
V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)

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
# 1. the version bump surface (3.5.19)
# ============================================================

def test_v3519_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\d+\.\d+\.\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3519_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'VERSION = "%s"' % V in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t
        # v3.5.20: the narrative is rebuilt every release - these pins
        # follow the CURRENT intro (the features stay locked below)
        assert "THE IPP JOB STATUS FIX" in t          # v3.5.20 head
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t   # 3.5.19 carried
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t            # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t
        assert "THE GUIDE REBUILT INSIDE THE PRODUCT" in t
        assert "HIDE PRINTERS" in t                   # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t               # v3.5.13 carried


def test_v3519_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert '"version": "%s"' % V in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert 'var _apVerFallback = "%s";' % V in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert ("· v%s" % V) in opts


def test_v3519_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3519_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.18", "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.18" not in ctl


def test_v3519_build_all_header_step16():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba   # older kept
    assert "14. v3.5.17 HIDE PRINTERS" in ba          # older kept
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. the guide is the MODERN design AND version-free
# ============================================================

def test_v3519_docs_modern_design():
    docs = advprint.DOCS_HTML
    # the owner's modern design surfaces
    for must in ('class="badge"',            # hero badge
                 'class="hero-art"',         # the product illustration
                 'class="scard"',            # the start-here cards
                 'class="topbar"',           # the glass top bar
                 'class="crumb"',            # the breadcrumb
                 'class="about"',            # the About-this-guide panel
                 '<details class="addr">',   # collapsible address grid
                 'class="hero-art"'):
        assert must in docs, must
    # window-framed screenshots (traffic-light chrome) + pager + rail
    assert "figure.shot::before" in docs
    assert ".pg.next" in docs
    assert 'class="rail"' in docs
    # eighteen REAL screenshots still inline
    assert docs.count("data:image/jpeg;base64,") == 18
    assert docs.count('<figure class="shot">') == 18
    # the copy-address chips + the address cards grid survive
    assert "tocgrid" in docs and "tocard" in docs
    assert 'class="slk"' in docs


def test_v3519_docs_version_free():
    # the owner: "no version related info needed fresh document
    # (Hide - v3.5.17: no need like this) more profetional"
    docs = advprint.DOCS_HTML
    assert not re.search(r"3\.5\.\d", docs), "a version number leaked"
    assert not re.search(r"v3\.5", docs)
    assert not re.search(r"[Vv]ersion 3\.", docs)
    assert "EVERY release" not in docs           # no release talk
    assert "release-notes" not in docs           # no notes slug
    assert "d-notes" not in docs                 # no notes anchor
    assert "<title>AdvPrint Pro - Full Guide</title>" in docs
    assert 'class="badge">Official guide</span>' in docs
    assert "<small>The complete guide</small>" in docs
    assert "<footer>AdvPrint Pro &#183; by Bit Dream IT" in docs
    # the Hide button entry carries NO version tag any more
    assert "<b>Hide</b> &#8212; removes the noise printers" in docs
    assert 'chip info">v3.5' not in docs
    # the hidden-card story reads without version parentheticals
    assert "only when the list really changes &#8212; no blinking" in docs
    assert "compact page that shows the stored PDF" in docs
    assert "<b>Hidden printers are not advertised</b>:" in docs
    # the About panel keeps the inside-the-product sentence
    assert "lives INSIDE your hub" in docs
    # no version token at all - the fresh guide is evergreen
    assert "@@VERSION@@" not in docs
    # the per-machine tokens stay (v3.5.23 DOMAIN MODE added the
    # domain-form examples -> the @@PORT@@ count grew, the floor is
    # what the feature locks care about)
    assert docs.count("@@PORT@@") >= 31
    assert docs.count("@@CFGPATH@@") == 2


def test_v3519_docs_sections_and_slug_map():
    docs = advprint.DOCS_HTML
    # 10 sections, every one at its own address
    for slug in ("what-is", "quick-start", "console", "dashboard",
                 "queue", "printers", "hide-printers", "rules",
                 "history", "lan-sharing", "extension", "printing-modes",
                 "ipp", "windows-11", "windows-10", "macos", "linux",
                 "android", "iphone", "per-printer-queues",
                 "send-portal", "security", "troubleshooting", "api",
                 "files"):
        assert 'data-slug="%s"' % slug in docs, slug
    assert 'data-slug="release-notes"' not in docs
    for anchor in ("start", "d-quick", "d-console", "d-print", "d-ipp",
                   "d-send", "d-security", "d-trouble", "d-api", "files",
                   "d-hide", "tab-rules", "tab-history", "d-lan",
                   "d-install", "d-power", "devapi", "ipp-find",
                   "ipp-win11", "ipp-win10", "ipp-mac", "ipp-linux",
                   "ipp-android", "ipp-ios", "ipp-queues"):
        assert 'id="%s"' % anchor in docs, anchor
    assert 'id="d-notes"' not in docs
    # the slug map lost the release-notes entry too
    assert "release-notes" not in advprint.DOCS_SLUGS
    assert "d-notes" not in advprint.DOCS_SLUGS.values()
    for slug, anchor in (("what-is", "start"),
                         ("lan-sharing", "d-lan"),
                         ("windows-11", "ipp-win11"),
                         ("android", "ipp-android"),
                         ("rules", "tab-rules"),
                         ("quick-start", "d-quick"),
                         ("api", "d-api"),
                         ("files", "files")):
        assert advprint.DOCS_SLUGS.get(slug) == anchor, slug
    assert "d-lan" in advprint.DOCS_IDS
    assert "tab-rules" in advprint.DOCS_IDS


def test_v3519_docs_connect_walkthrough_and_examples():
    docs = advprint.DOCS_HTML
    assert 'id="ipp-find"' in docs
    assert "COPY" in docs and "QR" in docs
    assert "Bluetooth &amp; devices" in docs
    assert "Printers &amp; scanners" in docs
    assert "Add manually" in docs and "IPP Device" in docs
    assert "Microsoft IPP Class Driver" in docs
    # v3.5.23: the guide teaches the ipp:// paste form the OS
    # add-printer boxes accept (the owner: "doc ipp:// but in doc it
    # show httpp:// that not work ipp")
    assert "ipp://192.168.1.10:@@PORT@@/ipp/print" in docs
    assert "The printer that I want isn't listed" in docs
    assert "Printers &amp; Scanners" in docs and "Protocol" in docs
    assert "Enter device URI" in docs and "localhost:631" in docs
    assert "Default Print Service" in docs and "Add by IP address" in docs
    assert "ipp://192.168.1.10:631/ipp/print" in docs
    assert "AirPrint" in docs and "Select Printer" in docs
    assert "/ipp/print/hp-laser-103-107-108" in docs
    assert "Standard TCP/IP port" in docs and "9100" in docs
    assert "connect checklist" in docs.lower()
    assert "Hidden printers are not advertised" in docs
    # a worked EXAMPLE box on every section
    assert docs.count('class="ex"') == 26
    # the carried devapi + v2.x surfaces
    assert 'id="devapi"' in docs and 'href="#devapi"' in docs
    for sub in ("9a.", "9b.", "9c.", "9d.", "9e."):
        assert sub in docs, sub
    assert "window.advprint" in docs and "POST /print" in docs
    assert "X-AdvPrint-Token" in docs
    assert "^XA" in docs and "|center|" in docs
    assert "LAN sharing" in docs
    assert "Debug mode" in docs and "/debug/report" in docs
    assert "instant" in docs and "auto-queued" in docs
    assert "Chrome/Edge/Brave install the extension BY POLICY" in docs
    assert "v3.0.7: Chrome/Edge/Brave" not in docs


def test_v3519_docs_quickstart_documents_the_install_flow():
    docs = advprint.DOCS_HTML
    # the owner: "when install complate 1.run 2.open doc goes
    # http://127.0.0.1:9235/docs"
    assert "When Setup finishes, leave" in docs
    assert "<b>1. Run</b>" in docs and "<b>2. Open the guide</b>" in docs
    assert "http://127.0.0.1:@@PORT@@" in docs
    # the section-address story stays documented
    assert "/docs/windows-11" in docs and "/content/" in docs
    assert "http://127.0.0.1:@@PORT@@/docs/windows-11" in docs


def test_v3519_repo_guide_file():
    p = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
    t = io.open(p, encoding="utf-8").read()
    assert not re.search(r"3\.5\.\d", t)
    assert "<title>AdvPrint Pro - Full Guide</title>" in t
    assert t.count("data:image/jpeg;base64,") == 18
    assert "@@PORT@@" not in t and "@@CFGPATH@@" not in t
    assert "@@VERSION@@" not in t
    assert "http://127.0.0.1:9235/docs" in t          # baked port
    assert "C:\\Users\\<you>\\.advprint\\config.json" in t
    assert 'href="#devapi"' in t


# ============================================================
# 3. the installer finish flow: 1. Run  2. Open the guide
# ============================================================

def test_v3519_nsi_finish_flow():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    # step 1 - run the hub
    assert "!define MUI_FINISHPAGE_RUN" in nsi
    assert '!define MUI_FINISHPAGE_RUN_FUNCTION "LaunchHub"' in nsi
    assert 'MUI_FINISHPAGE_RUN_TEXT "1. Run AdvPrint Pro (start the print hub)"' \
        in nsi
    # step 2 - open the guide the hub serves
    assert "!define MUI_FINISHPAGE_SHOWREADME" in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    assert '!define MUI_FINISHPAGE_SHOWREADME_FUNCTION "OpenGuide"' in nsi
    assert "Function OpenGuide" in nsi
    assert "Sleep 3000" in nsi          # let the hub bind the port
    assert 'ExecShell "open" "http://127.0.0.1:9235/docs"' in nsi
    # still no extra installed old-file link
    assert "guide (A to Z).lnk" not in nsi
    assert 'File "../docs/AdvPrint-Pro-Full-Guide.html"' in nsi


# ============================================================
# 4. the console matches the fresh guide
# ============================================================

def test_v3519_console_no_release_notes_surface():
    c = console()
    assert 'Release notes</button>' not in c
    assert 'openDocs("d-notes")' not in c
    assert 'id="d-notes"' not in c
    assert '<h3 id="d-notes">' not in c
    # the Docs button + the live iframe modal stay
    assert '<button class="btn small">Docs</button>' in c
    assert 'if (t === "Docs") b.onclick = function(){ openDocs(); };' in c
    assert 'id="docs-frame"' in c
    assert 'id="docsmodal"' in c and 'id="docs-lnk-old"' in c
    assert "function docsHtml()" in c and "function openDocs(anchor" in c
    # the offline fallback keeps the API coverage, without the notes
    assert "window.advprint" in c and "X-AdvPrint-Token" in c
    assert 'id="d-api"' in c and "Developer API" in c
    for p in CONSOLE_PATHS:
        assert 'id="d-notes"' not in io.open(p, encoding="utf-8").read()


# ============================================================
# 5. live hub surfaces
# ============================================================

def test_v3519_docs_served_live(hub):
    code, d = hub.get("/docs")
    assert code == 200
    body = (d.decode("utf-8", "replace") if isinstance(d, bytes) else d)
    # the fresh guide is version-free - the hub version must NOT be
    # stamped into the page any more
    assert advprint.VERSION not in body
    assert "<title>AdvPrint Pro - Full Guide</title>" in body
    assert 'class="badge">Official guide</span>' in body
    assert "data:image/jpeg;base64," in body     # screenshots served
    assert 'class="scard"' in body               # modern design served
    code2, d2 = hub.get("/docs", token="wrong-token")
    assert code2 == 401 and d2.get("ok") is False


def test_v3519_docs_deep_links_and_404(hub):
    code, d = hub.get("/docs/lan-sharing")
    assert code == 200
    body = (d.decode("utf-8", "replace") if isinstance(d, bytes) else d)
    assert 'id="d-lan"' in body and "doc-flash" in body
    code2, d2 = hub.get("/content/windows-11")
    assert code2 == 200
    b2 = (d2.decode("utf-8", "replace") if isinstance(d2, bytes) else d2)
    assert 'id="ipp-win11"' in b2 and "IPP Device" in b2
    for slug in ("windows-10", "macos", "linux", "android", "iphone",
                 "ipp", "rules", "quick-start", "api", "troubleshooting",
                 "hide-printers", "files"):
        c, _ = hub.get("/docs/%s" % slug)
        assert c == 200, slug
    # the removed section answers the friendly 404 like any typo
    code3, d3 = hub.get("/docs/release-notes")
    assert code3 == 404
    b3 = (d3.decode("utf-8", "replace") if isinstance(d3, bytes) else d3)
    assert "no such guide section" in b3.lower()
    assert "/docs/release-notes" in b3           # listed as INVALID? no -
    # the 404 lists the VALID addresses only
    assert "/docs/lan-sharing" in b3
    code4, d4 = hub.get("/docs/not-a-real-section")
    assert code4 == 404
    b4 = (d4.decode("utf-8", "replace") if isinstance(d4, bytes) else d4)
    assert "not-a-real-section" in b4
    assert advprint.VERSION in b4                # hub chrome keeps it


def test_v3519_docs_deep_link_auth(hub):
    code, d = hub.get("/docs/lan-sharing", token="wrong-token")
    assert code == 401 and d.get("ok") is False
    code2, d2 = hub.get("/content/rules", token="wrong-token")
    assert code2 == 401 and d2.get("ok") is False


def test_v3519_carried_view_lock_and_hide_engine(hub, clean_queue):
    # the compact locked preview still answers (?view=1)
    code, d = hub.post("/print", body={
        "title": "v3519 lock check", "pdf_base64": "JVBERi0xLjQK",
        "printer": "HP Laser 103 107 108", "queue": False})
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
    assert m and m.group(1).startswith("Job #%d - " % jid)
    assert '<div class="meta">' not in page
    assert "window.print=function(){say();}" in page
    # the change-only hidden-card guard + the hide engine strings
    c = console()
    assert "var _lastHiddenKey = null;" in c
    assert ("if (key === _lastHiddenKey && "
            'box.style.display !== "none") return;') in c
    assert 'id="hiddenPrintersBox"' in c
    assert "Hide common virtuals (PDF / XPS / OneNote / Fax)" in c
    a = adv()
    for must in ("printer_hide_preset", "PRINTERS_HIDDEN_MAX",
                 "printers_hidden", "printer_is_hidden",
                 "_drop_hidden_from_status_cache",
                 "HIDDEN PRINTERS ARE NEVER LOADED AGAIN"):
        assert must in a, must


def test_v3519_twins_byte_identical():
    for name in ("advprint.py", "console.html"):
        a = open(os.path.join(UNIX_HUB, name), "rb").read()
        b = open(os.path.join(HUB_DIR, name), "rb").read()
        assert a == b, "%s copies drifted" % name


# ============================================================
# 6. the release docs
# ============================================================

def test_v3519_release_docs_updated():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.19 - THE MODERN VERSION-FREE GUIDE" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.19" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.19" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.19 - THE MODERN VERSION-FREE GUIDE" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.19.md"),
                 encoding="utf-8").read()
    assert "MODERN VERSION-FREE GUIDE" in rn
    assert "1-run 2-open-doc" in rn or "1. Run, 2. Open the guide" in rn
    # the fresh-guide template + builder ship in the tree
    tpl = os.path.join(ROOT, "scripts", "v3519_guide_template.html")
    assert os.path.exists(tpl)
    tb = io.open(tpl, encoding="utf-8").read()
    assert not re.search(r"3\.5\.\d", tb)
    # v3.5.25: +1 token - the ZIP-way install line carries @@PORT@@ too
    assert tb.count("@@PORT@@") == 37 and tb.count("@@CFGPATH@@") == 2
    for s in ("scripts/build_guide_3519.py", "scripts/smoke_v3519.py",
              "scripts/bump_3519.py"):
        assert os.path.exists(os.path.join(ROOT, *s.split("/"))), s
