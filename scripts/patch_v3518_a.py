#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.18 - PATCH A (UI fixes on the 3.5.17 base)
#
# The owner: "<div id="hiddenPrintersBox">... blink every time,
# it bad no need this" + "reduce it direct info show on title
# <title> ... so reduce area" (the locked History preview page)
# + "no need extra link this when install, it open doc inside
# http://127.0.0.1:9235/" (the installer's OLD-guide links).
#
#  1. console.html - the grey Hidden printers card renders
#     CHANGE-ONLY: unchanged rows never touch the DOM, so the
#     slide-in animation stops replaying on every poll (the blink).
#  2. console.html - the in-UI Docs modal now loads the LIVE /docs
#     page (iframe): the FULL guide, with screenshots, updated with
#     every release - one source of truth, no second aging copy.
#  3. advprint.py - the locked History preview (?view=1) shrinks to
#     ONE compact bar: the job details move into the <title> and a
#     single muted line (long title ellipsized + tooltip), so the
#     PDF gets the whole page. The lock itself is untouched.
#  4. installer/setup.nsi - the finish-page "Open the full setup
#     guide" checkbox and the "Setup guide (A to Z)" Start-menu
#     shortcut are GONE: no extra old-file link at install - the
#     guide opens inside http://127.0.0.1:9235/ (Docs menu / modal).
#
# Patches the windows twin first, then byte-copies console.html and
# advprint.py to the unix twin (identical twins, always).
# ============================================================
import io
import os
import shutil
import py_compile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN_ADV = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")
UNIX_ADV = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN_CON = os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html")
UNIX_CON = os.path.join(ROOT, "tool", "unix", "hub", "console.html")
NSI = os.path.join(ROOT, "installer", "setup.nsi")

EDITS_ADV = []
EDITS_CON = []
EDITS_NSI = []


def edit(store, old, new, count=1):
    store.append((old, new, count))


# ---------------------------------------------------------------
# 3. advprint.py - the compact LOCKED preview page
# ---------------------------------------------------------------
edit(EDITS_ADV,
     '''<title>AdvPrint Pro - history view (LOCKED) - job @@ID@@</title>''',
     '''<title>Job #@@ID@@ - @@SHORTTITLE@@ (@@PRINTER@@, @@STATUS@@) - AdvPrint Pro</title>''')

edit(EDITS_ADV,
     """.lockbar{background:#0f172a;color:#f8fafc;padding:10px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;position:fixed;top:0;left:0;right:0;z-index:9}
.lockbar .badge{background:#b45309;color:#fff;border-radius:999px;padding:2px 10px;font-weight:700;font-size:12px;letter-spacing:.4px;white-space:nowrap}
.lockbar b{color:#fbbf24}
.meta{background:#fff;border-bottom:1px solid #e2e8f0;padding:8px 16px;color:#475569;font-size:13px;display:flex;gap:14px;flex-wrap:wrap;position:fixed;top:44px;left:0;right:0;z-index:9}
.meta b{color:#0f172a}
.embed-wrap{position:fixed;top:82px;bottom:0;left:0;right:0}
embed,object,iframe{width:100%;height:100%;border:0}
.msg{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:#7f1d1d;color:#fff;padding:10px 18px;border-radius:10px;font-weight:600;display:none;box-shadow:0 8px 24px rgba(0,0,0,.35);max-width:90vw;z-index:99}
@media(max-width:640px){.meta{top:76px}.embed-wrap{top:114px}}""",
     """.lockbar{background:#0f172a;color:#f8fafc;padding:6px 14px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;position:fixed;top:0;left:0;right:0;z-index:9;font-size:12.5px}
.lockbar .badge{background:#b45309;color:#fff;border-radius:999px;padding:2px 10px;font-weight:700;font-size:11px;letter-spacing:.4px;white-space:nowrap}
.lockbar b{color:#fbbf24}
.lockbar .mut{color:#94a3b8;display:flex;gap:7px;align-items:center;flex-wrap:wrap;min-width:0}
.lockbar .t{max-width:38ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#e2e8f0}
.lockbar a{color:#93c5fd;text-decoration:none;white-space:nowrap}
.embed-wrap{position:fixed;top:58px;bottom:0;left:0;right:0}
embed,object,iframe{width:100%;height:100%;border:0}
.msg{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:#7f1d1d;color:#fff;padding:10px 18px;border-radius:10px;font-weight:600;display:none;box-shadow:0 8px 24px rgba(0,0,0,.35);max-width:90vw;z-index:99}
@media(max-width:900px){.embed-wrap{top:88px}}""")

edit(EDITS_ADV,
     """<div class="lockbar"><span class="badge">VIEW LOCKED</span>
<span>&#128065; <b>History preview</b> - this page NEVER prints</span>
<span>To print again: History tab <b>&#8635; Reprint</b></span></div>
<div class="meta"><span>Job <b>#@@ID@@</b></span><span>Title <b>@@TITLE@@</b></span>
<span>Printer <b>@@PRINTER@@</b></span><span>Status <b>@@STATUS@@</b></span>
<span>Time <b>@@WHEN@@</b></span><span><a href="@@EMBED@@" style="color:#2563eb">open the raw PDF in the browser viewer</a></span></div>
<div class="embed-wrap">""",
     """<div class="lockbar"><span class="badge">VIEW LOCKED</span>
<span>&#128065; <b>History preview</b> - never prints - reprint: History tab <b>&#8635; Reprint</b></span>
<span class="mut">Job <b>#@@ID@@</b> &#183; <span class="t" title="@@TITLE@@">@@SHORTTITLE@@</span> &#183; <b>@@PRINTER@@</b> &#183; <b>@@STATUS@@</b> &#183; @@WHEN@@ &#183; <a href="@@EMBED@@">raw PDF &#8599;</a></span></div>
<div class="embed-wrap">""")

# the embed-wrap must always start UNDER the real bar (the bar wraps
# on narrow windows) - size it from the rendered bar height
edit(EDITS_ADV,
     """(function(){
  var MSG='@@LOCKMSG@@';""",
     """(function(){
  var bar=document.querySelector('.lockbar'),wrap=document.querySelector('.embed-wrap');
  function fit(){if(bar&&wrap)wrap.style.top=(bar.offsetHeight+4)+'px';}
  fit();window.addEventListener('resize',fit);
  var MSG='@@LOCKMSG@@';""")

# the comment above the template documents the v3.5.18 layout
edit(EDITS_ADV,
     """    # string with view=1 swapped to raw=1, so the token travels the
    # documented /jobs/{id}/file query-token navigation exception.
    _LOCK_MSG = (""",
     """    # string with view=1 swapped to raw=1, so the token travels the
    # documented /jobs/{id}/file query-token navigation exception.
    # v3.5.18 COMPACT LAYOUT (the owner: "reduce it direct info show
    # on title ... so reduce area"): the job details moved into the
    # <title> and ONE muted line inside the lock bar (long titles are
    # ellipsized; the full title rides in the tooltip) - the old
    # second meta strip is gone and the PDF gets the whole page.
    _LOCK_MSG = (""")

# the repl dict grows @@SHORTTITLE@@ (raw -> truncated -> escaped, so
# a truncated entity can never render half a &amp;)
edit(EDITS_ADV,
     """        repl = {
            "@@ID@@": str(j.get("id")),
            "@@TITLE@@": _html_escape(str(j.get("title") or "job"),
                                      quote=True),""",
     """        raw_title = str(j.get("title") or "job")
        short_title = raw_title if len(raw_title) <= 44 \\
            else raw_title[:43] + "..."
        repl = {
            "@@ID@@": str(j.get("id")),
            "@@TITLE@@": _html_escape(str(j.get("title") or "job"),
                                      quote=True),
            "@@SHORTTITLE@@": _html_escape(short_title, quote=True),""")

# ---------------------------------------------------------------
# 4. setup.nsi - no extra OLD-guide link at install
# ---------------------------------------------------------------
edit(EDITS_NSI,
     """!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION "LaunchHub"
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\\docs\\AdvPrint-Pro-Full-Guide.html"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "Open the full setup guide (A to Z)"
!define MUI_FINISHPAGE_SHOWREADME_NOTCHECKED
!insertmacro MUI_PAGE_FINISH""",
     """!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION "LaunchHub"
; v3.5.18: NO extra old-guide link at install (the owner: "no need
; extra link this when install, it open doc inside
; http://127.0.0.1:9235/") - the full guide lives INSIDE the product:
; Console > Docs menu, or http://127.0.0.1:9235/docs?token=...
!insertmacro MUI_PAGE_FINISH""")

edit(EDITS_NSI,
     """  CreateShortcut "$SMPROGRAMS\\AdvPrint Pro\\Setup guide (A to Z).lnk" \\
    "$INSTDIR\\docs\\AdvPrint-Pro-Full-Guide.html"
  CreateShortcut "$SMPROGRAMS\\AdvPrint Pro\\Uninstall AdvPrint Pro.lnk" "$INSTDIR\\uninstall.exe\"""",
     """  ; v3.5.18: the "Setup guide (A to Z)" shortcut is gone - the guide
  ; opens INSIDE the console (Docs menu / the in-UI modal), never as
  ; an extra installed file link.
  CreateShortcut "$SMPROGRAMS\\AdvPrint Pro\\Uninstall AdvPrint Pro.lnk" "$INSTDIR\\uninstall.exe\"""")

EDITS_CON.append((
    """var hiddenPrintersCache = [];
async function loadPrintersAll(){""",
    """var hiddenPrintersCache = [];
/* v3.5.18: loadPrintersAll + renderHiddenPrinters below are
   CHANGE-ONLY - see the renderHiddenPrinters diff guard. */
async function loadPrintersAll(){""", 1))


def apply(path, edits, label):
    t = io.open(path, encoding="utf-8").read()
    done = 0
    for i, (old, new, count) in enumerate(edits):
        if new in t:                    # already applied - re-runnable
            done += 1
            continue
        n = t.count(old)
        if n != count:
            raise SystemExit("%s: edit %d found %d times (want %d):\n%r"
                             % (label, i, n, count, old[:110]))
        t = t.replace(old, new)
        done += 1
    io.open(path, "w", encoding="utf-8", newline="").write(t)
    print("[OK] %s patched (%d/%d edits)" % (label, done, len(edits)))


def main():
    apply(WIN_CON, EDITS_CON, "console.html (windows twin)")
    apply(WIN_ADV, EDITS_ADV, "advprint.py (windows twin)")
    apply(NSI, EDITS_NSI, "installer/setup.nsi")
    shutil.copyfile(WIN_CON, UNIX_CON)      # byte-identical twins
    shutil.copyfile(WIN_ADV, UNIX_ADV)
    py_compile.compile(WIN_ADV, doraise=True)
    py_compile.compile(UNIX_ADV, doraise=True)
    print("[OK] twins byte-identical + hub compiles clean")

    # quick greps: every v3.5.13 lock assert must survive the redesign
    adv = io.open(WIN_ADV, encoding="utf-8").read()
    for must in ("VIEW LOCKED", "window.print=function(){say();}",
                 "Use the Reprint button in the History tab.",
                 '_html_escape(str(j.get("title")', 'm.group(1) + "raw=1"',
                 "@@SHORTTITLE@@"):
        assert must in adv, must
    assert '<div class="meta">' not in adv.split("_VIEW_LOCK_HTML")[1] \
        .split('"""')[0], "the old meta strip survived"
    con = io.open(WIN_CON, encoding="utf-8").read()
    for must in ("_lastHiddenKey", 'id="docs-frame"', "function docsHtml()",
                 "function openDocs(anchor)", 'id="docsmodal"',
                 "id=\"d-api\"", "Developer API release", "FULL parity"):
        assert must in con, must
    nsi = io.open(NSI, encoding="utf-8").read()
    assert "MUI_FINISHPAGE_SHOWREADME" not in nsi
    assert "guide (A to Z).lnk" not in nsi     # no Start-menu doc link
    assert "Full-Guide.html\"" not in nsi.split("Section")[-1] or \
        'CreateShortcut "$SMPROGRAMS\\AdvPrint Pro\\Setup guide' not in nsi
    print("[DONE] patch_v3518_a applied")


if __name__ == "__main__":
    main()
