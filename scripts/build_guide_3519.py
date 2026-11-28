#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.19 - build the FRESH, VERSION-FREE guide:
#   1. render scripts/v3519_guide_template.html (the owner's modern
#      design - "ui doc like this modarn design ... or more beter")
#      with the hub tokens left intact (@@PORT@@ / @@CFGPATH@@),
#   2. splice the result into DOCS_HTML in BOTH hub twins
#      (byte-identical, compiles clean),
#   3. drop the "release-notes" slug from DOCS_SLUGS (the fresh guide
#      has no version history section - /docs/release-notes now gets
#      the friendly "no such section" page like any other typo),
#   4. regenerate docs/AdvPrint-Pro-Full-Guide.html from the SAME
#      content (tokens baked for a standard install).
# NO version-related info anywhere: no version pill/badge, no
# "Version 3.5.x" title, no "(v3.5.17)" annotations, no release-notes
# section (the owner: "no version related info needed fresh document
# (Hide - v3.5.17: no need like this) more profetional").
# ============================================================
import io
import os
import re
import py_compile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "scripts", "v3519_guide_template.html")
WIN_ADV = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")
UNIX_ADV = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
OUT_FILE = os.path.join(ROOT, "docs", "AdvPrint-Pro-Full-Guide.html")


def build_docs_html():
    t = io.open(TPL, encoding="utf-8").read()
    # the template ships with the screenshots already inlined
    assert t.count("data:image/jpeg;base64,") == 18, \
        "template must carry the 18 inline screenshots"
    # version-free: the owner's "fresh document" order
    for pat, why in ((r'3\.5\.\d', "version number"),
                     (r'v3\.5', "v-prefixed version"),
                     (r'[Vv]ersion 3\.', "Version 3.x text"),
                     (r'release-notes', "release-notes slug"),
                     (r'd-notes', "release-notes anchor"),
                     (r'EVERY release', "release talk")):
        m = re.findall(pat, t)
        assert not m, "guide must stay version-free (%s x%d)" % (why, len(m))
    # the hub tokens the server replaces per machine
    assert "@@PORT@@" in t and "@@CFGPATH@@" in t
    assert "@@VERSION@@" not in t, \
        "the fresh guide carries no version token at all"
    assert '"""' not in t, "triple quote inside the guide body"
    assert not t.endswith("\\"), \
        "trailing backslash would escape the closing raw-string quotes"
    print("guide html    : %d bytes (18 screenshots inline, version-free)"
          % len(t))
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


def drop_release_notes_slug(path):
    """the fresh guide has no release-notes section -> the slug map
    must not answer /docs/release-notes any more (it becomes a normal
    friendly 404)."""
    src = io.open(path, encoding="utf-8").read()
    old = '    "release-notes": "d-notes",\n'
    if old in src:
        src = src.replace(old, "", 1)
        io.open(path, "w", encoding="utf-8", newline="").write(src)
        print("slug map      : %s (release-notes entry removed)"
              % os.path.relpath(path, ROOT))
    else:
        assert '"release-notes": "d-notes"' not in src, \
            "unexpected release-notes slug shape in %s" % path
        print("slug map      : %s (already clean)"
              % os.path.relpath(path, ROOT))


def main():
    docs_html = build_docs_html()
    drop_release_notes_slug(UNIX_ADV)
    drop_release_notes_slug(WIN_ADV)
    splice_hub(WIN_ADV, docs_html)
    splice_hub(UNIX_ADV, docs_html)
    py_compile.compile(WIN_ADV, doraise=True)
    py_compile.compile(UNIX_ADV, doraise=True)
    a = io.open(WIN_ADV, "rb").read()
    b = io.open(UNIX_ADV, "rb").read()
    assert a == b, "twins drifted after the docs splice"
    print("twins         : byte-identical (%d bytes each)" % len(a))

    # every carried lock string the release tests pin
    for must in ('id="devapi"', 'href="#devapi"', "9a.", "9b.", "9c.",
                 "9d.", "9e.", "window.advprint", "POST /print",
                 "X-AdvPrint-Token", "^XA", "|center|", "LAN sharing",
                 "Debug mode", "/debug/report", "instant", "auto-queued",
                 "Chrome/Edge/Brave install the extension BY POLICY",
                 'id="d-quick"', 'id="d-install"', 'id="d-print"',
                 'id="d-lan"', 'id="d-ipp"', 'id="d-send"',
                 'id="d-security"', 'id="d-trouble"', 'id="d-api"',
                 'id="files"', "data:image/jpeg;base64,",
                 # section addresses + connect walkthrough
                 'id="ipp-find"', 'id="ipp-win11"', 'id="ipp-win10"',
                 'id="ipp-mac"', 'id="ipp-linux"', 'id="ipp-android"',
                 'id="ipp-ios"', 'id="ipp-queues"',
                 'data-slug="lan-sharing"', 'data-slug="windows-11"',
                 '/docs/lan-sharing', '/docs/windows-11',
                 '/docs/android', '/content/',
                 "IPP Class Driver", "Default Print Service",
                 "Add manually", "AirPrint", "JetDirect",
                 "ipp://192.168.1.10:631/ipp/print",
                 'class="ex"', "tocgrid",
                 # the v3.5.19 modern-design elements (the owner: "ui doc
                 # like this modarn design")
                 'class="badge"', 'class="scard"', 'class="about"',
                 "<details class=\"addr\">", 'class="hero-art"',
                 'class="topbar"', 'class="rail"'):
        assert must in docs_html, must
    # the guide documents the installer 1-Run 2-Open-guide flow
    assert "1. Run" in docs_html and "2. Open the guide" in docs_html
    assert "v3.0.7: Chrome/Edge/Brave" not in docs_html
    print("[DONE] v3.5.19 fresh guide built (version-free, modern design)")

    # the standalone repo guide file - same content, tokens baked
    baked = (docs_html
             .replace("@@PORT@@", "9235")
             .replace("@@CFGPATH@@",
                      "C:\\Users\\<you>\\.advprint\\config.json"))
    io.open(OUT_FILE, "w", encoding="utf-8", newline="").write(baked)
    print("repo guide    : %s (%d bytes)"
          % (os.path.relpath(OUT_FILE, ROOT), os.path.getsize(OUT_FILE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
