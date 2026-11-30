#!/usr/bin/env python3
"""AdvPrint Pro - re-embed the ONE UI console + the extension ZIP into the hub.

v3.2.8: one version-agnostic replacement for the per-release
embed_console_v3XX.py helpers. The A-to-Z guide's build step 2:

    python3 scripts/embed_console.py

reads tool/unix/hub/console.html (the ONE UI source) and writes it into
the CONSOLE_HTML r-string of BOTH advprint.py copies (unix hub + windows
portable), then mirrors console.html itself to the windows portable hub
so all three files stay byte-consistent. A stale embed means a stale
UI - always run this after editing console.html, before build-all.sh.

v3.5.25 EXTENSION DELIVERY FIX: the same step now also packs the
unpacked extension (the ROOT/extension directory, manifest.json at the
zip root) into a deterministic zip and writes its base64 into the
EXT_ZIP_B64 constant of BOTH advprint.py copies. The hub serves that
zip OPEN at /extension/advprint-pro-extension.zip - Chrome deletes a
downloaded .crx (Safe Browsing), so the ZIP + Load-unpacked flow is the
HUMAN install path (the .crx stays for the policy installer and
Chrome's updater). A stale embed means the hub offers no zip (404) -
always run this before build-all.sh too.
"""

import base64
import io
import os
import re
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tool", "unix", "hub", "console.html")
HUBS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]
WINSRC = SRC
WINDST = os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html")
OPEN = 'CONSOLE_HTML = r"""'
CLOSE = '\n"""'
EXT_DIR = os.path.join(ROOT, "extension")
EXT_ZIP_RE = re.compile(r'^EXT_ZIP_B64 = ".*"$', re.M)


def _ext_zip_bytes():
    """The unpacked extension as a deterministic zip (manifest.json at
    the ROOT of the archive - Load unpacked needs that)."""
    if not os.path.isfile(os.path.join(EXT_DIR, "manifest.json")):
        sys.exit("extension/manifest.json not found - not the unpacked "
                 "extension source dir")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, names in os.walk(EXT_DIR):
            dirs.sort()
            for name in sorted(names):
                full = os.path.join(root, name)
                arc = os.path.relpath(full, EXT_DIR).replace(os.sep, "/")
                zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                with open(full, "rb") as fh:
                    zf.writestr(zi, fh.read())
    return buf.getvalue()


def main():
    html = open(SRC, encoding="utf-8").read()
    if "<!DOCTYPE html>" not in html[:200]:
        sys.exit("console.html does not look like the ONE UI (no doctype)")
    if "</html>" not in html[-200:]:
        sys.exit("console.html does not end with </html>")
    if CLOSE.replace("\n", "") in html[:-1]:
        sys.exit('console.html contains a """ sequence - the r-string '
                 "embed would break; reword that part of the UI source")
    block = OPEN + html + CLOSE   # v3.2.9 fix: keep the \n before the closing quotes
    zdata = _ext_zip_bytes()
    zb64 = base64.b64encode(zdata).decode("ascii")
    # sanity: the zip really carries manifest.json at the root
    with zipfile.ZipFile(io.BytesIO(zdata)) as zf:
        names = zf.namelist()
        if "manifest.json" not in names:
            sys.exit("the packed extension zip has no manifest.json at "
                     "the zip root: %r" % names[:8])
    for path in HUBS:
        text = open(path, encoding="utf-8").read()
        i = text.find(OPEN)
        if i < 0:
            sys.exit("CONSOLE_HTML not found in " + path)
        j = text.find(CLOSE, i + len(OPEN))
        if j < 0:
            sys.exit("closing delimiter not found in " + path)
        if "</html>" not in text[max(i, j - 200):j]:
            sys.exit("closing delimiter looks wrong in " + path)
        text = text[:i] + block + text[j + len(CLOSE):]
        new_text, n = EXT_ZIP_RE.subn('EXT_ZIP_B64 = "%s"' % zb64, text)
        if n != 1:
            sys.exit("EXT_ZIP_B64 placeholder not found (or found %d "
                     "times) in %s" % (n, path))
        text = new_text
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("embedded console.html -> %s (%d bytes)" % (path, len(block)))
        print("embedded extension zip -> %s (%d bytes b64)"
              % (path, len(zb64)))
    shutil.copyfile(WINSRC, WINDST)
    print("console.html -> " + WINDST)
    a = open(HUBS[0], "rb").read()
    b = open(HUBS[1], "rb").read()
    print("advprint.py copies identical: %s" % (a == b))


if __name__ == "__main__":
    main()
