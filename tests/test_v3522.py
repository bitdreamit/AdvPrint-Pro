"""v3.5.22 - ONE-UI CONSOLE FIXES - JOB HISTORY FILTER + OFFLINE CARD + DOCS IN EVERY TAB.

The owner asked (3.5.22):
  "fix Hub offline - retrying every 3 s ... when history filter any
   status then All status select it not show any more without relaod
   fullpage i think fileter has problem/bug. ... most importernt
   linkup docs ouwn section in all tab right div button of doc modal
   and modal bellow full guidepage. quick start guide modal alter
   some time it show old guide it also fixed needed. now 3.5.21 as
   base then update 3.5.22 give."

This file locks the v3.5.22 release:
  1. the version bump surface carries 3.5.22 (both twins),
  2. the console fixes wire level: bindHistoryFilters + the
     histStatus/histLimit IDs, the poll mirrors, the under-title
     subtitle CSS, the 17 data-docs buttons with per-tab anchors,
     the _docsGen generation guard + cache-busted iframe + the
     labelled built-in fallback,
  3. every carried guarantee (FAST PRINT, the IPP job status fix,
     the fresh guide, the finish page, the no-blink card, the hide
     engine) is untouched.
"""
import io
import os
import re

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
sys_path_added = False
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)

CONSOLE_PATHS = [os.path.join(HUB_DIR, "console.html"),
                 os.path.join(UNIX_HUB, "console.html")]
ADV_PATHS = [os.path.join(HUB_DIR, "advprint.py"),
             os.path.join(UNIX_HUB, "advprint.py")]


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.22)
# ============================================================

def test_v3522_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert V == re.search(r"\d+\.\d+\.\d+", vt).group(0), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3522_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (THE SIMPLE CONNECT' % V) in t
        # the release narrative names the ONE-UI fixes AND carries
        # the 3.5.21 FAST PRINT + 3.5.20 + 3.5.19 stories
        assert "ONE-UI CONSOLE FIXES" in t
        assert "THE HISTORY FILTER ANSWERS INSTANTLY" in t
        assert "bindHistoryFilters" in t
        assert "DOCS IN EVERY TAB" in t
        assert "THE QUICK-START GUIDE NEVER GOES STALE" in t
        assert "_docsGen" in t
        assert "CARRIED FROM v3.5.21 UNCHANGED" in t
        assert "FAST PRINT" in t                       # 3.5.21 carried
        assert "SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT" in t
        assert "WARN-AND-GO STATUS MAP" in t
        assert "hold_grace_seconds" in t
        assert "printer_ready_fast" in t
        assert "retry_base_seconds" in t
        assert ".fastprint-migrated-3521" in t
        assert "THE IPP JOB STATUS FIX" in t           # 3.5.20 carried
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE SENDER DEVICE SEES THE PRINT FINISH" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t    # 3.5.19 carried
        assert "INSTALL FINISH PAGE 1-RUN 2-OPEN-THE-GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t             # 3.5.18 carried
        assert "COMPACT LOCKED PREVIEW" in t
        assert "HIDE PRINTERS" in t                    # 3.5.17 carried
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t                # v3.5.13 carried


def test_v3522_extension_surface():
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


def test_v3522_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3522_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.22", "3.5.21", "3.5.20", "3.5.19", "3.5.18",
                  "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    # the 1-Run 2-Open-the-guide finish page stays
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.22" not in ctl


def test_v3522_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.22 - ONE-UI CONSOLE FIXES" in ch
    assert "## v3.5.21 - FAST PRINT" in ch                  # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.22 (ONE-UI console fixes" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.22 - ONE-UI CONSOLE FIXES" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.22 - ONE-UI CONSOLE FIXES" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.22.md"),
                 encoding="utf-8").read()
    assert "ONE-UI CONSOLE FIXES" in rn
    assert "DOCS IN EVERY TAB" in rn
    assert "_docsGen" in rn
    assert "bindHistoryFilters" in rn


def test_v3522_build_all_header_step19():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba
    assert "18. v3.5.21 FAST PRINT" in ba            # older kept
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. THE HISTORY FILTER ANSWERS INSTANTLY (wire level)
# ============================================================

DOC_ANCHORS = {
    "p-dashboard": "tab-dashboard", "p-queue": "tab-queue",
    "p-history": "tab-history", "p-printers": "tab-printers",
    "p-lan": "d-lan", "p-connections": "d-lan", "p-hub": "d-power",
    "p-dropzone": "d-quick", "p-rules": "tab-rules", "p-power": "d-power",
    "p-browser": "d-power", "p-extension": "d-install",
    "p-debug": "d-trouble", "p-audit": "d-power", "p-logs": "d-trouble",
    "p-settings": "d-power", "p-about": "start",
}


def _panel_of(console, pid):
    m = re.search(r'<section class="panel[^"]*" id="%s">' % pid, console)
    assert m, "panel %s missing" % pid
    end = console.index("</section>", m.end())
    return console[m.start():end]


def test_v3522_history_filter_binds():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the IDs exist in the markup
        assert 'id="histStatus"' in t
        assert 'id="histLimit"' in t
        # the binder exists and is wired at boot
        assert "function bindHistoryFilters()" in t
        assert "bindHistoryFilters();" in t
        # the binder guards double-binding
        assert 'st.dataset.bound = "1"' in t
        # the render reads the selects by ID (positional fallback kept)
        assert 'var stSel = $("histStatus") ||' in t
        assert 'var limSel = $("histLimit") ||' in t
        # every control re-renders through renderJobs(lastJobs)
        assert "function re(){ renderJobs(lastJobs); }" in t
        # the PRISTINE TEMPLATE CACHE - the "no history yet" placeholder
        # (which wipes its checkbox cell) can never become the next row
        # template and kill every later render (the owner's dead-table
        # bug: filter any status -> All statuses -> rows gone until a
        # full page reload)
        assert "var _histRowTmpl = null, _queueRowTmpl = null;" in t
        assert "var htmpl = _histRowTmpl;" in t
        assert "var tmpl = _queueRowTmpl;" in t
        # the checkbox access in the history render is guarded
        assert "var hcb = td[0] && td[0].firstElementChild;" in t
        assert 'if (!_histRowTmpl && tr.querySelector' \
               "('td input[type=\"checkbox\"]'))" in t


def test_v3522_poll_mirrors():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ("var _lastStats = null, _lastQueue = null, "
                "_lastPrinters = null, _lastCfg = null;") in t
        # the secondary endpoints soft-fail; /health + /jobs stay required
        assert 'await api("/stats").catch' in t
        assert 'await api("/queue").catch' in t
        assert 'await api("/printers").catch' in t
        assert 'await api("/audit?limit=60").catch' in t
        assert 'await api("/config").catch' in t
        assert 'var h = await api("/health");' in t
        assert 'var jobs = (await api("/jobs?limit=120")).jobs || [];' in t


def test_v3522_subtitle_under_title_css():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the sub takes its OWN line under the title, in every tab
        assert ".p-head .sub{font-size:12px;color:var(--muted);" \
               "order:3;flex-basis:100%}" in t
        assert ".p-head .right{margin-left:auto;display:flex;gap:8px;" \
               "order:2}" in t


def test_v3522_docs_in_every_tab():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert t.count('data-docs="') == 18   # v3.5.27: + the Fleet tab
        for pid, anchor in DOC_ANCHORS.items():
            seg = _panel_of(t, pid)
            assert ('data-docs="%s"' % anchor) in seg, \
                "%s: expected anchor %s" % (pid, anchor)
        # the delegation opens the modal with the tab's own title
        assert 'var db = t.closest && t.closest("[data-docs]");' in t
        assert 'openDocs(db.getAttribute("data-docs")' in t


def test_v3522_quick_start_never_stale():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the generation guard
        assert "var _docsGen = 0;" in t
        assert "var gen = ++_docsGen;" in t
        assert "if (gen !== _docsGen) return;" in t
        # the cache-busted live URL
        assert '"&_=" + Date.now()' in t
        assert '"&v=" + encodeURIComponent(BOOT.version || "")' in t
        # the guide scrolls the tab's OWN section into view after the
        # layout settles (the raw #fragment jump lands short once the
        # guide's fonts / inline screenshots grow the page)
        assert "el2.scrollIntoView({ block: \"start\" });" in t
        assert "[400, 900, 1600, 2500].forEach(function(ms){" in t
        # the labelled built-in fallback + the longer window
        assert "built-in quick start" in t
        assert "}, 8000);" in t


def test_v3522_console_embedded_in_engine():
    t = adv()
    assert t.count('data-docs="') == 18   # v3.5.27: + the Fleet tab
    assert 'id="histStatus"' in t
    assert "bindHistoryFilters();" in t
    assert "var _docsGen = 0;" in t


# ============================================================
# 3. the carried guarantees (nothing regressed)
# ============================================================

def test_v3522_carried_console_surfaces():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # v3.5.18: the no-blink hidden card
        assert "var _lastHiddenKey = null;" in t
        # v3.5.13: the history refresh button + date filters
        assert 'id="histRefresh"' in t
        assert 'id="histFrom"' in t and 'id="histTo"' in t


def test_v3522_guide_carries_fast_print_and_stays_version_free():
    docs = advprint.DOCS_HTML
    assert "Fast printing built in" in docs
    assert "hold_grace_seconds" in docs
    # the guide stays VERSION-FREE (the owner's standing order)
    assert not re.findall(r"3\.5\.\d", docs)
    # the guide sections every Docs button points at still exist
    for anchor in set(DOC_ANCHORS.values()):
        assert ('id="%s"' % anchor) in docs, anchor
