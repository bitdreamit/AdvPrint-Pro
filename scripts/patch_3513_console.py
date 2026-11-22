#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.13 - CONSOLE PATCH (tool/unix/hub/console.html)
#
# Feature 2: HISTORY REFRESH button (the owner's ask: "history
#   refresh button also add") - a Refresh button next to
#   "Clear dates" re-fetches the history NOW: with a From/To date
#   filter active it re-runs the server-side date query, otherwise
#   it rides the normal poll.
# Feature 1 (UI half): the History "View" button title now says the
#   preview is LOCKED and never prints (the hub serves the locked
#   page - see patch_3513_hub.py).
# Feature 3: version fallbacks x3 + the hub stat card -> v3.5.13.
#
# After this script run scripts/embed_console.py so BOTH advprint.py
# twins + the windows console.html twin pick the changes up.
# ============================================================
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tool", "unix", "hub", "console.html")

EDITS = [
    # ---- 1. hub stat card version ----
    ('<div class="stat"><div class="d">hub</div><div class="v">v3.5.12</div><div class="l">Version</div></div>',
     '<div class="stat"><div class="d">hub</div><div class="v">v3.5.13</div><div class="l">Version</div></div>'),

    # ---- 2. refresh button markup (next to Clear dates) ----
    ('                <button class="btn small" id="histDateClear" title="Clear the date filter">&#10006; Clear dates</button>',
     '''                <button class="btn small" id="histDateClear" title="Clear the date filter">&#10006; Clear dates</button>
                <!-- v3.5.13: HISTORY REFRESH - one click re-fetches the
                     history NOW (no waiting for the 3 s poll) -->
                <button class="btn small" id="histRefresh" title="Re-fetch the history list now">&#10227; Refresh</button>'''),

    # ---- 3. histRefreshNow() next to histDateClear() ----
    ('''function histDateClear(){
  var f = $("histFrom"), t = $("histTo");
  if (f) f.value = ""; if (t) t.value = "";
  histDateJobs = null; histDateFrom = ""; histDateTo = "";
  renderJobs(lastJobs);
}''',
     '''function histDateClear(){
  var f = $("histFrom"), t = $("histTo");
  if (f) f.value = ""; if (t) t.value = "";
  histDateJobs = null; histDateFrom = ""; histDateTo = "";
  renderJobs(lastJobs);
}

/* v3.5.13: HISTORY REFRESH BUTTON - one click re-fetches the history
   NOW. With a From/To date filter active it re-runs the server-side
   date query (/jobs?date_from=&date_to=); otherwise it rides the
   normal poll, which re-reads /jobs and re-renders the table. The
   old flow made a user wait for the 3 s auto-refresh or reload the
   whole page to see a job that another device just printed. */
function histRefreshNow(){
  var f = $("histFrom"), t = $("histTo");
  if ((f && f.value) || (t && t.value)) histDateFetch();
  else { poll(); toast("History refreshed", "ok"); }
}'''),

    # ---- 4. boot() binding ----
    ('''  var hf = $("histFrom"), ht2 = $("histTo"), hc = $("histDateClear");
  if (hf) hf.addEventListener("change", histDateFetch);
  if (ht2) ht2.addEventListener("change", histDateFetch);
  if (hc) hc.addEventListener("click", histDateClear);''',
     '''  var hf = $("histFrom"), ht2 = $("histTo"), hc = $("histDateClear");
  if (hf) hf.addEventListener("change", histDateFetch);
  if (ht2) ht2.addEventListener("change", histDateFetch);
  if (hc) hc.addEventListener("click", histDateClear);
  /* v3.5.13: the History Refresh button (one-click re-fetch) */
  var hrb = $("histRefresh");
  if (hrb) hrb.addEventListener("click", histRefreshNow);'''),

    # ---- 5. the View button title says LOCKED ----
    ('title="open the stored file (inline)"',
     'title="LOCKED preview - view only, never prints (v3.5.13)"'),

    # ---- 6. the v3.5.2 comment block documents the v3.5.13 lock ----
    ('''   2. VIEW FILE: every history row that still has its stored file gets
      a "View" button next to Reprint - it opens
      /jobs/<id>/file?view=1 (inline, browser PDF viewer) in a new
      tab, token in the query string like every GET link. */''',
     '''   2. VIEW FILE: every history row that still has its stored file gets
      a "View" button next to Reprint - it opens
      /jobs/<id>/file?view=1 in a new tab, token in the query string
      like every GET link. v3.5.13 VIEW LOCK: the hub serves that URL
      as a LOCKED preview page that can never print by itself
      (window.print overridden, Ctrl+P / Cmd+P intercepted, the PDF
      kept away from external viewers that honour an embedded
      OpenAction print command) - REPRINT stays the one way to print
      again. */'''),
]


def main():
    text = io.open(SRC, encoding="utf-8").read()
    if 'id="histRefresh"' in text:
        print("already patched - nothing to do")
        return
    for old, new in EDITS:
        n = text.count(old)
        if n != 1:
            sys.exit("patch_3513_console: anchor found %d times "
                     "(expected 1): %r..." % (n, old[:70]))
        text = text.replace(old, new)
    # ---- 7. version fallbacks x3 ----
    n = text.count('BOOT.version || "3.5.12"')
    if n != 3:
        sys.exit("patch_3513_console: expected 3 BOOT.version fallbacks, "
                 "found %d" % n)
    text = text.replace('BOOT.version || "3.5.12"', 'BOOT.version || "3.5.13"')
    io.open(SRC, "w", encoding="utf-8", newline="").write(text)
    print("patch_3513_console OK - refresh button + locked-view title + "
          "v3.5.13 fallbacks (x3) + stat card")


if __name__ == "__main__":
    main()
