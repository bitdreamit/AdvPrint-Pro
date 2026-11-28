#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.18 - build the REBUILT in-app guide:
#   1. render scripts/v3518_guide_template.html with the REAL
#      screenshots (/tmp/ap3518_shots, taken by shoot_v3518.py)
#      inlined as JPEG data URIs,
#   2. splice the result into DOCS_HTML in BOTH hub twins
#      (byte-identical, compiles clean),
#   3. regenerate docs/AdvPrint-Pro-Full-Guide.html from the SAME
#      content (tokens baked for a standard install) - the repo
#      guide file is no longer "very old", it is the same guide.
# The docs_html() server-side replacements (@@VERSION@@ /
# @@PORT@@ / @@CFGPATH@@) are kept as tokens in the hub copy.
# ============================================================
import base64
import io
import os
import py_compile
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "scripts", "v3518_guide_template.html")
SHOTS = "/tmp/ap3518_shots"
WIN_ADV = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")
UNIX_ADV = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
OUT_FILE = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")

CAPTIONS = {
    "dashboard": "The Dashboard tab - the four vital signs, the Print Hub "
                 "Status card and the Default Printer card (real console, "
                 "v3.5.18).",
    "queue": "The Live Queue tab - live counters, status chips, the job "
             "table with Cancel / Reprint (2 jobs queued + finished rows).",
    "printers": "The Printers tab - Print destination card and the printer "
                "cards with Test Page / Set Default / Details / Hide.",
    "hidden": "The grey Hidden printers card - OneNote and Fax hidden, "
              "Unhide buttons, the one-click virtuals preset (v3.5.17).",
    "rules": "The Rules tab - match-by / then-print / when, suggested "
             "filters, learned from History and the URL test box.",
    "history": "The Job History tab - search, date range, bulk reprint, "
               "the locked View preview, Export CSV.",
    "lan": "The LAN Sharing tab - share URL, send portal, one-click PC "
           "invite, IPP printer mode, AirPrint/mDNS and Allowed IPs.",
    "extension": "The Extension tab - one-click policy install for "
                 "Chrome / Edge / Brave, token fix, auto-updates.",
    "send": "The phone send portal (/send) - choose a file, Print it, "
            "100% local.",
    "printer_url": "The Printers tab URL chip - the per-printer queue "
                   "URL on the card with its COPY button (real console, "
                   "v3.5.18).",
    "qr_ipp": "The IPP QR dialog - the printer URL as a scannable code "
              "plus the exact ipp:// and http:// addresses to copy.",
    "win11_add": "Windows 11, steps 3-4: Settings > Bluetooth & devices > "
                 "Printers & scanners > Add device - the hub appears, or "
                 "press Add manually (illustrated dialog).",
    "win11_ipp": "Windows 11, step 6: Add a printer using an IP address - "
                 "device type IPP Device, the hub URL pasted "
                 "(illustrated dialog).",
    "win10_ipp": "Windows 10: The printer that I want isn't listed > Add "
                 "a printer using an IP address > IPP Device "
                 "(illustrated dialog).",
    "mac_add": "macOS: System Settings > Printers & Scanners > Add "
               "Printer, IP tab, protocol IPP (illustrated dialog).",
    "ubuntu_add": "Ubuntu / Linux: Settings > Printers > Add Printer - "
                  "enter the ipp:// device URI (illustrated dialog).",
    "android_print": "Android: Default Print Service finding the hub, and "
                     "Add printer > Add by IP address with the ipp:// URI "
                     "(illustrated).",
    "ios_airprint": "iPhone: Share > Print > Select Printer - AdvPrint Pro "
                    "appears by itself while AirPrint / mDNS is on "
                    "(illustrated).",
}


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


def shot_html(name):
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
    b64 = base64.b64encode(buf.getvalue()).decode()
    alt = CAPTIONS[name].split(" - ")[0]
    return ('<figure class="shot"><img loading="lazy" '
            'src="data:image/jpeg;base64,%s" alt="%s screenshot">'
            '<figcaption>%s</figcaption></figure>'
            % (b64, alt, CAPTIONS[name]))


def build_docs_html():
    t = io.open(TPL, encoding="utf-8").read()
    total = 0
    for name in CAPTIONS:
        ph = "@@SHOT:%s@@" % name
        if ph not in t:
            raise SystemExit("template lost the placeholder " + ph)
        html = shot_html(name)
        total += len(html)
        t = t.replace(ph, html)
    if "@@SHOT:" in t:
        raise SystemExit("unreplaced screenshot placeholder remains")
    print("guide html    : %d bytes (screenshots inline: %d)"
          % (len(t), total))
    return t


def splice_hub(path, docs_html):
    src = io.open(path, encoding="utf-8").read()
    start = src.index('DOCS_HTML = r"""<!DOCTYPE html>')
    # the block ends at its own closing quotes. TWO shapes exist:
    #   - the v3.5.17 (old) guide:  '</body></html>"""'   (no newline)
    #   - a previously spliced guide: '</body></html>\n"""'
    # Pick the candidate that yields the SMALLER chunk (never let the
    # search overshoot into DASHBOARD_AUTH_ERROR_TMPL / DASHBOARD_HTML
    # / the IPP landing - that ate three hub constants once).
    best = None
    for endmark in ('</body></html>"""', '</body></html>\n"""'):
        i = src.index(endmark, start)
        chunk_len = i + len(endmark) - start
        after = src[i + len(endmark):i + len(endmark) + 200]
        ok_after = ("DASHBOARD_AUTH_ERROR_TMPL" in after or
                    "DOCS_HTML" in src[i:i])  # old base / re-splice
        if best is None or chunk_len < best[1]:
            best = (i + len(endmark), chunk_len, after)
    end, chunk_len, after = best
    if chunk_len > 2600000:
        raise SystemExit("splice guard: chunk too big (%d bytes)"
                         % chunk_len)
    if "DASHBOARD_AUTH_ERROR_TMPL" not in after and \
            "DASHBOARD_HTML = r" not in src[end:end + 400] and \
            "\n\n# " not in after[:40]:
        raise SystemExit(
            "splice guard: the guide end marker did not land at the docs "
            "end (found %r after it) - refusing to splice." % after[:60])
    chunk = src[start:end]
    new = 'DOCS_HTML = r"""' + docs_html.rstrip() + '"""'
    out = src[:start] + new + src[end:]
    io.open(path, "w", encoding="utf-8", newline="").write(out)
    print("spliced       : %s (replaced docs block: %d bytes)"
          % (os.path.relpath(path, ROOT), len(chunk)))


def main():
    docs_html = build_docs_html()
    assert '"""' not in docs_html, 'triple quote inside the guide body'
    assert not docs_html.endswith("\\"), \
        "trailing backslash would escape the closing raw-string quotes"
    assert '\\"""' not in docs_html, 'escaped-quote sequence in raw body'
    splice_hub(WIN_ADV, docs_html)
    splice_hub(UNIX_ADV, docs_html)
    py_compile.compile(WIN_ADV, doraise=True)
    py_compile.compile(UNIX_ADV, doraise=True)
    a = io.open(WIN_ADV, "rb").read()
    b = io.open(UNIX_ADV, "rb").read()
    assert a == b, "twins drifted after the docs splice"
    print("twins         : byte-identical (%d bytes each)" % len(a))

    # the standalone repo guide file - same content, tokens baked
    baked = (docs_html
             .replace("@@VERSION@@", "3.5.18")
             .replace("@@PORT@@", "9235")
             .replace("@@CFGPATH@@",
                      "C:\\Users\\<you>\\.advprint\\config.json"))
    io.open(OUT_FILE, "w", encoding="utf-8", newline="").write(baked)
    print("repo guide    : %s (%d bytes)"
          % (os.path.relpath(OUT_FILE, ROOT), os.path.getsize(OUT_FILE)))

    # every carried lock string the old release tests pin
    for must in ('id="devapi"', 'href="#devapi"', "9a.", "9b.", "9c.",
                 "9d.", "9e.", "window.advprint", "POST /print",
                 "X-AdvPrint-Token", "^XA", "|center|", "LAN sharing",
                 "Debug mode", "/debug/report", "instant", "auto-queued",
                 "Chrome/Edge/Brave install the extension BY POLICY",
                 'id="d-quick"', 'id="d-install"', 'id="d-print"',
                 'id="d-lan"', 'id="d-ipp"', 'id="d-send"',
                 'id="d-security"', 'id="d-trouble"', 'id="d-api"',
                 'id="d-notes"', "data:image/jpeg;base64,",
                 # v3.5.18 follow-up: section addresses + connect
                 # walkthrough
                 'id="ipp-find"', 'id="ipp-win11"', 'id="ipp-win10"',
                 'id="ipp-mac"', 'id="ipp-linux"', 'id="ipp-android"',
                 'id="ipp-ios"', 'id="ipp-queues"',
                 'data-slug="lan-sharing"', 'data-slug="windows-11"',
                 'data-slug="android"', '/docs/lan-sharing',
                 '/docs/windows-11', '/docs/android', '/content/',
                 'IPP Class Driver', 'Default Print Service',
                 'Add manually', 'AirPrint', 'JetDirect',
                 'ipp://192.168.1.10:631/ipp/print',
                 'class="ex"', 'tocgrid'):
        assert must in docs_html, must
    assert "v3.0.7: Chrome/Edge/Brave" not in docs_html
    print("[DONE] v3.5.18 guide built (template + %d screenshots)"
          % len(CAPTIONS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
