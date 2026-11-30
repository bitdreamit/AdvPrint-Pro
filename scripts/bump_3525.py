#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.24 -> 3.5.25
#
# v3.5.25 = EXTENSION DELIVERY FIX + THE ONE-CLICK mDNS FIREWALL FIX
# (the owner: "advprint.local only same pc work diffrentpc not work.
#  but main problem download extention crx automatically block by
#  browser not installed and nor download complete browser auto
#  delete this extention .crx fixed 3.5.25 based on 3.5.24")
#
# What this script does (the mechanical, repetitive surface):
#   1. VERSION.txt (single version line)
#   2. BOTH advprint.py twins: VERSION, the VERSION_NAME chain
#      (the 3.5.24 head becomes the CARRIED FROM v3.5.24 chunk) and
#      the CLI help stamp
#   3. console.html (the ONE UI source): every live 3.5.24 stamp
#   4. the 5 extension files (manifest, api.js, i18n.js,
#      options.html, popup.html)
#   5. installer/setup.nsi + installer/deb/DEBIAN/control
#   6. CHANGELOG + README + START-HERE + docs/API.md (v3.5.24
#      history kept - entries accumulate)
#   7. docs/RELEASE-NOTES-v3.5.25.md
#   8. scripts/build-all.py gains the step-22 comment block
#
# The FEATURE edits (engine routes + console cards) are applied
# separately with the editor - this script only carries the stamp.
# ============================================================
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

V_OLD, V_NEW = "3.5.24", "3.5.25"

TWIN_UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
TWIN_WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                        "advprint.py")
CONSOLE = os.path.join(ROOT, "tool", "unix", "hub", "console.html")

# ------------------------------------------------------------
# the v3.5.25 head of VERSION_NAME (kept in the same style: one
# parenthesised string, \" escapes, history chained behind it)
# ------------------------------------------------------------
VN_HEAD = r'''v3.5.25 (CRX SIGNATURE VERIFIED + EXTENSION DELIVERY FIX - THE ZIP WAY IN, THE AUTO-DELETED .CRX OUT - + THE ONE-CLICK mDNS FIREWALL FIX - fresh clean base carried from the 3.5.24 release, the owner: \"advprint.local only same pc work diffrentpc not work. but main problem download extention crx automatically block by browser not installed and nor download complete browser auto delete this extention .crx fixed 3.5.25 based on 3.5.24\" - WHAT SHIPPED IN v3.5.25 - (1) THE EXTENSION ZIP DELIVERY (why the downloaded .crx never became an extension): Chrome's Safe Browsing flags a .crx downloaded from outside the Chrome Web Store as a dangerous file and DELETES it the moment the download completes (\"This file may be dangerous\"), and Chrome has refused to open a .crx file by hand for years - the .crx was never meant for humans, it is the POLICY-INSTALLER + CHROME-UPDATER payload; so v3.5.25 ships the HUMAN path: the hub now embeds the whole unpacked extension as a ZIP (EXT_ZIP_B64, filled by the same embed step that carries the ONE UI) and serves it OPEN at /extension/advprint-pro-extension.zip (application/zip + attachment; fallbacks: a newer AdvPrint-Pro-Extension-*.zip dropped next to the crx wins, a source-tree run zips extension/ on the fly), so ANY PC on the LAN downloads the ZIP over ip:port, unzips it and Load-unpacked it - the install that works on Chrome, Edge, Brave, Vivaldi, Chromium and Opera with Developer mode, no Store, no policy, no .crx download to delete. (2) THE CONSOLE LEADS WITH THE ZIP WAY: the Extension tab's first card is now \"Install on this PC - the ZIP way\" with the one-click Download extension ZIP button and the 4-step Load-unpacked guide (unzip, chrome://extensions, Developer mode ON + Load unpacked, pick the folder with manifest.json; Firefox about:debugging temporary note included), the old Download CRX button is re-labelled Download CRX (policy only) with a readable warning that Chrome DELETES .crx downloads (the .crx endpoints stay for the ExtensionInstallForcelist policy installer and Chrome's updater - the machine paths that DO work), and /extension/info carries zip_url + the same hint while the /extension landing page leads with the ZIP + steps. (3) THE ONE-CLICK mDNS FIREWALL FIX (why the name still resolved on ONE PC only on real LANs): POST /tool action fix-mdns-firewall runs ONE elevated netsh (the same single-UAC shape as fw-allow) that deletes + re-adds the 'AdvPrint Pro mDNS' UDP 5353 inbound rule, resets the 30 s check cache, re-checks and audits - and the LAN Domain card grows a Fix firewall (UAC) button shown whenever hub_mdns_fw is false, so a portable install, a cleanup tool or a deleted rule no longer requires re-running the Setup exe; the card note now also says ANDROID BROWSERS DO NOT RESOLVE .local NAMES AT ALL (use the ip:port link or the QR on Android - the OS add-printer path DOES speak mDNS), next to the AP-isolation hint. '''

CHANGELOG_ENTRY = '''## v3.5.25 - EXTENSION DELIVERY FIX - THE ZIP WAY IN, THE AUTO-DELETED .CRX OUT + THE ONE-CLICK mDNS FIREWALL FIX (2026-11-30)

The owner: "advprint.local only same pc work diffrentpc not work. but
main problem download extention crx automatically block by browser not
installed and nor download complete browser auto delete this extention
.crx fixed 3.5.25 based on 3.5.24".

- THE EXTENSION ZIP DELIVERY: Chrome's Safe Browsing flags a .crx
  downloaded from outside the Chrome Web Store as a dangerous file and
  DELETES it the moment the download completes, and Chrome refuses to
  open a .crx by hand at all - the .crx was never meant for humans.
  The hub now embeds the unpacked extension as a ZIP (EXT_ZIP_B64,
  filled by the same embed step that carries the ONE UI) and serves it
  OPEN at `/extension/advprint-pro-extension.zip` (attachment; a newer
  `AdvPrint-Pro-Extension-*.zip` dropped next to the crx wins, a
  source-tree run zips `extension/` on the fly). Any PC on the LAN
  downloads the ZIP over ip:port, unzips and Load-unpacked it - the
  install that works on Chrome / Edge / Brave / Vivaldi / Chromium /
  Opera with Developer mode, no Store, no policy.
- THE CONSOLE LEADS WITH THE ZIP WAY: the Extension tab's first card
  is "Install on this PC - the ZIP way" (one-click Download extension
  ZIP + the 4-step Load-unpacked guide + the Firefox temporary note);
  the old Download CRX button is re-labelled "Download CRX (policy
  only)" with a readable warning that Chrome DELETES .crx downloads -
  the .crx endpoints stay for the ExtensionInstallForcelist policy
  installer and Chrome's updater (the machine paths that DO work);
  /extension/info carries zip_url and the /extension landing page
  leads with the ZIP + steps.
- THE ONE-CLICK mDNS FIREWALL FIX: POST /tool action
  `fix-mdns-firewall` runs ONE elevated netsh (single UAC prompt, the
  fw-allow shape) that deletes + re-adds the "AdvPrint Pro mDNS"
  UDP 5353 inbound rule, resets the 30 s check cache, re-checks and
  audits; the LAN Domain card grows a "Fix firewall (UAC)" button
  shown whenever hub_mdns_fw is false - a portable install, a cleanup
  tool or a deleted rule no longer requires re-running Setup.
- ANDROID NOTE: the Domain card note now also says Android browsers do
  not resolve .local names at all (use the ip:port link or the QR on
  Android - the OS add-printer path DOES speak mDNS).
- Carried unchanged: the 3.5.24 DOMAIN MODE RELIABILITY (resolver
  drain fix, RFC 6762 answer polish, default advprint.local +
  migration, QR/caption match, hub_mdns_fw diagnosis), the 3.5.23
  DOMAIN MODE (ip:port AND domain:port, custom unique domain, conflict
  rename, ipp:// doc fix) and every older feature.

CARRIED UNCHANGED: the 3.5.24 DOMAIN MODE RELIABILITY (the name
resolves on OTHER devices - the drain fix; default advprint.local; the
QR/caption match) and the full history below.

'''

README_ENTRY = '''## What's new in v3.5.25 (EXTENSION DELIVERY FIX - the ZIP way in, the auto-deleted .CRX out, the one-click mDNS firewall fix)

- **Chrome no longer eats the extension install.** Chrome's Safe
  Browsing flags a `.crx` downloaded from outside the Web Store as
  dangerous and deletes it on completion - so the hub now serves the
  unpacked extension as a **ZIP** at
  `/extension/advprint-pro-extension.zip`, and the Console Extension
  tab leads with a one-click **Download extension ZIP** button plus
  the 4-step *Load unpacked* guide (chrome://extensions -> Developer
  mode -> Load unpacked). The `.crx` endpoints stay for the policy
  installer and Chrome's updater - the machine paths that work.
- **One-click mDNS firewall fix.** If other devices still cannot
  resolve `advprint.local`, the LAN Domain card shows a **Fix firewall
  (UAC)** button (POST /tool `fix-mdns-firewall`) that re-adds the
  "AdvPrint Pro mDNS" UDP 5353 rule with one elevated netsh - no
  Setup re-run needed. The note also says Android browsers do not
  resolve `.local` names (use the IP link or the QR there).
- Details: RELEASE-NOTES-v3.5.25.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.25 - EXTENSION DELIVERY FIX + THE mDNS FIREWALL FIX
Chrome DELETES a downloaded .crx (Safe Browsing: "This file may be
dangerous") and refuses to open one by hand - that is why the
extension never installed from the .crx link. The .crx is only for the
policy installer / Chrome's updater. THE HUMAN WAY IS THE ZIP: Console
> Extension > "Download extension ZIP" (or open
http://127.0.0.1:9235/extension/advprint-pro-extension.zip) -> unzip
-> chrome://extensions -> Developer mode ON -> Load unpacked -> pick
the unzipped folder. Works on Chrome / Edge / Brave / Vivaldi /
Chromium / Opera, from ANY PC on the LAN. If advprint.local still only
opens on the hub PC, press the new "Fix firewall (UAC)" button on the
LAN tab (re-adds the UDP 5353 rule, one UAC prompt) - and note Android
browsers do not resolve .local names at all: on Android use the
ip:port link or the QR.


'''

API_ENTRY = '''**v3.5.25 - EXTENSION DELIVERY FIX:** the hub serves the unpacked
extension as a ZIP at the open endpoint
`GET /extension/advprint-pro-extension.zip` (Content-Type
`application/zip`, `Content-Disposition: attachment`) - Chrome deletes
a downloaded `.crx`, so humans install via ZIP + *Load unpacked*;
`/extension/info` adds `zip_url`. New `POST /tool` action
`fix-mdns-firewall` (Windows): one elevated netsh re-adds the
"AdvPrint Pro mDNS" UDP 5353 inbound rule and resets the check cache.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.25 - EXTENSION DELIVERY FIX

**THE ZIP WAY IN, THE AUTO-DELETED .CRX OUT + THE ONE-CLICK mDNS FIREWALL FIX**

Base: v3.5.24 (fresh clean base). The owner: "advprint.local only same
pc work diffrentpc not work. but main problem download extention crx
automatically block by browser not installed and nor download complete
browser auto delete this extention .crx fixed 3.5.25 based on 3.5.24".

## What v3.5.25 changes

### 1. THE EXTENSION ZIP DELIVERY (the .crx auto-delete fix)

Chrome's Safe Browsing flags a `.crx` downloaded from outside the
Chrome Web Store as a dangerous file and DELETES it the moment the
download completes ("This file may be dangerous, so Chrome has blocked
it"), and Chrome has refused to open a `.crx` file by hand for years.
The `.crx` was never meant for humans - it is the payload for the
ExtensionInstallForcelist policy installer and Chrome's own updater,
and both of those machine paths keep working untouched.

The HUMAN path in v3.5.25 is the ZIP:

- the hub embeds the whole unpacked extension as a ZIP (`EXT_ZIP_B64`,
  filled by the same embed step that carries the ONE UI console) and
  serves it OPEN at `/extension/advprint-pro-extension.zip`
  (`Content-Type: application/zip`,
  `Content-Disposition: attachment; filename="AdvPrint-Pro-Extension-<V>.zip"`),
- precedence: a NEWER `AdvPrint-Pro-Extension-*.zip` dropped next to
  the crx wins (the IT-admin drop-in story), then the embedded copy,
  then a source-tree run zips `extension/` on the fly,
- install = download ZIP on ANY PC of the LAN (ip:port) -> unzip ->
  chrome://extensions -> Developer mode ON -> **Load unpacked** ->
  pick the folder with `manifest.json` - works on Chrome, Edge,
  Brave, Vivaldi, Chromium and Opera, no Store, no policy, no admin,
- Firefox: about:debugging -> Load Temporary Add-on (temporary until
  restart - Firefox requires store signing for a permanent install).

### 2. THE CONSOLE LEADS WITH THE ZIP WAY

- the Extension tab's FIRST card is now "Install on this PC - the ZIP
  way": the one-click **Download extension ZIP** button + the 4-step
  guide + the Firefox note,
- the old **Download CRX** button is re-labelled **Download CRX
  (policy only)** with a readable warning that Chrome DELETES .crx
  downloads,
- `/extension/info` carries `zip_url`; the `/extension` landing page
  leads with the ZIP + the same steps (also reachable from any phone
  browser at http://<hub-ip>:9235/extension).

### 3. THE ONE-CLICK mDNS FIREWALL FIX

If `advprint.local` still resolves only on the hub PC:

- `POST /tool` action `fix-mdns-firewall` (Windows) runs ONE elevated
  netsh (a single UAC prompt, the same shape as `fw-allow`) that
  deletes + re-adds the **"AdvPrint Pro mDNS" UDP 5353 inbound** rule,
  resets the 30 s check cache, re-checks and audits the change,
- the LAN tab Domain card shows a **Fix firewall (UAC)** button
  whenever `hub_mdns_fw` is false - a portable install, a cleanup tool
  or a deleted rule no longer requires re-running the Setup exe,
- the card note now also says **Android browsers do not resolve .local
  names at all** - on Android use the ip:port link or the QR (the
  Android OS add-printer path DOES speak mDNS), next to the
  AP-isolation hint.

### 4. Kept from 3.5.24 (unchanged)

The resolver drain fix (every packet answered), the RFC 6762 answer
polish (QU unicast / no echoed questions / per-interface joins), the
default domain advprint.local with the one-time migration, the
QR/caption match and the `hub_mdns_fw` diagnosis.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.25.exe` over 3.5.24 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key), then Console > Extension > **Download extension
ZIP**. If the domain still does not resolve from other devices, press
**Fix firewall (UAC)** on the LAN tab.
'''

# ------------------------------------------------------------
def rep(path, old, new, count=1):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(old)
    assert n >= count, "%s: %d x %r" % (path, n, old[:60])
    t = t.replace(old, new, count)
    io.open(path, "w", encoding="utf-8").write(t)
    print("  %-52s ok" % os.path.relpath(path, ROOT))


def blanket(path):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(V_OLD)
    assert n > 0, "%s: no %s stamps" % (path, V_OLD)
    t = t.replace(V_OLD, V_NEW)
    io.open(path, "w", encoding="utf-8").write(t)
    print("  %-52s ok (%d stamps)" % (os.path.relpath(path, ROOT), n))


def bump_twin(path):
    t = io.open(path, encoding="utf-8").read()
    # 1. VERSION
    t = t.replace('VERSION = "%s"' % V_OLD, 'VERSION = "%s"' % V_NEW, 1)
    # 2. VERSION_NAME surgery: the 3.5.24 head becomes the carried chunk
    i = t.index('VERSION_NAME = ("')
    j = t.index('")\n', i)
    cur = t[i + len('VERSION_NAME = ("'):j]
    k = cur.index("CARRIED FROM v3.5.23 UNCHANGED")
    head3524 = cur[:k]
    assert head3524.startswith("v%s (CRX SIGNATURE VERIFIED" % V_OLD)
    new_name = (VN_HEAD + "CARRIED FROM v%s UNCHANGED - " % V_OLD
                + head3524 + cur[k:])
    t = t[:i] + 'VERSION_NAME = ("' + new_name + t[j:]
    # 3. the CLI help stamp
    t = t.replace("AdvPrint Pro (Advanced Printer) %s" % V_OLD,
                  "AdvPrint Pro (Advanced Printer) %s" % V_NEW)
    io.open(path, "w", encoding="utf-8").write(t)
    print("  %-52s ok (VERSION + VERSION_NAME + CLI)"
          % os.path.relpath(path, ROOT))


def main():
    print("== bump %s -> %s ==" % (V_OLD, V_NEW))

    print("[1] VERSION.txt")
    blanket(os.path.join(ROOT, "VERSION.txt"))

    print("[2] the hub twins")
    bump_twin(TWIN_UNIX)
    bump_twin(TWIN_WIN)

    print("[3] console.html")
    blanket(CONSOLE)

    print("[4] the extension files")
    for rel in ("manifest.json", os.path.join("content", "api.js"),
                "i18n.js", "options.html", "popup.html"):
        blanket(os.path.join(ROOT, "extension", rel))

    print("[5] installers")
    blanket(os.path.join(ROOT, "installer", "setup.nsi"))
    blanket(os.path.join(ROOT, "installer", "deb", "DEBIAN", "control"))

    print("[6] CHANGELOG / README / START-HERE / API")
    ch = os.path.join(ROOT, "CHANGELOG.md")
    rep(ch, "## v%s - DOMAIN MODE RELIABILITY" % V_OLD,
        CHANGELOG_ENTRY + "## v%s - DOMAIN MODE RELIABILITY" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (DOMAIN MODE RELIABILITY" % V_OLD,
        README_ENTRY + "## What's new in v%s (DOMAIN MODE RELIABILITY"
        % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - DOMAIN MODE RELIABILITY" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - DOMAIN MODE RELIABILITY"
        % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - DOMAIN MODE RELIABILITY:**" % V_OLD,
        API_ENTRY + "**v%s - DOMAIN MODE RELIABILITY:**" % V_OLD)

    print("[7] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[8] build-all.py step-22 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step22 = '''#  22. v3.5.25 EXTENSION DELIVERY FIX (the owner: "advprint.local
#      only same pc work diffrentpc not work. but main problem
#      download extention crx automatically block by browser not
#      installed and nor download complete browser auto delete this
#      extention .crx fixed 3.5.25 based on 3.5.24").
#      (1) THE EXTENSION ZIP DELIVERY - the hub embeds the unpacked
#      extension as a ZIP (EXT_ZIP_B64 via the embed step) and serves
#      it OPEN at /extension/advprint-pro-extension.zip - Chrome
#      DELETES a downloaded .crx (Safe Browsing), so humans install
#      via ZIP + Load unpacked; the .crx endpoints stay for the
#      policy installer + Chrome's updater. (2) the ONE UI Extension
#      tab leads with "Install on this PC - the ZIP way" (one-click
#      Download extension ZIP + the 4-step Load-unpacked guide), the
#      Download CRX button is re-labelled (policy only). (3) the
#      ONE-CLICK mDNS FIREWALL FIX - POST /tool fix-mdns-firewall
#      (one elevated netsh, single UAC) re-adds the 'AdvPrint Pro
#      mDNS' UDP 5353 rule; the LAN Domain card grows the Fix
#      firewall (UAC) button; the note says Android browsers do not
#      resolve .local names.
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "22. v3.5.25 EXTENSION DELIVERY FIX" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step22 + anchor, 1)
    io.open(ba, "w", encoding="utf-8").write(t)
    print("  %-52s ok" % "scripts/build-all.py")

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
