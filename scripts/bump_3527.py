#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.26 -> 3.5.27 (mechanical stamps only;
# the FEATURE edits already landed via patch_3527_engine_*,
# patch_3527_console* and patch_3527_ext).
#
# v3.5.27 = THE FLEET - the center hub manages everything
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

V_OLD, V_NEW = "3.5.26", "3.5.27"

CHANGELOG_ENTRY = '''## v3.5.27 - THE FLEET - THE CENTER HUB MANAGES EVERYTHING (2026-12-06)

The owner: "now base 3.5.26 update better vesrsion every pc needed
installed adbprinter hub if use advprinter extention crx, how hub
update so that center hub can handel extention also and managed, so
center pc, or indevidual pc advprinter hub independent / no indepented
both can maanged setip extra option setting togol seiing to setup
diffrent ip and setting related so option click to connect center hub
with/without own setup on this pc and panged history of own and other
so it be more professional".

- THE FLEET ROLES: `fleet_role` = standalone (the default - every
  existing hub behaves exactly as before, fully independent) |
  central | node. Console > Fleet switches the role in one click;
  `/health` carries `fleet_role`, `fleet_status`, `fleet_join_url`,
  `fleet_nodes`, `fleet_share_paused`.
- THE CENTER: the ONE-CLICK JOIN PAGE (`/fleet/join?token=...`) hands
  the operator a copyable join link; the node registry lives in the
  `fleet_nodes` table; GET `/fleet/nodes` + GET `/fleet/history`
  (own + every connected PC's rows MERGED, badged with the PC's name,
  ids `F<n>`) + POST `/fleet/register` / `/fleet/heartbeat` (always
  token-checked) + POST `/fleet/remove` (management-gated).
- THE NODE: paste the join link (Console > Fleet > Connect to central
  hub) and the hub heartbeats every 20 s - printers + recent history
  push to the center (UPSERT by (node_id, job_local_id), 200
  events/beat, 5000-row cap, `fleet_token` masked in /config);
  Disconnect returns to standalone in one click; the node console can
  show the center's merged history through its own hub
  (`/jobs?fleet=1` server-to-server proxy).
- WITH/WITHOUT OWN SETUP: `fleet_keep_local` True = own LAN sharing
  continues; False = `fleet_share_paused()` - one gate switches the
  node's own LAN listener, mDNS adverts and /ipp/print OFF while
  connected (printing on this PC keeps working).
- THE EXTENSION WITHOUT A LOCAL HUB: the extension Options page grows
  a real HUB ADDRESS setting (address + token + Use this hub) - a PC
  with NO AdvPrint hub prints through the center hub directly.
- Carried unchanged: the 3.5.26 THE ONE PRINTER IP + the 3.5.25 ZIP
  delivery and every older feature.

CARRIED UNCHANGED: the 3.5.26 THE ONE PRINTER IP (the URL you type
stays) and the full history below.

'''

README_ENTRY = '''## What's new in v3.5.27 (THE FLEET - the center hub manages everything)

- **One center hub for the whole fleet.** Switch any hub to "central",
  copy the join link, paste it on the other PCs - the center hosts the
  extension, keeps the fleet registry (online chips, printers,
  versions) and merges every connected PC's print history into its own
  History tab (badged with the PC's name).
- **With or without own setup.** A connected PC keeps sharing its own
  printers - or hands its LAN printer sharing over to the center
  ("without own setup") with one toggle.
- **The extension without a hub.** A PC with NO AdvPrint hub installed
  types the center hub's address in the extension Options and prints -
  no per-PC hub needed anymore.
- Details: RELEASE-NOTES-v3.5.27.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.27 - THE FLEET (THE CENTER HUB MANAGES EVERYTHING)
Until now every PC that used the browser extension needed its own
AdvPrint hub. v3.5.27 adds FLEET MODE: make ONE PC the central hub
(Console > Fleet > Central hub), copy the join link and paste it on
the other PCs (their Console > Fleet > Connect) - they register
themselves, push their print history and can hand their own LAN
printer sharing over to the center ("without own setup"). The
center's History tab shows own + other PCs' jobs in one place, and a
PC with NO hub at all points its extension at the center's address
(extension Options > hub address). Every PC can stay fully
independent (standalone) - the default is unchanged.

'''

API_ENTRY = '''**v3.5.27 - THE FLEET:** new `fleet_role` / `fleet_central_url` /
`fleet_token` / `fleet_node_name` / `fleet_keep_local` /
`fleet_share_history` config keys (POST `/config`); GET
`/fleet/join?token=` (join page), GET `/fleet/nodes`, GET
`/fleet/history`, POST `/fleet/register` + `/fleet/heartbeat`
(token-checked, LAN-open), POST `/fleet/remove` (management-gated);
`/jobs?fleet=1` proxies the center's merged history on a node;
`/health` adds `fleet_role`, `fleet_status`, `fleet_join_url`,
`fleet_nodes`, `fleet_share_paused`; the central /jobs answer merges
the ingested fleet rows (id `F<n>`, `node_name` badge).

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.27 - THE FLEET

**THE CENTER HUB MANAGES EVERYTHING - THE EXTENSION WITHOUT A LOCAL
HUB - OWN + OTHER PCS' HISTORY IN ONE PLACE**

Base: v3.5.26 (fresh clean base). The owner: "now base 3.5.26 update
better vesrsion every pc needed installed adbprinter hub if use
advprinter extention crx, how hub update so that center hub can handel
extention also and managed, so center pc, or indevidual pc advprinter
hub independent / no indepented both can maanged setip extra option
setting togol seiing to setup diffrent ip and setting related so
option click to connect center hub with/without own setup on this pc
and panged history of own and other so it be more professional".

## What v3.5.27 changes

### 1. THE FLEET ROLES (Console > Fleet)

`fleet_role` = **standalone** (the default - every existing hub
behaves exactly as before, fully independent) | **central** | **node**.
`/health` carries `fleet_role`, `fleet_status`, `fleet_join_url`,
`fleet_nodes`, `fleet_share_paused`; the sidebar grows a Fleet tab
with the role cards, the join link, the nodes table and the fleet
history.

### 2. THE CENTER

A hub switched to "central" keeps doing everything it did AND manages
the fleet:

- the ONE-CLICK JOIN PAGE - `GET /fleet/join?token=...` (open like
  /connect; the token IS the auth, compared in constant time) shows
  the copyable join link + what a connected PC gets,
- the node registry in the `fleet_nodes` table (name, ip:port,
  version, printers, first/last seen, ONLINE = seen within 90 s),
- `GET /fleet/nodes` + `GET /fleet/history` (own + every connected
  PC's rows MERGED, newest first, badged with the PC's name and id
  `F<n>`; no file lives on the center so fleet rows render
  read-only),
- `POST /fleet/register` + `POST /fleet/heartbeat` - LAN-open but
  ALWAYS token-checked (X-AdvPrint-Token); they can ONLY feed the
  registry + the ingested history, never jobs, config or printers,
- `POST /fleet/remove` (management-gated) deletes a node and its
  ingested rows.

### 3. THE NODE

Paste the join link (Console > Fleet > Connect to central hub - the
extra option setting that takes a different IP and everything
related) and the hub heartbeats every 20 s (`fleet_sync_tick` on the
health refresher): it registers name/host/port/version/printers and
pushes its recent print history (UPSERT by `(node_id, job_local_id)`
so statuses converge and center-side ids stay stable; 200 events per
beat, 5000-row cap; `fleet_token` is masked in /config like the hub
token). The Fleet tab shows CONNECTED / the center's name + version /
last sync / readable errors; Disconnect returns to standalone in one
click. The node's console can show the CENTER's merged history
through its own hub (`GET /jobs?fleet=1` - a server-to-server proxy;
the center's token never reaches the browser).

### 4. WITH / WITHOUT OWN SETUP ON THIS PC

`fleet_keep_local` True (default) = the node keeps serving its OWN
printers to the LAN as always. False = `fleet_share_paused()` - ONE
gate that switches the node's OWN LAN listener (`lan_listen_ensure`),
its mDNS adverts (`_ipp_mdns_loop`) and its `/ipp/print` routes
(`ipp_printer_enabled`) OFF while connected. Printing on THIS PC keeps
working; the Fleet card leads with the CENTER's printer URLs.

### 5. THE EXTENSION WITHOUT A LOCAL HUB

The extension Options page grows a real HUB ADDRESS setting (address
+ token + "Use this hub", saved in chrome.storage). A PC with NO
AdvPrint hub installed points its extension straight at the center
hub's ip:port and prints. The popup status, the Options console link
and the print flows all follow the saved address. The CENTER
self-hosts the extension ZIP / CRX / updates.xml for the whole fleet
exactly as before.

### 6. Kept from 3.5.26 (unchanged)

THE ONE PRINTER IP (the URL you type stays), the multihomed mDNS A
records, the printer-IP pin.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.27.exe` over 3.5.26 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key). Then: Console > Fleet > Central hub on the center
PC -> copy the join link -> paste it on each other PC (their Console >
Fleet > Connect). A PC that should only PRINT installs the extension
from the center's Extension tab and sets the center's address in the
extension Options - no hub needed on that PC.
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


def main():
    print("== bump %s -> %s ==" % (V_OLD, V_NEW))

    print("[1] installers")
    blanket(os.path.join(ROOT, "installer", "setup.nsi"))
    blanket(os.path.join(ROOT, "installer", "deb", "DEBIAN", "control"))

    print("[2] the extension helpers still carrying stamps")
    for rel in (os.path.join("content", "api.js"), "i18n.js"):
        p = os.path.join(ROOT, "extension", rel)
        if io.open(p, encoding="utf-8").read().count(V_OLD):
            blanket(p)
        else:
            print("  %-52s no stamps" % rel)

    print("[3] CHANGELOG / README / START-HERE / API")
    ch = os.path.join(ROOT, "CHANGELOG.md")
    rep(ch, "## v%s - THE ONE PRINTER IP" % V_OLD,
        CHANGELOG_ENTRY + "## v%s - THE ONE PRINTER IP" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (THE ONE PRINTER IP" % V_OLD,
        README_ENTRY + "## What's new in v%s (THE ONE PRINTER IP"
        % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - THE ONE PRINTER IP" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - THE ONE PRINTER IP"
        % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - THE ONE PRINTER IP:**" % V_OLD,
        API_ENTRY + "**v%s - THE ONE PRINTER IP:**" % V_OLD)

    print("[4] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[5] build-all.py step-24 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step24 = '''#  24. v3.5.27 THE FLEET (the owner: "now base 3.5.26 update better
#      vesrsion every pc needed installed adbprinter hub if use
#      advprinter extention crx, how hub update so that center hub can
#      handel extention also and managed, so center pc, or indevidual
#      pc advprinter hub independent / no indepented both can maanged
#      setip extra option setting togol seiing to setup diffrent ip
#      and setting related so option click to connect center hub
#      with/without own setup on this pc and panged history of own and
#      other so it be more professional"). (1) FLEET ROLES - config
#      fleet_role = standalone (default, unchanged) | central | node;
#      Console > Fleet tab; /health fleet_* fields. (2) THE CENTER -
#      /fleet/join join page, the fleet_nodes registry, /fleet/nodes +
#      /fleet/history (merged, F<n> ids, node badges),
#      /fleet/register + /fleet/heartbeat (token-checked) +
#      /fleet/remove (management-gated). (3) THE NODE - paste the
#      join link, 20 s heartbeat pushes printers + history (UPSERT,
#      caps, fleet_token masked), /jobs?fleet=1 center-proxy.
#      (4) WITH/WITHOUT OWN SETUP - fleet_share_paused() gate stops
#      the node's own LAN listener + mDNS + /ipp/print while
#      connected. (5) THE EXTENSION WITHOUT A LOCAL HUB - the
#      extension Options page grows the hub-address setting.
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "24. v3.5.27 THE FLEET" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step24 + anchor, 1)
    io.open(ba, "w", encoding="utf-8").write(t)
    print("  %-52s ok" % "scripts/build-all.py")

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
