#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.25 -> 3.5.26
#
# v3.5.26 = THE ONE PRINTER IP + THE URL YOU TYPE STAYS +
#           THE MULTIHOMED mDNS A RECORDS
# (the owner: "ipp off diffrent pc show own pc ip or own network ip
#  auto suppos ipp:/192.168.1.101:5235/ipp/print add but this pc ip
#  192.168.1.102 whenthis pc ipp:/192.168.1.101:5235/ipp/print
#  menualy this it auto goes ipp:/192.168.1.102:5235/ipp/print need
#  fixed version 3.5.26")
#
# What this script does (the mechanical, repetitive surface):
#   1. VERSION.txt (single version line)
#   2. BOTH advprint.py twins: VERSION, the VERSION_NAME chain
#      (the 3.5.25 head becomes the CARRIED FROM v3.5.25 chunk) and
#      the CLI help stamp
#   3. console.html (the ONE UI source): every live 3.5.25 stamp
#   4. the 5 extension files (manifest, api.js, i18n.js,
#      options.html, popup.html)
#   5. installer/setup.nsi + installer/deb/DEBIAN/control
#   6. CHANGELOG + README + START-HERE + docs/API.md (v3.5.25
#      history kept - entries accumulate)
#   7. docs/RELEASE-NOTES-v3.5.26.md
#   8. scripts/build-all.py gains the step-23 comment block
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

V_OLD, V_NEW = "3.5.25", "3.5.26"

TWIN_UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
TWIN_WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                        "advprint.py")
CONSOLE = os.path.join(ROOT, "tool", "unix", "hub", "console.html")

# ------------------------------------------------------------
# the v3.5.26 head of VERSION_NAME (kept in the same style: one
# parenthesised string, \" escapes, history chained behind it)
# ------------------------------------------------------------
VN_HEAD = r'''v3.5.26 (THE ONE PRINTER IP - THE URL YOU TYPE STAYS - + THE MULTIHOMED mDNS A RECORDS - fresh clean base carried from the 3.5.25 release, the owner: \"ipp off diffrent pc show own pc ip or own network ip auto suppos ipp:/192.168.1.101:5235/ipp/print add but this pc ip 192.168.1.102 whenthis pc ipp:/192.168.1.101:5235/ipp/print menualy this it auto goes ipp:/192.168.1.102:5235/ipp/print need fixed version 3.5.26\" - WHAT SHIPPED IN v3.5.26 - (1) THE ONE PRINTER IP (root cause: every server-side printer URL was built from lan_ip() - the address the DEFAULT ROUTE uses - so on a hub PC with two live IPv4s on the same subnet (Wi-Fi + Ethernet both connected, or a VPN / virtual adapter) the QR codes, the IPP printer-uri-supported list, the mDNS A record and the boot JSON carried the OTHER 192.168.1.x address than the one the LAN actually knows the hub by, and Windows - which binds an added queue to the ADVERTISED URI and merges discovery + manual add by the printer UUID - silently rewrote a manually typed ipp://192.168.1.101 queue into ipp://192.168.1.102; the fix: def printer_ip() - ONE canonical address chosen as (a) the hub_ip config pin when set, (b) the IPv4 that shares the default gateway's subnet (/24 first, then /16), (c) the old lan_ip() fallback - and EVERY surface now uses it: _ipp_uri_base() (what Windows validates when it ADDS the printer), ipp_queue_url() defaults, lan_share_url() (send/invite), BOTH QR payloads (hub + ipp), /lan/selftest, the IPP landing page loopback fallback, the mDNS A record and the boot JSON (printer_ip + hub_ip_cfg + gateway_ip); (2) THE URL YOU TYPE STAYS: the EXACT URI the client asked for now LEADS printer-uri-supported (the old code inserted the echo at index 2, AFTER the canonical pair, so Windows adopted the advertised address and the queue \"auto went\" to the other IP) - a manually added ipp://192.168.1.101:9235/ipp/print keeps that address because the hub echoes it FIRST in every IPP answer, while the canonical + generic entries stay in the list for discovery-driven adds; (3) THE PRINTER IP PIN IN THE CONSOLE: the add-printer card LEADS with the canonical URL row (ippUrlCanon - server truth from BOOT.printer_ip, badged PRINTER IP, with the note that the hub echoes a hand-typed URL first so a manual add never switches address), lists EVERY interface IP as a copyable ipp:// chip (PRINTER IP + PINNED badges, \"This hub answers on every address below\"), and grows the Printer-IP picker (hubIpSel + hubIpSave -> POST /config {hub_ip}, validated against this PC's own IPv4 addresses, empty = auto) for PCs with two network cards where the wrong one keeps winning; hubIp() prefers the server-canonical BOOT.printer_ip over the interface list when the page is opened on the hub PC itself; (4) MULTIHOMED mDNS A RECORDS: every announce and answer now carries the hub's OTHER IPv4s as additional A records next to the canonical one (_mdns_rrset extra_ips + the per-name A answers + the full PTR/ANY set), the loop tracks the whole address-set signature (ips) so a NIC / DHCP change re-opens + re-announces, and a client that cannot reach the first address tries the next one - a second NIC / VPN adapter can no longer strand discovery on a dead address. '''

CHANGELOG_ENTRY = '''## v3.5.26 - THE ONE PRINTER IP - THE URL YOU TYPE STAYS + THE MULTIHOMED mDNS A RECORDS (2026-12-06)

The owner: "ipp off diffrent pc show own pc ip or own network ip auto
suppos ipp://192.168.1.101:9235/ipp/print add but this pc ip
192.168.1.102 when this pc ipp://192.168.1.101:9235/ipp/print manually
this it auto goes ipp://192.168.1.102:9235/ipp/print need fixed
version 3.5.26".

- THE ONE PRINTER IP: every server-side printer URL used to be built
  from `lan_ip()` - the address the DEFAULT ROUTE uses. On a hub PC
  with two live IPv4s on the same subnet (Wi-Fi + Ethernet, or a
  VPN/virtual adapter) that probe could answer with the OTHER
  192.168.1.x address than the one the LAN knows the hub by, so the
  QR codes, the IPP `printer-uri-supported` list, the mDNS A record
  and the boot JSON all advertised an address different from the one
  the console showed - and Windows, which binds an added queue to the
  ADVERTISED URI and merges discovery + manual add by the printer
  UUID, silently "auto went" from the typed IP to the other one. Now
  `printer_ip()` is the ONE canonical address: the `hub_ip` pin when
  set, else the IPv4 sharing the default gateway's subnet (/24, then
  /16), else the old probe - and EVERY surface uses it (IPP URIs,
  queue URLs, send/invite links, both QR payloads, selftest, landing
  page, mDNS A record, boot JSON, /health).
- THE URL YOU TYPE STAYS: the EXACT URI the client asked for now
  LEADS `printer-uri-supported` (the echo used to be inserted at
  index 2, after the canonical pair, so Windows adopted the
  advertised address). A manually added
  `ipp://192.168.1.101:9235/ipp/print` keeps that address - the hub
  echoes it FIRST in every IPP answer.
- THE PRINTER IP PIN IN THE CONSOLE: the add-printer card leads with
  the canonical URL row (badged PRINTER IP, server truth from
  `BOOT.printer_ip`), lists EVERY interface IP as a copyable
  `ipp://` chip (PRINTER IP + PINNED badges) and grows the
  Printer-IP picker (`hub_ip` config key, validated against this
  PC's own IPv4 addresses, empty = auto) for two-NIC PCs.
- MULTIHOMED mDNS A RECORDS: every announce and answer carries the
  hub's OTHER IPv4s as additional A records next to the canonical
  one; the responder tracks the whole address-set and re-announces on
  any NIC/DHCP change; a client that cannot reach the first address
  tries the next one.
- Carried unchanged: the 3.5.25 EXTENSION ZIP DELIVERY (the ZIP way
  in, the auto-deleted .crx out) + the one-click mDNS firewall fix,
  the 3.5.24 DOMAIN MODE RELIABILITY (resolver drain fix, default
  advprint.local + migration, QR/caption match, hub_mdns_fw
  diagnosis) and every older feature.

CARRIED UNCHANGED: the 3.5.25 EXTENSION DELIVERY FIX (the ZIP way in,
the auto-deleted .CRX out, the one-click mDNS firewall fix) and the
full history below.

'''

README_ENTRY = '''## What's new in v3.5.26 (THE ONE PRINTER IP - the URL you type stays - multihomed mDNS)

- **One printer address everywhere.** The QR codes, the IPP answer
  Windows saves, the mDNS discovery record and the console now all
  carry ONE canonical address (`printer_ip()`: the `hub_ip` pin, else
  the IPv4 on the default gateway's subnet, else the old probe) - so
  a manually typed `ipp://192.168.1.101:...` queue no longer "auto
  goes" `ipp://192.168.1.102:...` on a Wi-Fi+Ethernet (or VPN) hub PC.
- **The URL you type stays.** The hub echoes the EXACT URI a client
  asked for FIRST in every IPP answer - the queue Windows creates
  keeps the address YOU typed.
- **Pick the printer IP in the console.** The add-printer card lists
  every interface IP as a copyable chip and lets you pin one
  (Printer IP picker, `hub_ip`) when this PC has two network cards.
- Details: RELEASE-NOTES-v3.5.26.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.26 - THE ONE PRINTER IP + THE URL YOU TYPE STAYS
If the printer URL on ANOTHER PC (or inside Windows after adding the
printer) showed a DIFFERENT IP than the one you typed - both on the
same 192.168.1.x network - that was the hub advertising its SECOND
network card's address in the QR / the IPP answer / the mDNS record.
v3.5.26 picks ONE printer address the way the LAN actually reaches
the hub (the IP on the default gateway's network - or your own pick:
Console > LAN > Printer IP picker) and uses it EVERYWHERE, and the
hub echoes the URI YOU typed FIRST in every IPP answer, so a manual
add keeps its address. Windows can no longer silently rewrite
ipp://192.168.1.101 into ipp://192.168.1.102.


'''

API_ENTRY = '''**v3.5.26 - THE ONE PRINTER IP:** new `hub_ip` config key (POST
`/config`, validated against this PC's own IPv4 addresses, empty =
auto) pins the address every printer URL carries; `/health` and the
boot JSON add `printer_ip`, `hub_ip_cfg` and `gateway_ip`; the IPP
`printer-uri-supported` list leads with the EXACT URI the client
asked for; mDNS announce/answer carry every hub IPv4 as an A record.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.26 - THE ONE PRINTER IP

**THE URL YOU TYPE STAYS + THE MULTIHOMED mDNS A RECORDS**

Base: v3.5.25 (fresh clean base). The owner: "ipp off diffrent pc show
own pc ip or own network ip auto suppos ipp://192.168.1.101:9235/
ipp/print add but this pc ip 192.168.1.102 when this pc
ipp://192.168.1.101:9235/ipp/print menualy this it auto goes
ipp://192.168.1.102:9235/ipp/print need fixed version 3.5.26".

## What v3.5.26 changes

### 1. THE ONE PRINTER IP (the "auto goes to the other IP" fix)

**Root cause.** Every server-side printer URL was built from
`lan_ip()` - the address the DEFAULT ROUTE uses (a UDP connect to
8.8.8.8, no packets sent). On a hub PC with TWO live IPv4s on the
same subnet (Wi-Fi + Ethernet both connected, or a VPN / virtual
adapter), that probe can return the OTHER address than the one the
LAN actually knows the hub by:

- the console showed the address the viewer OPENED the page with
  (e.g. `192.168.1.101`),
- but the QR codes, the IPP `printer-uri-supported` list, the mDNS A
  record and the boot JSON carried `192.168.1.102`,
- so Windows - which binds an added queue to the ADVERTISED URI and
  merges the discovered printer and the manual add by the (stable)
  printer UUID - "auto went" `ipp://192.168.1.101:9235/ipp/print` to
  `ipp://192.168.1.102:9235/ipp/print`.

**The fix.** `printer_ip()` is now the ONE canonical printer address:

1. the `hub_ip` config pin when it is one of this PC's own IPv4
   addresses (new key, POST /config, empty = auto),
2. the IPv4 that shares the DEFAULT GATEWAY's subnet (/24 first, then
   /16) - the network the other devices actually print from,
3. the old `lan_ip()` behaviour (never 127.x).

Every surface now uses it: `_ipp_uri_base()` (the URIs Windows
validates when ADDING the printer), per-printer queue URL defaults,
`lan_share_url()` (send/invite), BOTH QR payloads, `/lan/selftest`,
the IPP landing page loopback fallback, the mDNS A record, the boot
JSON (`printer_ip`, `hub_ip_cfg`, `gateway_ip`) and `/health`.

### 2. THE URL YOU TYPE STAYS

The EXACT URI the client asked for now LEADS `printer-uri-supported`
in every IPP response (the echo used to sit at index 2, AFTER the
canonical pair, so Windows adopted the advertised address). A
manually added `ipp://192.168.1.101:9235/ipp/print` keeps that
address; the canonical + generic entries stay in the list for
discovery-driven adds.

### 3. THE PRINTER IP PIN IN THE CONSOLE

The LAN tab add-printer card:

- LEADS with the canonical URL row (badged **PRINTER IP**, server
  truth from `BOOT.printer_ip`) + a note that a hand-typed URL is
  echoed first so a manual add never switches address,
- lists EVERY interface IP as a copyable `ipp://` chip (PRINTER IP +
  PINNED badges) under "This hub answers on every address below",
- grows the **Printer IP** picker (`hub_ip`, Save button, validated
  against this PC's own IPv4s, empty = auto) for two-NIC PCs where
  the wrong card keeps winning.

### 4. MULTIHOMED mDNS A RECORDS

Every mDNS announce and answer now carries the hub's OTHER IPv4s as
additional A records next to the canonical one (the standard
multihomed-host shape). The responder tracks the whole address-set
and re-announces on any NIC / DHCP change; a client that cannot reach
the first address tries the next one - a second NIC / VPN adapter can
no longer strand discovery on a dead address.

### 5. Kept from 3.5.25 (unchanged)

The extension ZIP delivery (the ZIP way in, the auto-deleted .crx
out), the one-click mDNS firewall fix, the Android .local note.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.26.exe` over 3.5.25 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key). If a Windows PC still shows the OLD address on an
added printer, remove that printer once and re-add it - from v3.5.26
the hub echoes the URL you type FIRST, so it stays as typed.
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
    # 2. VERSION_NAME surgery: the 3.5.25 head becomes the carried chunk
    i = t.index('VERSION_NAME = ("')
    j = t.index('")\n', i)
    cur = t[i + len('VERSION_NAME = ("'):j]
    k = cur.index("CARRIED FROM v3.5.24 UNCHANGED")
    head3525 = cur[:k]
    assert head3525.startswith("v%s (CRX SIGNATURE VERIFIED" % V_OLD)
    new_name = (VN_HEAD + "CARRIED FROM v%s UNCHANGED - " % V_OLD
                + head3525 + cur[k:])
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
    rep(ch, "## v%s - EXTENSION DELIVERY FIX" % V_OLD,
        CHANGELOG_ENTRY + "## v%s - EXTENSION DELIVERY FIX" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (EXTENSION DELIVERY FIX" % V_OLD,
        README_ENTRY + "## What's new in v%s (EXTENSION DELIVERY FIX"
        % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - EXTENSION DELIVERY FIX" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - EXTENSION DELIVERY FIX"
        % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - EXTENSION DELIVERY FIX:**" % V_OLD,
        API_ENTRY + "**v%s - EXTENSION DELIVERY FIX:**" % V_OLD)

    print("[7] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[8] build-all.py step-23 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step23 = '''#  23. v3.5.26 THE ONE PRINTER IP (the owner: "ipp off diffrent pc
#      show own pc ip or own network ip auto suppos
#      ipp:/192.168.1.101:5235/ipp/print add but this pc ip
#      192.168.1.102 whenthis pc ipp:/192.168.1.101:5235/ipp/print
#      menualy this it auto goes ipp:/192.168.1.102:5235/ipp/print
#      need fixed version 3.5.26"). (1) def printer_ip() - ONE
#      canonical printer address (the hub_ip pin, else the IPv4 on
#      the default gateway's subnet, else the old probe) used by
#      EVERY server-side surface: IPP printer-uri-supported, queue
#      URLs, send/invite, both QR payloads, selftest, landing page,
#      mDNS A record, boot JSON, /health. (2) THE URL YOU TYPE STAYS
#      - the client-requested URI LEADS printer-uri-supported so a
#      manually added queue keeps its address. (3) the console
#      add-printer card leads with the canonical URL row + per-IP
#      ipp:// chips + the hub_ip picker (POST /config). (4) mDNS
#      announce/answer carry MULTIHOMED A records (every hub IPv4).
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "23. v3.5.26 THE ONE PRINTER IP" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step23 + anchor, 1)
    io.open(ba, "w", encoding="utf-8").write(t)
    print("  %-52s ok" % "scripts/build-all.py")

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
