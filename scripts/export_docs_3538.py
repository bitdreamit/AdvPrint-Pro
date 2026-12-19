#!/usr/bin/env python3
"""Re-export docs/AdvPrint-Pro-Full-Guide.html (+ .pdf) from the
refreshed DOCS_HTML so the shipped standalone copy stays in sync with
what the hub serves at /docs.

The standalone is the SERVED page with the same two substitutions the
old export used: @@PORT@@ -> 9235 and @@CFGPATH@@ -> the neutral
"C:\\Users\\<you>\\.advprint\\config.json" (the hub renders the REAL
path at runtime; the shipped copy stays neutral).

Then renders the page in headless Chromium for:
  - the PDF export (A4, backgrounds on)
  - two layout-check screenshots of the NEW sections (3.3b and 9f)
"""
import os
import sys

MODE = sys.argv[1] if len(sys.argv) > 1 else "all"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))

NEUTRAL_CFG = "C:\\\\Users\\<you>\\\\.advprint\\\\config.json"
NEUTRAL_CFG_HTML = "C:\\Users\\&lt;you&gt;\\.advprint\\config.json"

import advprint  # noqa: E402

doc = advprint.DOCS_HTML
sd = (doc.replace("@@PORT@@", "9235")
         .replace("@@CFGPATH@@", NEUTRAL_CFG_HTML))
assert "@@" not in sd, "unrendered placeholder left"
out_html = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")
open(out_html, "w", encoding="utf-8").write(sd)
print("exported %s (%d chars)" % (out_html, len(sd)), flush=True)

from playwright.sync_api import sync_playwright  # noqa: E402
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 900})
    pg.goto("file://" + out_html)
    pg.wait_for_timeout(1200)
    # decode everything, then check - lazy images below the fold would
    # otherwise photograph as blank space
    pg.evaluate("document.querySelectorAll('img[loading=lazy]')"
                ".forEach(function(i){i.loading='eager';})")
    # wait until the page HEIGHT stabilizes - images without explicit
    # size only claim their height once decoded, and a mid-decode scroll
    # lands short; poll instead of waiting on image events (they can
    # never settle on a 1.6 MB data-uri page)
    prev = 0
    for _ in range(90):
        h = pg.evaluate("document.body.scrollHeight")
        if h == prev and h > 10000:
            break
        prev = h
        pg.wait_for_timeout(500)
    print("stable page height:", prev)

    for sid, name in (("d-types", "check_33b.png"),
                      ("d-zpl", "check_9f.png")):
        pg.evaluate("""
            document.documentElement.style.scrollBehavior = 'auto';
            var el = document.getElementById('%s');
            window.scrollTo(0, el.getBoundingClientRect().top +
               window.scrollY - 40);""" % sid)
        pg.wait_for_timeout(700)
        pg.wait_for_timeout(300)
        pg.screenshot(path="/tmp/ap3538_shots/" + name)
        print("shot", name, flush=True)

    if MODE in ("all", "pdf"):
        pg.pdf(path=os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.pdf"),
           format="A4", print_background=True,
               margin={"top": "12mm", "bottom": "12mm",
                       "left": "10mm", "right": "10mm"})
        print("exported PDF")
    b.close()
