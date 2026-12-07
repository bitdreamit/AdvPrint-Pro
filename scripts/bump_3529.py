#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.28 -> 3.5.29
# (THE SIMPLE CONNECT - the feature edits already landed on the
# 3.5.28 tree via patch_3529_engine.py / patch_3529_console.py /
# patch_3529_ext.py; this bump moves every version surface.)
# ============================================================
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

V_OLD, V_NEW = "3.5.28", "3.5.29"

# the ONE SOURCE LINE written into both hub twins (kept byte-identical
# with the line the bump writes: inner double quotes escaped as \" and
# NO closing paren - the historic CARRIED-FROM continuation lines below
# it finish the implicit string concatenation).
VERSION_NAME_LINE = 'VERSION_NAME = ("v3.5.29 (THE SIMPLE CONNECT - ONE ADDRESS + ONE TOKEN + ONE CONNECT BUTTON - THE HUB SHOWS THE CONNECTIONS LIST - THE MODE PICKS ITSELF FROM THE TYPED ADDRESS - THE EXTENSION\'S OWN OPTIONS VIEW ON A CENTER HUB - based on the 3.5.28 THE SETUP PANEL release, the owner: \\"no install hub only chrome extention center pc ip:port and token add click connect but not connect it centerbub is too complecacted give mescreen shoot and update documentatoion docs also. connect extention hit center hub then center hub show list then connect alow simple process and fast connect need now fleet is very complected no one can connect now. update simlesimply and profetional and easy and extention when connect other it option gose ui access own related\\" - WHAT SHIPPED IN v3.5.29 - (1) POST /connect/pair + GET /connect/status (THE SIMPLE CONNECT endpoints): ONE pairing call on EVERY hub role - the extension sends {ext_id, name, version} + the hub token, the hub answers with its name / version / default printer and registers the extension in the node registry (name \\"Extension \\u00b7 ...\\", approved=1 - THE TOKEN IS THE APPROVAL, no role switch, no join link, no PENDING friction on the simple path); a wrong token answers 401 with the exact fix in plain words, and the pair is audited (connect.pair / connect.pair_denied). (2) THE CONNECTIONS CARD (Console > Fleet, FIRST card on EVERY role): the extensions + PCs paired with THIS hub - ONLINE chips, Approve when pending, Remove - with the one-paragraph how-to (extension > Setup > this hub\'s address + token > Connect); GET /fleet/nodes answers on EVERY role now (the central-only gate is gone) and the old full-column table stays for the central role as Fleet detail. (3) THE POPUP (extension): the setup panel is now SIMPLE CONNECT - the mode radio picks ITSELF from the typed address (loopback = this PC\'s hub, anything else = the center / other PC\'s hub), the address field is always editable, and the Connect press does the REAL handshake (background hubConnect POSTs /connect/pair) so the pill goes green WITH the hub\'s own name (Connected - <hub> (hub v3.5.29)) or the popup shows the EXACT reason: wrong token vs cannot-reach + the TCP 9235 firewall hint. (4) THE EXTENSION\'S OWN OPTIONS VIEW: when the extension prints through ANOTHER PC\'s hub, the options page stops jumping into the console and shows ONLY its own related settings - the hub name/version/default printer line, MY PRINTER ON THIS HUB (the per-hub advPrinterMem choice, remembered per hub ip:port), MY PRINT HISTORY ON THIS HUB (extHistory slice + clear) and the two buttons (open this hub\'s console / use this PC\'s hub). (5) CARRIED: the whole 3.5.28 SETUP PANEL + per-hub printer memory + per-hub history + FLEET PREMIUM + SECURE, the 3.5.27 THE FLEET, the 3.5.26 ONE PRINTER IP, the 3.5.25 ZIP delivery and every older feature, untouched."'

CHANGELOG_ENTRY = '''## v3.5.29 - THE SIMPLE CONNECT - ONE ADDRESS + ONE TOKEN + ONE CONNECT (2026-12-07)

The owner: "no install hub only chrome extention center pc ip:port
and token add click connect but not connect it centerbub is too
complecacted give mescreen shoot and update documentatoion docs also.
connect extention hit center hub then center hub show list then
connect alow simple process and fast connect need now fleet is very
complected no one can connect now. update simlesimply and profetional
and easy and extention when connect other it option gose ui access
own related".

- THE SIMPLE CONNECT endpoints: POST `/connect/pair` + GET
  `/connect/status` work on EVERY hub role (standalone included).
  The extension sends its id + name + version with the hub token;
  the hub answers with its name / version / default printer and
  lists the extension in its registry. The TOKEN IS THE APPROVAL -
  no role switch, no join link, no PENDING friction on the simple
  path. Wrong token = 401 with the exact fix in plain words.
- THE CONNECTIONS CARD (Console > Fleet, first card, every role):
  the extensions + PCs paired with THIS hub - ONLINE chips, Remove,
  Approve when pending - plus the one-paragraph how-to. The old
  full-column table stays for the central role as Fleet detail.
- THE POPUP: the setup panel is now SIMPLE CONNECT - the mode picks
  itself from the typed address (loopback = this PC's hub, anything
  else = the center) and Connect does the REAL handshake: the pill
  goes green with the hub's own name, or the popup shows the exact
  reason (wrong token / cannot reach + the TCP 9235 firewall hint).
- THE EXTENSION'S OWN OPTIONS VIEW: when printing through ANOTHER
  PC's hub the options page shows ONLY the extension's own related
  settings - its printer choice + its own history on THAT hub -
  instead of dragging the user into the full console.
- Carried unchanged: the whole 3.5.28 THE SETUP PANEL + FLEET
  PREMIUM & SECURE, the 3.5.27 THE FLEET, the 3.5.26 THE ONE
  PRINTER IP, the 3.5.25 ZIP delivery and every older feature.

CARRIED UNCHANGED: the 3.5.28 THE SETUP PANEL release and the full
history below.

'''

README_ENTRY = '''## What's new in v3.5.29 (THE SIMPLE CONNECT - one address + one token + one Connect)

- **Connect to the center PC in ONE step.** Extension > Setup: type
  the center PC's address (`http://192.168.1.102:9235`), paste the
  hub token, press Connect. The mode picks itself from the address
  and the hub answers with its own name - the pill goes green, or
  the popup tells you the exact reason (wrong token / firewall).
- **The hub shows the list.** Console > Fleet > Connections (the
  first card on EVERY hub) lists every extension + PC paired with
  this hub - ONLINE chips + Remove.
- **The extension's own options view.** When it prints through the
  center hub, its Options page shows its own printer choice and its
  own history on that hub - nothing else.
- Details: RELEASE-NOTES-v3.5.29.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.29 - THE SIMPLE CONNECT
Connect to a center PC in ONE step: extension > Setup > the center
PC's address (http://192.168.1.102:9235) + the hub token > Connect.
The mode picks itself, the hub answers with its name and lists the
extension in Console > Fleet > Connections, and the extension's
Options page keeps showing only ITS OWN printer + history on that
hub. No join link, no role switch, no PENDING friction.

'''

API_ENTRY = '''**v3.5.29 - THE SIMPLE CONNECT:** new POST `/connect/pair`
(`{ext_id, name, version}` + the hub token via the
`X-AdvPrint-Token` header or the body - answers
`{ok, approved:true, hub_name, hub_version, hub_url, role,
default_printer, printers_count, central}` and registers the
extension in the node registry; 401 with a plain-words fix when the
token is wrong) and GET `/connect/status` (the same answer, for the
popup's fast refresh); `/fleet/nodes` answers on EVERY role now (the
central-only gate is gone - a standalone hub lists the extensions +
PCs paired with IT). The EXTENSION gains: the popup's mode radio
picks itself from the typed address, `hubConnect` performs the real
pair handshake and answers `hub_name` / `hub_version` /
`default_printer` (+ the exact error), and the options page shows
the extension's OWN panel (its per-hub printer choice via
`advPrinterMem` + its `extHistory` slice) when it prints through
another PC's hub.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.29 - THE SIMPLE CONNECT

**ONE ADDRESS + ONE TOKEN + ONE CONNECT BUTTON - THE HUB SHOWS THE
CONNECTIONS LIST - THE EXTENSION'S OWN OPTIONS VIEW**

Base: v3.5.28 (THE SETUP PANEL). The owner: "no install hub only
chrome extention center pc ip:port and token add click connect but
not connect it centerbub is too complecacted give mescreen shoot and
update documentatoion docs also. connect extention hit center hub
then center hub show list then connect alow simple process and fast
connect need now fleet is very complected no one can connect now.
update simlesimply and profetional and easy and extention when
connect other it option gose ui access own related".

## Why "Connect" did nothing in 3.5.28 - and what v3.5.29 does

In 3.5.28 the popup's Connect only SAVED the address - it never
shook hands with the hub, so a wrong token or a blocked port stayed
invisible (the pill kept its generic offline text). And the hub only
listed connections when it was switched to the CENTRAL role first -
a step nobody knew about. v3.5.29 turns connect into ONE honest
call that answers either "connected - here is the hub's name" or
the EXACT reason it failed, and the hub shows every extension that
pairs with it on EVERY role.

## What v3.5.29 changes

### 1. THE SIMPLE CONNECT (the extension popup)

- ONE address field (always editable) + ONE token field + ONE
  Connect button.
- The mode radio **picks itself** from the typed address:
  `127.0.0.1` / `localhost` = this PC's hub, anything else = the
  center / other PC's hub. No mode knowledge needed.
- Connect performs the REAL handshake (`POST /connect/pair` with the
  extension id + the token). On success the pill goes green and the
  popup names the hub: `Connected - <hub name> (hub v3.5.29) - the
  hub lists this extension in its Connections card`. On failure the
  popup shows the exact reason:
  - wrong token -> *"wrong pairing token - copy the hub token from
    that PC's console (the Token chip in the top bar)"*,
  - network/firewall -> *"cannot reach http://... - check the
    IP:port and the Windows firewall on that PC (allow inbound TCP
    9235)"*.

### 2. THE SIMPLE CONNECT endpoints (the hub, every role)

- `POST /connect/pair` - the extension's ip:port + token handshake.
  The token IS the approval: no role switch, no join link, no
  PENDING friction. The hub answers with its name, version, URL,
  role, default printer + printer count, and registers the
  extension in the node registry (`Extension - <name>`, approved).
  Wrong token = 401 with the fix in plain words. Audited
  (`connect.pair` / `connect.pair_denied`).
- `GET /connect/status` - the same answer for the popup's fast
  refresh and the options page.

### 3. THE CONNECTIONS CARD (Console > Fleet, first card, every role)

- The hub shows the list: every extension + PC paired with THIS hub
  - ONLINE chips, version, last seen, Remove; Approve appears when
  premium approval mode holds a row PENDING.
- One-paragraph how-to right under the table (extension > Setup >
  this hub's address + token > Connect).
- `GET /fleet/nodes` answers on EVERY role now - a standalone hub
  still lists the extensions paired with IT. The old full-column
  table stays for the central role as "Fleet detail".

### 4. THE EXTENSION'S OWN OPTIONS VIEW ("its own related UI")

When the extension prints through ANOTHER PC's hub, its Options page
no longer drags the user into the full console - it shows ONLY the
extension's own related settings:

- the hub line (name, version, the hub's default printer),
- **MY PRINTER ON THIS HUB** - the extension's own choice,
  remembered per hub ip:port (`advPrinterMem`; the hub default
  stays the default),
- **MY PRINT HISTORY ON THIS HUB** - the extension's own slice
  (`extHistory`) + clear,
- open this hub's console / use this PC's hub.

### 5. Kept from 3.5.28 (unchanged)

THE SETUP PANEL, the per-hub printer memory, the per-hub own
history, FLEET PREMIUM (approve / node limit / history retention) +
FLEET SECURE (rotate join link / rate limit / audit), THE FLEET
roles, THE ONE PRINTER IP, the ZIP delivery - everything works
exactly as before; the new endpoints ADD the simple path without
touching the advanced fleet path.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.29.exe` over 3.5.28 (config / printers /
history kept), chrome://extensions -> Reload (extension ID
unchanged, same signing key). Then: extension > Setup > the center
PC's `ip:port` + the hub token (the Token chip in the hub console's
top bar) > Connect. The hub's Fleet tab shows the connection
immediately. Firewall one-time on the center PC: `netsh advfirewall
firewall add rule name="AdvPrint Hub" dir=in action=allow
protocol=TCP localport=9235`.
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


def bump_hub(path):
    """VERSION + VERSION_NAME in one hub twin."""
    t = io.open(path, encoding="utf-8").read()
    assert 'VERSION = "%s"' % V_OLD in t, path
    t = t.replace('VERSION = "%s"' % V_OLD, 'VERSION = "%s"' % V_NEW, 1)
    lines = t.split("\n")
    hit = 0
    for i, ln in enumerate(lines):
        if ln.startswith('VERSION_NAME = ("v%s' % V_OLD):
            lines[i] = VERSION_NAME_LINE
            hit += 1
            break
    assert hit == 1, "VERSION_NAME line not found in %s" % path
    io.open(path, "w", encoding="utf-8").write("\n".join(lines))
    print("  %-52s ok" % os.path.relpath(path, ROOT))


def main():
    print("== bump %s -> %s ==" % (V_OLD, V_NEW))

    print("[1] installers")
    blanket(os.path.join(ROOT, "installer", "setup.nsi"))
    blanket(os.path.join(ROOT, "installer", "deb", "DEBIAN", "control"))

    print("[2] the version carrier files")
    vt = os.path.join(ROOT, "VERSION.txt")
    io.open(vt, "w", encoding="utf-8", newline="\n").write(
        "AdvPrint Pro (Advanced Printer) %s - built 2026-12-07\n"
        "by Bit Dream IT - Innovative Healthcare Solutions\n" % V_NEW)
    print("  %-52s ok" % "VERSION.txt")

    print("[3] the hub twins (VERSION + VERSION_NAME)")
    for rel in (os.path.join("tool", "unix", "hub", "advprint.py"),
                os.path.join("tool", "windows", "portable", "hub",
                             "advprint.py")):
        bump_hub(os.path.join(ROOT, rel))

    print("[4] CHANGELOG / README / START-HERE / API")
    ch = os.path.join(ROOT, "CHANGELOG.md")
    rep(ch, "## v%s - THE SETUP PANEL + THE ONE CHOICE PER HUB + FLEET"
            " PREMIUM & SECURE (2026-12-06)" % V_OLD,
        CHANGELOG_ENTRY + "## v%s - THE SETUP PANEL + THE ONE CHOICE"
        " PER HUB + FLEET PREMIUM & SECURE (2026-12-06)" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (THE SETUP PANEL + per-hub printer"
            " memory + FLEET PREMIUM & SECURE)" % V_OLD,
        README_ENTRY + "## What's new in v%s (THE SETUP PANEL +"
        " per-hub printer memory + FLEET PREMIUM & SECURE)" % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - THE SETUP PANEL + PER-HUB MEMORY +"
            " FLEET" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - THE SETUP PANEL +"
        " PER-HUB MEMORY + FLEET" % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - FLEET PREMIUM + SECURE:**" % V_OLD,
        API_ENTRY + "**v%s - FLEET PREMIUM + SECURE:**" % V_OLD)

    print("[5] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[6] build-all.py step-26 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step26 = '''#  26. v3.5.29 THE SIMPLE CONNECT (the owner: "no install hub
#      only chrome extention center pc ip:port and token add click
#      connect but not connect it centerbub is too complecacted
#      give mescreen shoot and update documentatoion docs also.
#      connect extention hit center hub then center hub show list
#      then connect alow simple process and fast connect need now
#      fleet is very complected no one can connect now. update
#      simlesimply and profetional and easy and extention when
#      connect other it option gose ui access own related").
#      (1) POST /connect/pair + GET /connect/status - the ONE
#      pairing call on EVERY hub role; the token IS the approval;
#      the extension lands in the node registry (Extension - ...,
#      approved) and the answer names the hub + its default
#      printer; 401 carries the plain-words fix. (2) THE
#      CONNECTIONS CARD first on Console > Fleet on EVERY role
#      (ONLINE chips, Remove, Approve when pending) +
#      /fleet/nodes on every role (the central-only gate is gone).
#      (3) THE POPUP: the mode radio picks itself from the typed
#      address and Connect does the REAL handshake - the pill goes
#      green with the hub's name or the exact reason (wrong token
#      / firewall TCP 9235). (4) THE EXTENSION'S OWN OPTIONS VIEW
#      on a center hub: its own printer choice + its own history.
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "26. v3.5.29 THE SIMPLE CONNECT" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step26 + anchor, 1)
    io.open(ba, "w", encoding="utf-8").write(t)
    print("  %-52s ok" % "scripts/build-all.py")

    print("[7] verify the extension stamps (bumped with the feature)")
    ext_checks = (
        ("extension/manifest.json", '"version": "%s"' % V_NEW),
        ("extension/popup.html", 'id="ver">v%s<' % V_NEW),
        ("extension/content/api.js", '_apVerFallback = "%s"' % V_NEW),
        ("extension/i18n.js", "v%s - UI language" % V_NEW),
    )
    for rel, needle in ext_checks:
        p = os.path.join(ROOT, rel)
        t = io.open(p, encoding="utf-8").read()
        assert needle in t, "%s misses %r" % (rel, needle)
        assert '"version": "%s"' % V_OLD not in t, (
            "%s still carries the old version" % rel)
        print("  %-52s ok" % rel)
    for rel in (os.path.join("extension", "options.html"),
                os.path.join("extension", "options.js")):
        t = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        assert V_NEW in t and V_OLD not in t.replace(
            "3.5.28", V_NEW), rel
        print("  %-52s ok" % os.path.relpath(
            os.path.join(ROOT, rel), ROOT))

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
