#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.27 -> 3.5.28
# (THE SETUP PANEL + THE ONE CHOICE PER HUB + MANAGED OWN HISTORY
# in the extension; FLEET PREMIUM + SECURE in the hub; the feature
# edits already landed directly on the 3.5.27 tree.)
# ============================================================
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

V_OLD, V_NEW = "3.5.27", "3.5.28"

# the ONE SOURCE LINE written into both hub twins (kept byte-identical
# with the line the bump writes: inner double quotes escaped as \" and
# NO closing paren - the historic CARRIED-FROM continuation lines below
# it finish the implicit string concatenation).
VERSION_NAME_LINE = 'VERSION_NAME = ("v3.5.28 (THE SETUP PANEL - CONNECT THIS PC\'S HUB OR THE CENTER / OTHER PC\'S HUB IN ONE CLICK - THE ONE PRINTER CHOICE PER HUB IP - THE EXTENSION\'S OWN HISTORY PER HUB - FLEET PREMIUM + SECURE - based on the 3.5.27 THE FLEET release, the owner: \\"every thing existing 3.5.27 same need extra topup same but needed extar setup option like to connect center hub if no hub exists in this pc or uant connect diffrent hub used , if connect this exosting hub or other pc hub goes when option button clock , also default printer is on every extention own chouse so sepereated by ip of own network ip but bydefault center hub default printer but can choose own chose aso  and managed own history etch update 3.5.28 bumpversion base 3.5.27 fleet need more premioum option and neded seture add\\" - WHAT SHIPPED IN v3.5.28 - (1) THE SETUP PANEL (extension popup): the status pill grows a Setup toggle that shows/hides the hub panel (aria-expanded, storage-remembered open state) - \\"This PC hub\\" or \\"Center / other PC\\" + address + token + Connect; Connect switches hubs in ONE click (hubMode auto|center, centerUrl, centerToken), the panel auto-hides on success, the status line names the ACTIVE hub (\\"(center hub)\\") and the background gains hubConnect / activeHub / extHistory message handlers. (2) THE ONE CHOICE PER HUB (per network ip): the popup printer memory is keyed by the ACTIVE hub\'s host:port (chrome.storage advPrinterMem) - the center hub keeps its own remembered printer, this PC\'s hub another one; the DEFAULT on open stays the hub\'s (center hub\'s) default printer, the user can always pick their own. (3) MANAGED OWN HISTORY PER HUB: rememberJob writes the extension\'s own print history keyed by the hub ip:port (advHistoryMem) beside the flat compat layer, updated on EVERY job and on every verify outcome; historyClear wipes the active hub\'s slice with the hub\'s. (4) FLEET PREMIUM (center): fleet_approve (manual node approval - PENDING nodes stay connected but do NOT merge history or list printers until Approve), fleet_node_limit (0 = unlimited, join refused 403 beyond it), fleet_history_days (auto-prune ingested fleet history older than N days on every heartbeat) + POST /fleet/approve + the Premium card in Console > Fleet (Approve/Deny in every node row, PENDING chips). (5) FLEET SECURE (center): fleet_join_nonce (the join link must carry &nonce= when set - POST /fleet/rotate-join mints a fresh nonce and instantly kills every old link), the heartbeat rate limit (429 + retry_after faster than 5 s per node), GET /fleet/audit + the fleet_audit table (joins, approvals, denials, removals, rotated links, refused joins; last 500) + the Audit trail card. (6) CARRIED: the whole 3.5.27 THE FLEET, the 3.5.26 ONE PRINTER IP, the 3.5.25 ZIP delivery and every older feature, untouched."'

CHANGELOG_ENTRY = '''## v3.5.28 - THE SETUP PANEL + THE ONE CHOICE PER HUB + FLEET PREMIUM & SECURE (2026-12-06)

The owner: "every thing existing 3.5.27 same need extra topup same
but needed extar setup option like to connect center hub if no hub
exists in this pc or uant connect diffrent hub used , if connect
this exosting hub or other pc hub goes when option button clock ,
also default printer is on every extention own chouse so sepereated
by ip of own network ip but bydefault center hub default printer but
can choose own chose aso and managed own history etch update 3.5.28
bumpversion base 3.5.27 fleet need more premioum option and neded
seture add".

- THE SETUP PANEL (extension popup): the status pill grows a Setup
  toggle that shows/hides the hub panel - "This PC hub" or "Center /
  other PC" + address + token + Connect. No hub on this PC, or a
  different hub wanted: paste the other PC's address and Connect -
  the extension prints through it. Connect switches hubs in ONE
  click, the panel auto-hides on success, the open/closed state is
  remembered (advSetupOpen), and the status line names the ACTIVE hub
  ("(center hub)"). New background handlers: `hubConnect`,
  `activeHub`, `extHistory`.
- THE ONE CHOICE PER HUB (per network ip): the popup printer memory
  is keyed by the ACTIVE hub's host:port (`advPrinterMem`) - the
  center hub keeps its own remembered printer, this PC's hub another
  one. The DEFAULT on open stays the hub's (center hub's) default
  printer; the user can always pick their own (remembered per hub).
- MANAGED OWN HISTORY PER HUB: the extension's own print history is
  kept keyed by the hub ip:port (`advHistoryMem`) beside the flat
  compat layer - updated on EVERY job and on every verify outcome;
  Clear history wipes the active hub's slice with the hub's.
- FLEET PREMIUM (center): `fleet_approve` (manual node approval - a
  PENDING node stays connected but its history does NOT merge and its
  printers stay unlisted until Approve), `fleet_node_limit` (0 =
  unlimited; a join beyond it is refused 403), `fleet_history_days`
  (auto-prune ingested fleet history older than N days on every
  heartbeat) + POST `/fleet/approve` + the PREMIUM card in Console >
  Fleet (Approve/Deny buttons in every node row, PENDING chips,
  pending counter).
- FLEET SECURE (center): `fleet_join_nonce` (when set the join link
  must carry `&nonce=`; POST `/fleet/rotate-join` mints a fresh nonce
  and instantly kills every old link), the heartbeat rate limit (429
  + retry_after when a node beats faster than 5 s), GET `/fleet/audit`
  + the `fleet_audit` table (joins, approvals, denials, removals,
  rotated links, refused joins - last 500) + the Audit trail card.
- Carried unchanged: the whole 3.5.27 THE FLEET, the 3.5.26 THE ONE
  PRINTER IP, the 3.5.25 ZIP delivery and every older feature.

CARRIED UNCHANGED: the 3.5.27 THE FLEET (the center hub manages
everything) and the full history below.

'''

README_ENTRY = '''## What's new in v3.5.28 (THE SETUP PANEL + per-hub printer memory + FLEET PREMIUM & SECURE)

- **The Setup panel in the popup.** The status pill's Setup toggle
  shows the hub panel: "This PC hub" or "Center / other PC" + address
  + token. A PC with NO hub - or that wants a DIFFERENT hub - pastes
  the other PC's address and Connects in one click; the panel
  auto-hides on success and the state is remembered.
- **The one printer choice per hub IP.** The printer you pick is
  remembered PER HUB (the center hub's choice never overwrites this
  PC's hub choice). The default on open stays the hub's (center
  hub's) default printer. The extension also keeps its OWN history
  per hub, updated on every job.
- **Fleet premium + secure (center hub).** Manual node approval
  (PENDING PCs don't merge history until approved), a node limit,
  fleet history retention, the one-click Rotate join link (old links
  die instantly), the heartbeat rate limit and the fleet audit trail.
- Details: RELEASE-NOTES-v3.5.28.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.28 - THE SETUP PANEL + PER-HUB MEMORY + FLEET
PREMIUM & SECURE
The popup's Setup link opens the hub panel: connect THIS PC's hub, or
paste ANOTHER PC's hub address (the center hub) and print through it -
no hub on this PC needed. The printer you pick is remembered per hub
ip:port and the extension keeps its own history per hub. On the
CENTER hub, Console > Fleet grows the premium row: approve new PCs
manually, a node limit, fleet history retention, Rotate join link
(old copies die instantly) and the fleet audit trail.

'''

API_ENTRY = '''**v3.5.28 - FLEET PREMIUM + SECURE:** new `fleet_approve` /
`fleet_node_limit` / `fleet_history_days` / `fleet_join_nonce` config
keys (POST `/config`, validated); POST `/fleet/approve`
(`{node_id, approve}` - management-gated), POST `/fleet/rotate-join`
(mints a fresh join nonce - old links die), GET `/fleet/audit`
(fleet audit trail, management-gated); `/fleet/register` +
`/fleet/heartbeat` now answer `approved` + `note`, refuse 403 beyond
`fleet_node_limit` and 429 (+`retry_after`) on beats faster than 5 s;
`/fleet/nodes` carries `pending` + `premium` + per-node
`approved`/`state`; `/fleet/join` 403s when the configured nonce is
missing from the link; `/health` adds `fleet_approve`,
`fleet_node_limit`, `fleet_history_days`, `fleet_join_nonce_on`,
`fleet_pending`. The EXTENSION (chrome.runtime messages) gains
`hubConnect` {mode:"center"|"local", url?, token?}, `activeHub` and
`extHistory` {limit}; `hubStatus` adds `active_url`,
`active_is_center`, `hub_mode`.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.28 - THE SETUP PANEL + THE ONE CHOICE PER HUB + FLEET PREMIUM & SECURE

**CONNECT THIS PC'S HUB OR THE CENTER / OTHER PC'S HUB IN ONE CLICK -
THE PRINTER CHOICE AND THE HISTORY SEPARATED BY THE HUB'S NETWORK IP**

Base: v3.5.27 (THE FLEET). The owner: "every thing existing 3.5.27
same need extra topup same but needed extar setup option like to
connect center hub if no hub exists in this pc or uant connect
diffrent hub used , if connect this exosting hub or other pc hub goes
when option button clock , also default printer is on every extention
own chouse so sepereated by ip of own network ip but bydefault center
hub default printer but can choose own chose aso and managed own
history etch update 3.5.28 bumpversion base 3.5.27 fleet need more
premioum option and neded seture add".

## What v3.5.28 changes

### 1. THE SETUP PANEL (extension popup)

The status pill grows a **Setup** toggle (click = show / hide; the
state is remembered in chrome.storage, exactly like the owner's demo):

- **This PC hub** - the AdvPrint hub installed on this PC (in auto
  mode printing falls back to the configured center when this PC's
  hub is down),
- **Center / other PC** - paste the other PC's hub address (+
  optional token) and press **Connect**: the whole extension prints
  through THAT hub. This is the "no hub on this PC" path - the
  address comes from that PC's console (Fleet tab) or its Options.

Connect switches hubs in ONE click (background `hubConnect`:
`hubMode` auto|center + `centerUrl` + `centerToken`, the local-hub
probe cache dropped), the panel **auto-hides on success**, and the
status line names the active hub - `Connected - hub v3.5.27 on
windows (center hub)`. `hubStatus` now carries `active_url`,
`active_is_center`, `hub_mode`.

### 2. THE ONE CHOICE PER HUB (per network ip)

The popup printer memory is keyed by the ACTIVE hub's host:port
(`advPrinterMem`) - the **center hub keeps its own remembered
printer**, this PC's hub another one. The default on open stays the
hub's (center hub's) default printer; picking your own is remembered
per hub IP (the old single `advLastPrinter` stays as the fallback).

### 3. MANAGED OWN HISTORY PER HUB

`rememberJob` writes the extension's OWN print history keyed by the
hub ip:port (`advHistoryMem`) beside the flat compat layer - updated
on EVERY job and on every verify outcome; the website API history
keeps working. Clearing history wipes the ACTIVE hub's slice with the
hub's. New `extHistory` message returns the active hub's slice.

### 4. FLEET PREMIUM (the center hub)

- **`fleet_approve`** (Console > Fleet > Premium card): ON = a newly
  joined PC lands as **PENDING** - it stays connected but its history
  does NOT merge and its printers stay unlisted until the owner
  clicks **Approve** in the Connected PCs row (Deny keeps it visible
  but stops the merge; the choice survives every later heartbeat).
- **`fleet_node_limit`** (0 = unlimited): a NEW PC beyond the limit
  is refused at the join with a readable 403.
- **`fleet_history_days`**: ingested fleet history older than N days
  is pruned on every heartbeat (0 = keep everything).
- **POST /fleet/approve** `{node_id, approve}` (management-gated) +
  `/fleet/nodes` gains `pending`, `premium` and per-node
  `approved`/`state`; `/health` carries `fleet_approve`,
  `fleet_node_limit`, `fleet_history_days`, `fleet_pending`.

### 5. FLEET SECURE (the center hub)

- **Rotate join link** (Console > Fleet): mints a fresh
  `fleet_join_nonce`; the join page 403s for links without the
  matching `&nonce=` - every join link copied BEFORE the rotate dies
  instantly, the connected fleet keeps running.
- **Heartbeat rate limit**: a node beating faster than 5 s gets 429 +
  `retry_after` (a broken node can never hammer the center).
- **Fleet audit trail**: the `fleet_audit` table (joins, approvals,
  denials, removals, rotated links, refused joins - last 500 rows) +
  GET `/fleet/audit` + the Audit trail card in Console > Fleet.
- The join nonce VALUE is masked in /config (only the boolean rides
  /health); the join URL itself carries it for the CENTER only.

### 6. Kept from 3.5.27 (unchanged)

THE FLEET roles/registry/merged-history, keep-own-setup, the
extension-without-hub Options address, the ONE PRINTER IP, the ZIP
delivery - everything works exactly as before; the new keys default
to OFF/0 so an upgraded fleet behaves identically until you touch the
new controls.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.28.exe` over 3.5.27 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key). New keys: Console > Fleet > Premium controls.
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
        "AdvPrint Pro (Advanced Printer) %s - built 2026-12-06\n"
        "by Bit Dream IT - Innovative Healthcare Solutions\n" % V_NEW)
    print("  %-52s ok" % "VERSION.txt")

    print("[3] the hub twins (VERSION + VERSION_NAME)")
    for rel in (os.path.join("tool", "unix", "hub", "advprint.py"),
                os.path.join("tool", "windows", "portable", "hub",
                             "advprint.py")):
        bump_hub(os.path.join(ROOT, rel))

    print("[4] CHANGELOG / README / START-HERE / API")
    ch = os.path.join(ROOT, "CHANGELOG.md")
    rep(ch, "## v%s - THE FLEET - THE CENTER HUB MANAGES EVERYTHING"
            % V_OLD,
        CHANGELOG_ENTRY + "## v%s - THE FLEET - THE CENTER HUB MANAGES"
        " EVERYTHING" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (THE FLEET" % V_OLD,
        README_ENTRY + "## What's new in v%s (THE FLEET" % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - THE FLEET" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - THE FLEET" % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - THE FLEET:**" % V_OLD,
        API_ENTRY + "**v%s - THE FLEET:**" % V_OLD)

    print("[5] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[6] build-all.py step-25 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step25 = '''#  25. v3.5.28 THE SETUP PANEL + PER-HUB MEMORY + FLEET PREMIUM &
#      SECURE (the owner: "every thing existing 3.5.27 same need
#      extra topup same but needed extar setup option like to
#      connect center hub if no hub exists in this pc or uant
#      connect diffrent hub used , if connect this exosting hub or
#      other pc hub goes when option button clock , also default
#      printer is on every extention own chouse so sepereated by ip
#      of own network ip but bydefault center hub default printer
#      but can choose own chose aso and managed own history etch
#      update 3.5.28 bumpversion base 3.5.27 fleet need more
#      premioum option and neded seture add"). (1) THE SETUP PANEL -
#      the popup status pill grows a Setup toggle (remembered open
#      state): This PC hub | Center / other PC + address + token +
#      Connect - hubConnect / activeHub background handlers, the
#      status line names the active hub. (2) THE ONE CHOICE PER HUB -
#      the printer memory keyed by the ACTIVE hub's host:port
#      (advPrinterMem); the default stays the hub's default printer.
#      (3) MANAGED OWN HISTORY PER HUB - advHistoryMem keyed per hub,
#      updated on every job. (4) FLEET PREMIUM - fleet_approve
#      (PENDING nodes), fleet_node_limit, fleet_history_days,
#      POST /fleet/approve, the Premium card. (5) FLEET SECURE -
#      fleet_join_nonce + POST /fleet/rotate-join, the heartbeat
#      rate limit, GET /fleet/audit + the fleet_audit table.
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "25. v3.5.28 THE SETUP PANEL" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step25 + anchor, 1)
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
        assert '"version": "%s"' % V_OLD not in t, \
            "%s still carries the old version" % rel
        print("  %-52s ok" % rel)
    for rel in (os.path.join("extension", "options.html"),
                os.path.join("extension", "options.js")):
        t = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        assert V_NEW in t and V_OLD not in t.replace(
            "3.5.27", V_NEW), rel
        print("  %-52s ok" % os.path.relpath(
            os.path.join(ROOT, rel), ROOT))

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
