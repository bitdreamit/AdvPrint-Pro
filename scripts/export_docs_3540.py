#!/usr/bin/env python3
"""Re-export docs/AdvPrint-Pro-Full-Guide.html (+ .pdf) from the
refreshed DOCS_HTML so the shipped standalone copy stays in sync with
what the hub serves at /docs (v3.5.40: guide 8.1 grows 8.1b "The queue
ACCEPTED the job but nothing drains" with the stale-USB-port
walkthrough, the Purge/Resume actions, the RAW DATA viewer + the two
new screenshots).

Same substitutions as export_docs_3539.py: @@PORT@@ -> 9235 and
@@CFGPATH@@ -> the neutral "C:\\Users\\<you>\\.advprint\\config.json";
@@VERSION@@ -> "" (the standalone guide stays versionless). Then
renders the page in headless Chromium for the PDF export (A4,
backgrounds on) and layout-check screenshots of the NEW 8.1/8.1b
section and the RAW viewer figure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

NEUTRAL_CFG_HTML = "C:\\Users\\&lt;you&gt;\\.advprint\\config.json"

import advprint  # noqa: E402

doc = advprint.DOCS_HTML
sd = (doc.replace("@@PORT@@", "9235")
         .replace("@@CFGPATH@@", NEUTRAL_CFG_HTML)
         .replace("&#160;&#183;&#160;v@@VERSION@@", ""))
assert "@@" not in sd, "unrendered placeholder left"
out_html = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
open(out_html, "w", encoding="utf-8").write(sd)
print("exported %s (%d chars)" % (out_html, len(sd)), flush=True)

# content guards: the 3.5.40 additions must all be in the export
for probe in ("8.1 The RAW label job is DEAD",
              "8.1b &#8212; the queue ACCEPTED the job but nothing drains",
              "the STALE USB port",
              "Purge stuck jobs",
              "the RAW view (v3.5.40)",
              "POST /diag/printer/action</code></td>",
              "/jobs/{id}/file?text=1</code></td>",
              "8.1 RAW refused (error 5) or stuck",
              'alt="The RAW diagnosis panel on the stalled queue"',
              'alt="The RAW DATA viewer page"',
              "Windows protected print mode",
              "Generic / Text Only",
              'kind:"txt", text:"|center|#big RECEIPT'):
    assert probe in sd, "export missing: %r" % probe
print("content guards OK (8.1 + 8.1b + viewer + actions present)")

from playwright.sync_api import sync_playwright  # noqa: E402
os.makedirs("/tmp/ap3540_shots", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto("file://" + out_html)
    pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelectorAll('img[loading=lazy]')"
                ".forEach(function(i){i.loading='eager';})")
    prev = 0
    for _ in range(120):
        h = pg.evaluate("document.body.scrollHeight")
        if h == prev and h > 10000:
            break
        prev = h
        pg.wait_for_timeout(500)
    print("stable page height:", prev)

    for sid, name in (("raw-denied", "check_81_rawdenied.png"),
                      ("d-types", "check_33b_types.png")):
        pg.evaluate("""
            document.documentElement.style.scrollBehavior = 'auto';
            var el = document.getElementById('%s');
            window.scrollTo(0, el.getBoundingClientRect().top +
               window.scrollY - 40);""" % sid)
        pg.wait_for_timeout(700)
        pg.wait_for_timeout(300)
        pg.screenshot(path="/tmp/ap3540_shots/" + name)
        print("shot", name, flush=True)

    pg.pdf(path=os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.pdf"),
           format="A4", print_background=True,
           margin={"top": "12mm", "bottom": "12mm",
                   "left": "10mm", "right": "10mm"})
    print("exported PDF")
    b.close()
print("export done")
