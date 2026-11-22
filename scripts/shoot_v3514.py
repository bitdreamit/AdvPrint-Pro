#!/usr/bin/env python3
"""v3.5.14 visual proof - boots the real hub and screenshots the LAN tab
"Share IP lock" card with LIVE data (current/last/history IPs, verdict,
mDNS name, lock controls) plus the lock-set toast flow."""
import os
import socket
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
sys.path.insert(0, os.path.join(HERE))

import advprint  # noqa: E402

OUT = "/tmp/render3514"
os.makedirs(OUT, exist_ok=True)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    data_dir = tempfile.mkdtemp(prefix="advprint-shot-3514-")
    port = free_port()
    advprint.CFG["data_dir"] = data_dir
    advprint.CFG["port"] = port
    advprint.CFG["host"] = "127.0.0.1"
    advprint.printers_status = lambda force=False: {"HP Laser 103": "ready"}
    advprint.print_file = lambda *a, **k: "HP Laser 103"
    advprint.print_raw = lambda data, printer="", **k: printer or "Stub"
    advprint.db_init()
    # a CHANGED diagnosis so the card shows the warn path live
    advprint.CFG["share_last_ip"] = "192.168.1.99"
    advprint.share_ip_boot_check()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    tok = advprint.CFG["token"]

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto("http://127.0.0.1:%d/ui?token=%s" % (port, tok),
                wait_until="networkidle")
        pg.evaluate("showTab('lan')")
        pg.wait_for_timeout(1500)
        el = pg.query_selector("#shareIpCard")
        print("shareIpCard present:", bool(el))
        print("sipMode:", pg.eval_on_selector(
            "#sipMode", "e => e.textContent") if el else "-")
        print("sipVerdict:", pg.eval_on_selector(
            "#sipVerdict", "e => e.textContent.slice(0, 90)") if el else "-")
        print("sipLastChip:", pg.eval_on_selector(
            "#sipLastChip", "e => e.textContent") if el else "-")
        print("sipMdns:", pg.eval_on_selector(
            "#sipMdns", "e => e.textContent") if el else "-")
        if el:
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
        pg.screenshot(path="%s/3514-share-ip-card.png" % OUT)
        # click "Try last IP" -> toast + poll
        rb = pg.query_selector("#sipRetry")
        if rb:
            rb.scroll_into_view_if_needed()
            rb.click()
            pg.wait_for_timeout(900)
            pg.screenshot(path="%s/3514-try-last-ip-toast.png" % OUT)
        # type an invalid lock -> the hub must answer 400 (readable toast)
        li = pg.query_selector("#sipLockInput")
        sv = pg.query_selector("#sipLockSave")
        if li and sv:
            li.fill("not-an-ip")
            sv.scroll_into_view_if_needed()
            sv.click()
            pg.wait_for_timeout(900)
            pg.screenshot(path="%s/3514-lock-invalid-toast.png" % OUT)
        # a valid lock: the current IP
        cur = advprint.share_ip()
        li.fill(cur)
        sv.click()
        pg.wait_for_timeout(1200)
        mode = pg.eval_on_selector("#sipMode", "e => e.textContent")
        print("sipMode after lock:", mode)
        pg.screenshot(path="%s/3514-locked-mode.png" % OUT)
        b.close()
    httpd.shutdown()
    print("screenshots in %s" % OUT)


if __name__ == "__main__":
    main()
