#!/usr/bin/env python3
"""Re-export docs/AdvPrint-Pro-Full-Guide.html (+ .pdf) from the
refreshed DOCS_HTML so the shipped standalone copy stays in sync with
what the hub serves at /docs (v3.5.39: the guide gains section 8.1
"the RAW label job is DEAD - winspool error 5", the printer_type
options row, the /printers/set-type + /diag/printer URL-map rows, the
RAW diag button bullet and the printLabel kind:"txt" example).

The standalone is the SERVED page with the same substitutions the old
export used: @@PORT@@ -> 9235 and @@CFGPATH@@ -> the neutral
"C:\\Users\\<you>\\.advprint\\config.json"; @@VERSION@@ -> "" (the
standalone guide stays versionless - the hub renders the real version
at serve time). The page carries no version strings, so it can never
look stale even when a copy lags a release behind.

Then renders the page in headless Chromium for:
  - the PDF export (A4, backgrounds on)
  - layout-check screenshots of the NEW section (8.1 raw-denied) and
    the printer-types walkthrough (3.3b)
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

# content guards: the 3.5.39 additions must all be in the export
for probe in ("8.1 The RAW label job is DEAD",
              'id="raw-denied"',
              "Windows protected print mode",
              "Generic / Text Only",
              "printer_type</code></td>",
              "POST /printers/set-type</code></td>",
              "/diag/printer?name=</code></td>",
              "five buttons",
              'kind:"txt", text:"|center|#big RECEIPT'):
    assert probe in sd, "export missing: %r" % probe
print("content guards OK (8.1 + audit rows present)")

from playwright.sync_api import sync_playwright  # noqa: E402
os.makedirs("/tmp/ap3539_shots", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto("file://" + out_html)
    pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelectorAll('img[loading=lazy]')"
                ".forEach(function(i){i.loading='eager';})")
    prev = 0
    for _ in range(90):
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
        pg.screenshot(path="/tmp/ap3539_shots/" + name)
        print("shot", name, flush=True)

    pg.pdf(path=os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.pdf"),
           format="A4", print_background=True,
           margin={"top": "12mm", "bottom": "12mm",
                   "left": "10mm", "right": "10mm"})
    print("exported PDF")
    b.close()
print("export done")
