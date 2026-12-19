#!/usr/bin/env python3
"""Verify the refreshed guide: boot the real hub, check /docs plus the
three NEW section addresses answer with the new content, and the
unknown-slug page lists them."""
import os
import socket
import sys
import tempfile
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
os.environ["ADVPRINT_DATA"] = tempfile.mkdtemp(prefix="ap-docs-")

import advprint  # noqa: E402

s = socket.socket(); s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]; s.close()
advprint.CFG["port"] = PORT
advprint.CFG["host"] = "127.0.0.1"
advprint.CFG["share_lan"] = False
advprint.CFG["ipp_mdns"] = False
advprint.db_init()

from http.server import ThreadingHTTPServer
httpd = ThreadingHTTPServer(("127.0.0.1", PORT), advprint.Handler)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)

base = "http://127.0.0.1:%d" % PORT
tok = advprint.CFG["token"]


def get(path):
    try:
        with urllib.request.urlopen(base + path + ("?token=" + tok
                                    if "?" not in path else ""),
                                    timeout=8) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        code = getattr(e, "code", None)
        body = e.read().decode("utf-8", "replace") if hasattr(e, "read") else ""
        return code or str(e), body


fails = []
status, docs = get("/docs")
for kw in ("d-types", "TYPE ROUTES card", "printLabel", "printer_type",
           "routed_by", "/print/zpl", "/print/combo", "d-laravel",
           "ZPL label page", "9101", "type_routes"):
    if kw not in docs:
        fails.append("/docs missing %r" % kw)
print("/docs: %s, %d chars" % (status, len(docs)))

for slug, anchor in (("printer-types", 'id="d-types"'),
                     ("zpl-labels", 'id="d-zpl"'),
                     ("laravel", 'id="d-laravel"')):
    st, page = get("/docs/" + slug)
    ok = st == 200 and anchor in page and "docflash" in page
    if not ok:
        fails.append("/docs/%s -> %s (anchor %s)" % (slug, st, anchor in page))
    print("/docs/%-14s %s %d chars" % (slug, st, len(page)))

st, alias = get("/content/laravel")
if not (st == 200 and 'id="d-laravel"' in alias):
    fails.append("/content/laravel alias broken")
print("/content/laravel alias:", st)

st, nf = get("/docs/no-such-page")
for kw in ("/docs/printer-types", "/docs/zpl-labels", "/docs/laravel"):
    if kw not in nf:
        fails.append("404 page missing %r" % kw)
print("404 page lists new slugs:", st)

# token-gated page without token still 401-ish handled by hub; guide
# itself must not carry @@ placeholders
if "@@" in docs:
    fails.append("unrendered @@ placeholder in /docs")

if fails:
    print("\nFAILURES:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("\nALL GUIDE CHECKS PASSED")
