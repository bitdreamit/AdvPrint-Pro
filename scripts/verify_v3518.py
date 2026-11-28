#!/usr/bin/env python3
"""v3.5.18 live verification:
   1. /docs serves the rebuilt guide (images really decode, anchors ok)
   2. the console Docs modal loads the live /docs page in its iframe
   3. the grey Hidden-printers card does NOT blink across polls
      (4 captures 1 s apart must be pixel-identical after the first)
   4. the locked History preview renders the compact single bar
   5. GET /printers keeps hidden rows out (lists only) while ?all=1
      answers them statically
"""
import json
import os
import shutil
import socket
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tool", "windows", "portable", "hub"))
import advprint  # noqa: E402

PORT = 9391
FLEET = ["HP Laser 103 107 108", "XP-80C Thermal",
         "Microsoft Print to PDF", "Microsoft XPS Document Writer",
         "OneNote (Desktop)", "Fax"]
OUT = "/tmp/ap3518_verify"
os.makedirs(OUT, exist_ok=True)


def boot():
    global PORT
    for cand in (PORT, PORT + 1, PORT + 2):
        try:
            s = socket.socket(); s.bind(("127.0.0.1", cand)); s.close()
            PORT = cand; break
        except OSError:
            continue
    shutil.rmtree("/tmp/ap3518-vdata", ignore_errors=True)
    os.makedirs("/tmp/ap3518-vdata", exist_ok=True)
    advprint.CFG["data_dir"] = "/tmp/ap3518-vdata"
    advprint.CFG["port"] = PORT
    advprint.CFG["host"] = "127.0.0.1"
    advprint.CFG["share_lan"] = True
    advprint.db_init()
    advprint.RESUME_EVENT.set()
    advprint.start_worker()
    advprint.list_printers = lambda: list(FLEET)
    advprint.list_printers_cached = lambda max_age=60.0: list(FLEET)
    advprint.printers_status = lambda force=False: {
        n: "ready" for n in FLEET}
    advprint.printers_status_cached = lambda: {n: "ready" for n in FLEET}
    advprint.default_printer_cached = lambda: FLEET[0]

    def fp(path, kind="a4", printer="", *a, **k):
        return printer or FLEET[0]
    advprint.print_file = fp
    advprint.print_raw = lambda *a, **k: (a[1] if len(a) > 1 else "")
    from http.server import ThreadingHTTPServer
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), advprint.Handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    httpd = boot()
    tok = advprint.CFG["token"]
    advprint.printer_hide("OneNote (Desktop)", actor="verify")
    advprint.printer_hide("Fax", actor="verify")
    base = "http://127.0.0.1:%d" % PORT

    # 1. /docs
    with urllib.request.urlopen(base + "/docs?token=" + tok, timeout=8) as r:
        docs = r.read().decode()
    assert "data:image/jpeg;base64," in docs
    assert docs.count("data:image/jpeg;base64,") == 9
    assert 'id="devapi"' in docs and advprint.VERSION in docs
    open(OUT + "/docs.html", "w").write(docs)
    print("[OK] /docs: 9 screenshots inline, version", advprint.VERSION,
          len(docs), "bytes")

    # 2. hidden-list behavior
    with urllib.request.urlopen(base + "/printers?token=" + tok) as r:
        d = json.loads(r.read())
    names = [p["name"] for p in d["printers"]]
    assert "OneNote (Desktop)" not in names and "Fax" not in names, names
    with urllib.request.urlopen(base + "/printers?all=1&token=" + tok) as r:
        d2 = json.loads(r.read())
    hid = {p["name"]: p for p in d2["printers"] if p.get("hidden")}
    assert set(hid) == {"OneNote (Desktop)", "Fax"}
    assert all(p["status"] == "hidden" and "ipp_queue" not in p
               for p in hid.values())
    print("[OK] /printers filters hidden; ?all=1 answers them statically")

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 860})

        # docs page renders with real images (scroll first: the figures
        # are loading=lazy, they fetch when they enter the viewport)
        pg.goto(base + "/docs?token=" + tok)
        pg.wait_for_timeout(1200)
        pg.evaluate("""(async function(){
          for (let y = 0; y < document.body.scrollHeight; y += 700) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
          }
          window.scrollTo(0, 0);
        })()""")
        pg.wait_for_timeout(1200)
        broken = pg.evaluate(
            "[...document.images].filter(i => !i.complete || "
            "!i.naturalWidth).length")
        assert broken == 0, "%d broken images on /docs" % broken
        pg.screenshot(path=OUT + "/docs-top.png")
        pg.evaluate("document.querySelector('#d-hide').scrollIntoView()")
        pg.wait_for_timeout(600)
        pg.screenshot(path=OUT + "/docs-hide.png")
        pg.evaluate("document.querySelector('#devapi').scrollIntoView()")
        pg.wait_for_timeout(600)
        pg.screenshot(path=OUT + "/docs-api.png")
        print("[OK] /docs renders in a real browser, 0 broken images")

        # console modal iframe loads the live guide
        pg.goto(base + "/ui?token=" + tok)
        pg.wait_for_timeout(1500)
        pg.evaluate("openDocs()")
        pg.wait_for_timeout(2500)
        assert pg.query_selector("#docs-frame") is not None
        fr = pg.frames[-1] if pg.frames[-1] is not pg.main_frame else None
        in_iframe = pg.evaluate(
            "(function(){var f=document.getElementById('docs-frame');"
            "try{return !!f.contentDocument.querySelector('h1');}"
            "catch(e){return 'cross';}})()")
        assert in_iframe, "docs modal iframe did not render the guide"
        pg.screenshot(path=OUT + "/modal.png")
        print("[OK] console Docs modal renders the live /docs page")

        # no-blink: three proofs across polls -
        #   (a) innerHTML + the _lastHiddenKey diff-guard never change,
        #   (b) the slide-in animation never REPLAYS (getAnimations == 0
        #       once settled - a blink would restart it every poll),
        #   (c) the card pixels are identical (tolerance < 12 for EVERY
        #       pixel; the pre-v3.5.18 blink changed whole rows)
        pg.evaluate("showTab('printers')")
        pg.wait_for_timeout(1500)
        card = pg.query_selector("#hidePrintersCard")
        card.scroll_into_view_if_needed()
        pg.wait_for_timeout(500)
        from PIL import Image as _Img, ImageChops as _Chops
        ref = None
        for i in range(4):
            html = pg.evaluate(
                "document.getElementById('hiddenPrintersBox').innerHTML")
            key = pg.evaluate("String(_lastHiddenKey)")
            anims = pg.evaluate(
                "document.getElementById('hiddenPrintersBox')"
                ".getAnimations({subtree:true}).length")
            assert anims == 0, \
                "poll %d: slide-in animation replaying (%d)" % (i, anims)
            card.screenshot(path=OUT + "/card-%d.png" % i)
            im = _Img.open(OUT + "/card-%d.png" % i).convert("RGB")
            if ref is None:
                ref, ref_html, ref_key = im, html, key
            else:
                assert html == ref_html and key == ref_key, \
                    "poll %d: the hidden card DOM was rebuilt" % i
                d = _Chops.difference(im, ref)
                assert max(max(p) for p in d.getdata()) < 12, \
                    "poll %d: card pixels visibly changed (blink)" % i
            if i < 3:
                pg.evaluate("poll()")
                pg.wait_for_timeout(1200)
        print("[OK] hidden card: DOM + key stable, 0 animations, "
              "pixels identical across 4 polls (no blink)")

        # compact locked preview
        body = json.dumps({"title": "127.0.0.1:9235/jobs/167/file?view=1"
                                    "&token=mPz5HFOsB9xaJ36isQ7kDfjaaNrERnXs",
                           "text": "hello compact", "printer": FLEET[0],
                           "queue": False})
        req = urllib.request.Request(base + "/print", data=body.encode(),
                                     headers={"X-AdvPrint-Token": tok,
                                              "Content-Type":
                                              "application/json"},
                                     method="POST")
        with urllib.request.urlopen(req, timeout=8) as r:
            jid = json.loads(r.read())["job_id"]
        time.sleep(0.5)
        pg.goto(base + "/jobs/%d/file?view=1&token=%s" % (jid, tok))
        pg.wait_for_timeout(900)
        title = pg.title()
        assert title.startswith("Job #%d - " % jid) and FLEET[0] in title, \
            title
        assert pg.query_selector(".meta") is None, "old meta strip survived"
        assert pg.query_selector(".lockbar .mut") is not None
        pg.screenshot(path=OUT + "/view-compact.png")
        print("[OK] locked preview compact: title =", title)
        b.close()

    httpd.shutdown()
    print("VERIFY DONE ->", OUT)


if __name__ == "__main__":
    main()
