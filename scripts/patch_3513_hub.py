#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.13 - HUB PATCH (both advprint.py twins)
#
# Feature 1: HISTORY VIEW LOCK (the owner's ask: "Fix History
#   view button to view this history it print auto it need lock -
#   this history already has option reprint").
#   GET /jobs/<id>/file?view=1 stops serving the raw PDF inline.
#   It now serves a LOCKED HTML viewer page (_VIEW_LOCK_HTML) that
#   embeds the PDF via the new ?raw=1 mode, overrides
#   window.print(), intercepts Ctrl+P / Cmd+P and answers every
#   print attempt with a readable "view is locked" message.
#   ?raw=1 serves the original PDF inline WITHOUT the lock (the
#   viewer's <embed>; also a deliberate user choice). The default
#   (no parameter) stays a download.
#
# Feature 3: VERSION = 3.5.13 + a new VERSION_NAME lead that
#   names the two v3.5.13 features and KEEPS the full history
#   chain (v3.5.12 rate-limit control + auto-update, v3.5.11
#   security hardening, ...).
#
# The script patches tool/unix/hub/advprint.py, then writes the
# result byte-identically to tool/windows/portable/hub/advprint.py
# (the build gate hard-fails on drifted twins).
# ============================================================
import ast
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")

NEW_VERSION = "3.5.13"

# ---- the new VERSION_NAME lead (the old tail from "KEEPS the
# v3.5.11 SECURITY HARDENING" onward is preserved verbatim) ----
NEW_LEAD = (
    "v3.5.13 (CRX SIGNATURE VERIFIED + HISTORY VIEW LOCK + HISTORY "
    "REFRESH - the ONE UI History "
    "tab's \"View\" button now opens a LOCKED preview that can never "
    "feed paper to the printer by itself, and a Refresh button "
    "re-fetches the history on demand. NEW IN v3.5.13 - (1) HISTORY "
    "VIEW LOCK: the owner reported \"Fix History view button to view "
    "this history it print auto it need lock - this history already "
    "has option reprint\". A stored PDF can carry an embedded "
    "OpenAction print command that external PDF viewers honour the "
    "moment the file opens, so previewing a history row could turn "
    "into an automatic print. /jobs/<id>/file?view=1 now serves a "
    "LOCKED HTML viewer page (text/html - the browser never hands the "
    "file to an external PDF handler, and Chrome's PDF plug-in ignores "
    "PDF-embedded JavaScript) that embeds the stored PDF via the new "
    "?raw=1 mode, overrides window.print(), intercepts Ctrl+P / Cmd+P "
    "and answers every print attempt with a readable \"view is locked "
    "- this preview never prints. Use the Reprint button in the "
    "History tab\" message; the banner shows job # / title / printer "
    "/ status / time and points at the Reprint button that has lived "
    "in the History tab since v2.7.0 - viewing is VIEW-ONLY, "
    "reprinting stays the one deliberate way to print again. (2) "
    "?raw=1 serves the original PDF inline WITHOUT the lock (used by "
    "the viewer's <embed>; a user who deliberately wants the classic "
    "browser PDF view can still call it); the default "
    "/jobs/<id>/file response stays a download. (3) HISTORY REFRESH "
    "BUTTON: Console > History gains a Refresh button next to Clear "
    "dates - one click re-fetches the list NOW instead of waiting for "
    "the 3 s poll (with a From/To date filter active it re-runs the "
    "server-side date query). KEEPS the v3.5.12 PAGE-TRIGGERED SILENT "
    "PRINT RATE LIMIT, OWNER-CONTROLLED + AUTOMATIC EXTENSION UPDATES "
    "BY DEFAULT: hookPrintAllow(tabId) limits PAGE-triggered silent "
    "printing as two REAL SETTINGS (hookPrintRateMax / "
    "hookPrintWindowSec, defaults unchanged: max 3 silent jobs / 10 s "
    "per tab) tuned in Console > Power Switches, riding the ext_prefs "
    "mirror; at the limit the page gets a READABLE \"rate limited "
    "...\" error, never a silent refusal, and prints the USER starts "
    "are never rate-limited; manifest.json keeps update_url -> "
    "http://127.0.0.1:9235/extension/updates.xml (Chrome's own "
    "updater via /extension/updates.xml) and the service worker "
    "checks every 6 h with a click-to-update notification, ON by "
    "default (the \"Automatic extension updates\" switch, "
    "managed.json can pin it) - a normal user never needs "
    "chrome://extensions to receive the fixed extension. KEEPS the "
    "v3.5.10 ipp:// printer URL display (every printer URL the hub "
    "shows for OS/Android manual add still DISPLAYS "
    "ipp://ip:631/ipp/print, the scheme Android's manual-add screen "
    "actually accepts) - KEEPS the v3.5.6 LAN ADMIN CONSOLE "
    "(ui_admin_mode=lan, the factory default, with the extra "
    "admin_ips allow-list for trusted admin devices on any other "
    "network - every remote console session lands in the audit "
    "trail) - "
)
# NOTE: the tail starting at "KEEPS the v3.5.11 SECURITY HARDENING"
# is appended verbatim by the code below - do NOT repeat it here.

# ---- the locked viewer page (class attribute, inserted right
# before _send_file; tokens replaced in ONE pass) ----
VIEWER_BLOCK = '''    # ---- v3.5.13: LOCKED HISTORY VIEWER --------------------------------
    # The History tab "View" button lands here (?view=1). The page
    # EMBEDS the stored PDF (?raw=1) and LOCKS printing: window.print()
    # is overridden, Ctrl+P / Cmd+P is intercepted, beforeprint is
    # flagged, and the banner says in plain words that this page never
    # prints - the REPRINT button in the History tab is the one
    # deliberate way to feed paper (reprint exists since v2.7.0).
    # Serving text/html (instead of the raw PDF inline) also keeps the
    # file away from external PDF viewers, which honour an embedded
    # PDF OpenAction print command - the reported "view prints
    # automatically" failure mode. The embed reuses the SAME query
    # string with view=1 swapped to raw=1, so the token travels the
    # documented /jobs/{id}/file query-token navigation exception.
    _LOCK_MSG = ("view is locked - this preview never prints. "
                 "Use the Reprint button in the History tab.")

    _VIEW_LOCK_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AdvPrint Pro - history view (LOCKED) - job @@ID@@</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{font:14px/1.5 system-ui,'Segoe UI',sans-serif;background:#f1f5f9;color:#0f172a}
.lockbar{background:#0f172a;color:#f8fafc;padding:10px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;position:fixed;top:0;left:0;right:0;z-index:9}
.lockbar .badge{background:#b45309;color:#fff;border-radius:999px;padding:2px 10px;font-weight:700;font-size:12px;letter-spacing:.4px;white-space:nowrap}
.lockbar b{color:#fbbf24}
.meta{background:#fff;border-bottom:1px solid #e2e8f0;padding:8px 16px;color:#475569;font-size:13px;display:flex;gap:14px;flex-wrap:wrap;position:fixed;top:44px;left:0;right:0;z-index:9}
.meta b{color:#0f172a}
.embed-wrap{position:fixed;top:82px;bottom:0;left:0;right:0}
embed,object,iframe{width:100%;height:100%;border:0}
.msg{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:#7f1d1d;color:#fff;padding:10px 18px;border-radius:10px;font-weight:600;display:none;box-shadow:0 8px 24px rgba(0,0,0,.35);max-width:90vw;z-index:99}
@media(max-width:640px){.meta{top:76px}.embed-wrap{top:114px}}
</style>
</head>
<body>
<div class="lockbar"><span class="badge">VIEW LOCKED</span>
<span>&#128065; <b>History preview</b> - this page NEVER prints</span>
<span>To print again: History tab <b>&#8635; Reprint</b></span></div>
<div class="meta"><span>Job <b>#@@ID@@</b></span><span>Title <b>@@TITLE@@</b></span>
<span>Printer <b>@@PRINTER@@</b></span><span>Status <b>@@STATUS@@</b></span>
<span>Time <b>@@WHEN@@</b></span><span><a href="@@EMBED@@" style="color:#2563eb">open the raw PDF in the browser viewer</a></span></div>
<div class="embed-wrap"><object data="@@EMBED@@" type="application/pdf" aria-label="the stored PDF"><iframe src="@@EMBED@@" title="PDF preview"></iframe></object></div>
<div class="msg" id="lockmsg"></div>
<script>
(function(){
  var MSG='@@LOCKMSG@@';
  var m=document.getElementById('lockmsg'),t=null;
  function say(){m.textContent=MSG;m.style.display='block';
    if(t)clearTimeout(t);t=setTimeout(function(){m.style.display='none';},4200);}
  window.print=function(){say();};
  window.addEventListener('beforeprint',say);
  document.addEventListener('keydown',function(e){
    if((e.ctrlKey||e.metaKey)&&(e.key||'').toLowerCase()==='p'){
      e.preventDefault();e.stopPropagation();say();}},true);
})();
</script>
</body>
</html>
"""

    def _send_view_lock_html(self, j, u):
        """v3.5.13: the LOCKED History "View" page (see _VIEW_LOCK_HTML).
        Replaces the old inline-PDF ?view=1 answer: a preview must never
        print by itself - the history has a REPRINT button for that."""
        embed_q = re.sub(r"(^|&)view=1", lambda m: m.group(1) + "raw=1",
                         u.query)
        embed_url = "/jobs/%d/file?%s" % (j["id"], embed_q or "raw=1")
        repl = {
            "@@ID@@": str(j.get("id")),
            "@@TITLE@@": _html_escape(str(j.get("title") or "job"),
                                      quote=True),
            "@@PRINTER@@": _html_escape(str(j.get("printer") or "-"),
                                        quote=True),
            "@@STATUS@@": _html_escape(str(j.get("status") or "?"),
                                       quote=True),
            "@@WHEN@@": _html_escape(
                str(j.get("created_at") or "").replace("T", " ")[:19],
                quote=True),
            "@@EMBED@@": _html_escape(embed_url, quote=True),
            "@@LOCKMSG@@": self._LOCK_MSG,
        }
        page = re.sub("|".join(re.escape(k) for k in repl),
                      lambda m: repl[m.group(0)], self._VIEW_LOCK_HTML)
        body = page.encode("utf-8")
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Disposition",
                         'inline; filename="advprint-view-%d.html"'
                         % j["id"])
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; "
                         "style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; object-src 'self'; "
                         "frame-ancestors 'self'")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

'''

OLD_ROUTE = '''            if len(parts) == 3 and parts[2] == "file":
                # v3.5.2: ?view=1 opens the stored file INLINE in the
                # browser (history tab "View" button); the default keeps
                # downloading. Token auth is unchanged either way.
                _view = ((q.get("view") or [""])[0] == "1")
                j = db_get(int(parts[1]) if parts[1].isdigit() else 0)
                if j and j.get("file_path") and os.path.exists(j["file_path"]):
                    ctype = ("application/octet-stream"
                             if j.get("kind") == "raw" else "application/pdf")
                    return self._send_file(j["file_path"],
                                           "advprint-job-%d.%s"
                                           % (j["id"], "prn"
                                              if j.get("kind") == "raw"
                                              else "pdf"), ctype,
                                           inline=_view)'''

NEW_ROUTE = '''            if len(parts) == 3 and parts[2] == "file":
                # v3.5.2: ?view=1 opened the stored file INLINE in the
                # browser (history tab "View" button); the default kept
                # downloading. Token auth is unchanged either way.
                # v3.5.13 HISTORY VIEW LOCK: the owner reported that the
                # History "View" button printed BY ITSELF ("it print
                # auto it need lock - this history already has option
                # reprint"). A PDF may carry an embedded OpenAction
                # print command that external PDF viewers honour on
                # open, and a preview must never become an automatic
                # print. ?view=1 now serves a LOCKED HTML viewer page
                # (text/html - the browser never hands the file to an
                # external PDF handler, and Chrome's PDF plug-in ignores
                # PDF-embedded JavaScript) that embeds the stored PDF
                # via ?raw=1, overrides window.print(), intercepts
                # Ctrl+P / Cmd+P and answers every print attempt with a
                # readable "view is locked - this preview never prints.
                # Use the Reprint button in the History tab" message.
                # ?raw=1 (new) serves the original PDF inline WITHOUT
                # the lock (the viewer's <embed>, or a user who
                # deliberately wants the browser PDF view); the default
                # stays a download.
                _view = ((q.get("view") or [""])[0] == "1")
                _raw = ((q.get("raw") or [""])[0] == "1")
                j = db_get(int(parts[1]) if parts[1].isdigit() else 0)
                if j and j.get("file_path") and os.path.exists(j["file_path"]):
                    if _view and j.get("kind") != "raw":
                        # v3.5.13: the LOCKED view - never prints.
                        return self._send_view_lock_html(j, u)
                    ctype = ("application/octet-stream"
                             if j.get("kind") == "raw" else "application/pdf")
                    return self._send_file(j["file_path"],
                                           "advprint-job-%d.%s"
                                           % (j["id"], "prn"
                                              if j.get("kind") == "raw"
                                              else "pdf"), ctype,
                                           inline=(_view
                                                   if j.get("kind") == "raw"
                                                   else _raw))'''

SEND_FILE_ANCHOR = '    def _send_file(self, path, download_name, ctype="application/pdf",'


def die(msg):
    sys.exit("patch_3513_hub: " + msg)


def main():
    text = io.open(UNIX, encoding="utf-8").read()
    win_text = io.open(WIN, encoding="utf-8").read()
    if text != win_text:
        die("the advprint.py twins have drifted - restore them first")

    # ---- 1. VERSION ----
    already = 'VERSION = "%s"' % NEW_VERSION in text
    final_lead = ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED '
                  '+ HISTORY VIEW LOCK' % NEW_VERSION)
    if already and final_lead in text and "<object data=" in text:
        print("already patched - nothing to do")
        return
    if not already:
        if text.count('VERSION = "3.5.12"') != 1:
            die("expected exactly one VERSION = 3.5.12 line")
        text = text.replace('VERSION = "3.5.12"',
                            'VERSION = "%s"' % NEW_VERSION)

    # ---- 2. VERSION_NAME (keep the full history tail) ----
    # The tail marker names the v3.5.10 audit fixes - unique to the
    # REAL tail, so a lead that also says "KEEPS the v3.5.11 ..."
    # can never shadow it (repair-safe re-runs).
    TAIL_MARK = ("KEEPS the v3.5.11 SECURITY HARDENING "
                 "(THE v3.5.10 SOURCE AUDIT FIXES")
    # locate the VERSION_NAME literal with a real scanner - repr()
    # may emit the string single- OR double-quoted, and the content
    # contains both quote characters plus escaped ones
    anchor = "VERSION_NAME = ("
    i = text.index(anchor)
    j = i + len(anchor)
    while text[j] in " \t\r\n":
        j += 1
    q = text[j]
    if q not in ("'", '"'):
        die("VERSION_NAME literal does not start with a quote")
    k = j + 1
    while True:
        c = text[k]
        if c == "\\":
            k += 2
            continue
        if c == q:
            break
        k += 1
    close = text.index(")", k + 1)
    lit_src = text[j:k + 1]
    old_name = ast.literal_eval(lit_src)
    tail_at = old_name.find(TAIL_MARK)
    if tail_at < 0:
        die("v3.5.11 tail marker not found in VERSION_NAME")
    new_name = NEW_LEAD + old_name[tail_at:]
    # emit a DOUBLE-quoted literal: the older release test files
    # (test_v351 / test_v352 / test_v353 / test_v354 / test_v355)
    # pin the source shape 'VERSION_NAME = ("v<version> (CRX SIGNATURE
    # VERIFIED' - a repr() single-quoted literal would fail them
    esc = (new_name.replace("\\", "\\\\").replace('"', '\\"'))
    text = (text[:i] + 'VERSION_NAME = ("' + esc + '")' +
            text[close + 1:])

    # ---- 3. the locked viewer (method + template) ----
    if "_send_view_lock_html" in text and "<object data=" not in text:
        # older v3.5.13 block - swap in the hardened template
        import re as _re
        m = _re.search(
            r"    # ---- v3\.5\.13: LOCKED HISTORY VIEWER.*?(?=    def _send_file)",
            text, _re.DOTALL)
        if not m:
            die("cannot locate the old viewer block for the refresh")
        text = text[:m.start()] + VIEWER_BLOCK + text[m.end():]
    if "_send_view_lock_html" not in text:
        if text.count(SEND_FILE_ANCHOR) != 1:
            die("expected exactly one _send_file definition")
        text = text.replace(SEND_FILE_ANCHOR,
                            VIEWER_BLOCK + SEND_FILE_ANCHOR)

    # ---- 4. the /jobs/<id>/file route ----
    if text.count(OLD_ROUTE) == 1:
        text = text.replace(OLD_ROUTE, NEW_ROUTE)
    elif text.count(NEW_ROUTE) != 1:
        die("the /jobs/<id>/file route block did not match exactly")

    # ---- sanity: the new module still parses ----
    compile(text, "advprint.py", "exec")

    io.open(UNIX, "w", encoding="utf-8", newline="").write(text)
    io.open(WIN, "w", encoding="utf-8", newline="").write(text)
    with io.open(UNIX, encoding="utf-8") as a, \
            io.open(WIN, encoding="utf-8") as b:
        if a.read() != b.read():
            die("twins drifted after the patch")
    print("patch_3513_hub OK - VERSION %s, view lock + raw mode in both "
          "twins (byte-identical)" % NEW_VERSION)


if __name__ == "__main__":
    main()
