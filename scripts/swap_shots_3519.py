#!/usr/bin/env python3
# ============================================================
# v3.5.19 - swap the 11 REAL console captures in the fresh-guide
# template with the version-free re-shoots (scripts/shoot_v3519.py
# blanks the status-bar version badge in the captured frame only, so
# the guide's screenshots are evergreen: "no version related info
# needed fresh document").
# Figures 1-10 + 18 are console captures; 11-17 are the OS connect
# dialogs (kept as-is).
# ============================================================
import base64
import io
import os
import re
import sys

from PIL import Image

ROOT = "/home/z/my-project/work/ap3519"
TPL = os.path.join(ROOT, "scripts", "v3519_guide_template.html")
SHOTS = "/tmp/ap3519_shots"

CONSOLE_SHOTS = {1: "dashboard", 2: "queue", 3: "printers", 4: "hidden",
                 5: "rules", 6: "history", 7: "lan", 8: "extension",
                 9: "printer_url", 10: "qr_ipp", 18: "send"}


def trim_white(im, tol=245):
    """Crop uniform near-white margins (the phone portal shot)."""
    g = im.convert("L")
    w, h = g.size
    px = g.load()
    top = 0
    while top < h - 1:
        row_min = min(px[x, top] for x in range(0, w, 8))
        if row_min < tol:
            break
        top += 1
    bot = h - 1
    while bot > top:
        row_min = min(px[x, bot] for x in range(0, w, 8))
        if row_min < tol:
            break
        bot -= 1
    left = 0
    while left < w - 1:
        col_min = min(px[left, y] for y in range(top, bot, 8))
        if col_min < tol:
            break
        left += 1
    right = w - 1
    while right > left:
        col_min = min(px[right, y] for y in range(top, bot, 8))
        if col_min < tol:
            break
        right -= 1
    return im.crop((max(0, left - 12), max(0, top - 12),
                    min(w, right + 13), min(h, bot + 13)))


def new_data_uri(name):
    png = os.path.join(SHOTS, name + ".png")
    if not os.path.exists(png):
        raise SystemExit("missing screenshot: " + png)
    im = Image.open(png).convert("RGB")
    if name == "send":
        im = trim_white(im)
    target_w = 1040
    if im.width > target_w:
        im = im.resize((target_w, int(im.height * target_w / im.width)),
                       Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=62, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(
        buf.getvalue()).decode()


def main():
    t = io.open(TPL, encoding="utf-8").read()
    figs = list(re.finditer(r'<figure class="shot">.*?</figure>', t, re.S))
    assert len(figs) == 18, "expected 18 figures, found %d" % len(figs)
    out, last = [], 0
    swapped = 0
    for idx, m in enumerate(figs, 1):
        out.append(t[last:m.start()])
        block = m.group(0)
        if idx in CONSOLE_SHOTS:
            uri = new_data_uri(CONSOLE_SHOTS[idx])
            block = re.sub(r'src="data:image/jpeg;base64,[A-Za-z0-9+/=]+"',
                           'src="%s"' % uri, block, count=1)
            swapped += 1
        out.append(block)
        last = m.end()
    out.append(t[last:])
    t = "".join(out)
    assert t.count("data:image/jpeg;base64,") == 18
    assert '"""' not in t
    io.open(TPL, "w", encoding="utf-8", newline="").write(t)
    print("swapped %d console captures (version-free status bar)" % swapped)
    print("template size: %d bytes" % os.path.getsize(TPL))


if __name__ == "__main__":
    sys.exit(main())
