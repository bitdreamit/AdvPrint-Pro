#!/usr/bin/env python3
"""Boot a stub hub (conftest pattern), POST a job with a long URL
title, and save the ?view=1 locked preview HTML for visual check."""
import json
import os
import socket
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

s = socket.socket(); s.bind(("127.0.0.1", 0))
port = s.getsockname()[1]; s.close()
advprint.CFG["data_dir"] = "/tmp/ap3518-preview"
os.makedirs("/tmp/ap3518-preview", exist_ok=True)
advprint.CFG["port"] = port
advprint.CFG["host"] = "127.0.0.1"
advprint.db_init()
advprint.RESUME_EVENT.set()
advprint.start_worker()
advprint.print_file = lambda *a, **k: "StubPrinter"
advprint.print_raw = lambda *a, **k: "StubPrinter"

from http.server import ThreadingHTTPServer
httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
tok = advprint.CFG["token"]

body = json.dumps({
    "title": "127.0.0.1:9235/jobs/167/file?view=1&token=mPz5HFOsB9xaJ36isQ7kDfjaaNrERnXs",
    "pdf_base64": "JVBERi0xLjQKJcTl8uXrp/Og0MTGCjEvT2JqQwo+Pi9QYWdlcyB4cmVmCjM3IDAKMDAwMDAwMDAwOCAwMDAwMCBuIAp0cmFpbGVyCjw8L1Jvb3QgMSAwIFIgPj4Kc3RhcnR4cmVmCjEwOQolJUVPRgo=",
    "printer": "File (PDF)", "queue": False,
}).encode()
req = urllib.request.Request("http://127.0.0.1:%d/print" % port, data=body,
                             headers={"X-AdvPrint-Token": tok,
                                      "Content-Type": "application/json"},
                             method="POST")
with urllib.request.urlopen(req, timeout=8) as r:
    d = json.loads(r.read())
jid = d["job_id"]
time.sleep(0.6)
url = "http://127.0.0.1:%d/jobs/%d/file?view=1&token=%s" % (port, jid, tok)
with urllib.request.urlopen(url, timeout=8) as r:
    html = r.read().decode()
open("/tmp/ap3518-view.html", "w").write(html)
print("job", jid, "-> /tmp/ap3518-view.html", len(html), "bytes")
httpd.shutdown()
