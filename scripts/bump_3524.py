#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.23 -> 3.5.24
# THE DOMAIN MODE RELIABILITY RELEASE (the owner: "printer.local's
# DNS address could not be found DNS_PROBE_POSSIBLE ... only access
# same pc not access from other pc. phone etc ... any access domain
# not work for same network. QR code show different on qrcode and
# bottom text both is different. domain name default be advprint.local
# fixed"):
#   1. VERSION + VERSION_NAME in BOTH twins (new RELIABILITY head +
#      the 3.5.23 head becomes the CARRIED FROM v3.5.23 chunk)
#   2. extension surface (manifest, popup, api.js, i18n, options)
#   3. console version stamps (both console.html copies, then re-embed)
#   4. setup.nsi + deb control + VERSION.txt
#   5. the legacy dashboard stat card in the engine
#   6. build-all.py step 21 header
#   7. CHANGELOG + README + START-HERE + API.md (v3.5.23 history kept)
#   8. RELEASE-NOTES-v3.5.24.md
#   9. test_v3523.py de-pins (version + the new default name surfaces)
# ============================================================
import io
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.23", "3.5.24"
TODAY = "2026-11-30"

# ------------------------------------------------------------
# the carried VERSION_NAME chunks are lifted from the CURRENT line
# BEFORE any replace so historical versions inside them stay
# byte-historical
# ------------------------------------------------------------
_adv_unix = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
_ln = [l for l in io.open(_adv_unix, encoding="utf-8")
       if l.startswith("VERSION_NAME = (")][0]
j22 = _ln.index("CARRIED FROM v3.5.22 UNCHANGED")
j21 = _ln.index("CARRIED FROM v3.5.21 UNCHANGED")
j20 = _ln.index("CARRIED FROM v3.5.20 UNCHANGED")
j19 = _ln.index("CARRIED FROM v3.5.19 UNCHANGED")
j0 = _ln.index("CARRIED BASE: this release keeps the FRESH CLEAN")
j1 = _ln.index("KEEPS the v3.5.12")
HEAD_3523 = _ln[_ln.index('VERSION_NAME = ("') +
                len('VERSION_NAME = ("'):j22]
SEG_3522 = _ln[j22:j21]
SEG_3521 = _ln[j21:j20]
SEG_3520 = _ln[j20:j19]
SEG_3519 = _ln[j19:j0]
CARRIED_CHUNK = _ln[j0:j1]
KEEPS_TAIL = _ln[j1:]
assert "WHAT SHIPPED IN v3.5.23" in HEAD_3523
assert "THE DOMAIN ADDRESS CARD" in HEAD_3523
assert "printer.local" in HEAD_3523
assert "ONE-UI CONSOLE FIXES" in SEG_3522
assert "FAST PRINT" in SEG_3521
assert "THE IPP JOB STATUS FIX" in SEG_3520
assert "THE MODERN VERSION-FREE GUIDE" in SEG_3519
assert "FRESH CLEAN 3.5.13 BASE" in CARRIED_CHUNK
assert KEEPS_TAIL.startswith("KEEPS the v3.5.12")

# the 3.5.23 head becomes the carried chunk - every phrase the carried
# tests pin stays byte-present
SEG_3523 = ("CARRIED FROM v3.5.23 UNCHANGED - " + HEAD_3523)

# the new intro - must lead with "v3.5.24 (CRX SIGNATURE VERIFIED"
VN_HEAD = r'''v3.5.24 (CRX SIGNATURE VERIFIED + DOMAIN MODE RELIABILITY - THE NAME NOW RESOLVES ON OTHER DEVICES + DEFAULT advprint.local + THE QR/CAPTION MATCH - fresh clean base carried from the 3.5.23 release, the owner: \"printer.local's DNS address could not be found. Diagnosing the problem. DNS_PROBE_POSSIBLE http://printer.local:9235/send?token=... only access same pc not access from other pc. phone etc but http://192.168.0.121:9235 work but not http://printer.local:9235 any access domain not work for same network. QR code show different on qrcode and bottom text both is different. domain name default be advprint.local fixed\" - WHAT SHIPPED IN v3.5.24 - (1) THE RESOLVER DRAIN FIX (why OTHER devices could not resolve the name): the mDNS responder loop used to run its maintenance tick AND read at most ONE packet per 3 s window (settimeout(2.0) + a single recvfrom) - on a real LAN that one slot was almost always consumed by the hub's own looped-back announcements (IP_MULTICAST_LOOP is on by default) or other devices' mDNS chatter, so the actual A query for <hub_domain> arriving from another PC/phone was DROPPED and nothing ever answered it - the OS caches on the hub PC itself were still filled by the looped announcements, which is EXACTLY why the name resolved on the same PC and nowhere else; now the tick only runs when the line is quiet (>= 2.5 s since the last tick) and the blocking recv answers EVERY packet the moment it arrives - a burst of queries (Windows fires 2-3, phones retry) is all answered. (2) RFC 6762 ANSWER POLISH: a question with the QU bit (top QCLASS bit set) gets a UNICAST reply straight to the asker even when it listens on 5353, legacy clients (source port != 5353) keep the unicast reply WITH the echoed question, multicast replies now carry NO echoed questions (QDCOUNT 0), the socket joins the multicast group on EVERY non-loopback IPv4 interface (the kernel used to pick only the default-route NIC, so a query arriving on another NIC was never seen), pins IP_MULTICAST_IF to the LAN IP and TTL 255, and a DHCP IP change REOPENS the socket so membership + the outbound interface follow the NEW IP before a goodbye + the startup burst (2 announces ~1 s apart, RFC 6762 8.3) republish every record. (3) THE DEFAULT DOMAIN IS advprint.local (the owner: \"doamin name default be advprint.local fixed\"): the config default + a one-time .domain-migrated-3524 migration upgrades a stored printer.local to advprint.local on the first 3.5.24 boot (a deliberately set custom name - including \"\" = off - is never touched, and setting printer.local back by hand keeps it); the LAN tab placeholder + notes, the add-printer card domain chips and the /ipp/print landing page all say advprint.local now; the claim probe + the passive conflict watch still keep ONE unique name per network (advprint.local taken -> advprint-2.local / -3 ...). (4) THE QR/CAPTION MATCH (the owner: \"QR code show different on qrcode and bottom text both is different\"): in the QR modal the big line under the QR is EXACTLY the link the QR encodes (the http:// printer page any phone camera opens), the ipp:// add-printer URL and the domain form sit in their OWN labelled rows below with a clearly labelled Copy add-printer URL button - no more seemingly contradictory text. (5) READABLE BLOCKED-MDNS DIAGNOSIS: /health carries hub_mdns_fw (the installer's 'AdvPrint Pro mDNS' UDP 5353 firewall-rule state on Windows) and the LAN Domain card says \"Windows Firewall is BLOCKING mDNS (UDP 5353 inbound) ...\" when the rule is gone (ip:port still works), the card note carries the AP-isolation hint, and a stale conflict message can never stick any more (the note RESTORES to the default text when the state is clean). '''


def die(msg):
    sys.exit("bump_3524: " + msg)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8",
            newline="").write(text)


def replace_all(rel, must_have=1, forbid_older=None):
    """global V_OLD -> V_NEW with before/after count guards; optionally
    asserts older version strings are gone."""
    t = read(rel)
    n = t.count(V_OLD)
    if n == 0 and V_NEW in t:
        print("  %-42s already OK (%d spots)" % (rel, t.count(V_NEW)))
        return
    if n < must_have:
        die("%s: expected >=%d '%s' spots, found %d"
            % (rel, must_have, V_OLD, n))
    t = t.replace(V_OLD, V_NEW)
    write(rel, t)
    chk = read(rel)
    if V_NEW not in chk:
        die("%s: replace produced nothing" % rel)
    if forbid_older:
        chk2 = chk
        for old in forbid_older:
            if old in chk2:
                die("%s: still carries %r" % (rel, old))
    print("  %-42s OK (%d spots)" % (rel, n))


def patch_hub_versions():
    """VERSION + VERSION_NAME in BOTH advprint.py twins (re-runnable:
    the VERSION_NAME line is rebuilt from head + carried segments +
    KEEPS tail either way)."""
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        lines = io.open(p, encoding="utf-8").read().splitlines(keepends=True)
        out, done = [], 0
        for ln in lines:
            if ln.startswith('VERSION = "3.5.24"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION = "3.5.23"'):
                ln = 'VERSION = "3.5.24"\n'
                done += 1
            elif ln.startswith('VERSION_NAME = ("v'):
                cur = ln
                if "WHAT SHIPPED IN v3.5.24" in cur:
                    # re-run: rebuild from the CURRENT segments
                    k23 = cur.index("CARRIED FROM v3.5.23 UNCHANGED")
                    k22 = cur.index("CARRIED FROM v3.5.22 UNCHANGED")
                    k21 = cur.index("CARRIED FROM v3.5.21 UNCHANGED")
                    k20 = cur.index("CARRIED FROM v3.5.20 UNCHANGED")
                    k19 = cur.index("CARRIED FROM v3.5.19 UNCHANGED")
                    k0 = cur.index("CARRIED BASE: this release keeps")
                    k1 = cur.index("KEEPS the v3.5.12")
                    seg23 = cur[k23:k22]
                    seg22 = cur[k22:k21]
                    seg21 = cur[k21:k20]
                    seg20 = cur[k20:k19]
                    seg19 = cur[k19:k0]
                    segbase = cur[k0:k1]
                else:
                    seg23, seg22 = SEG_3523, SEG_3522
                    seg21, seg20, seg19 = SEG_3521, SEG_3520, SEG_3519
                    segbase = CARRIED_CHUNK
                tail = cur[cur.index("KEEPS the v3.5.12"):]
                ln = ('VERSION_NAME = ("' + VN_HEAD + seg23 + seg22 +
                      seg21 + seg20 + seg19 + segbase + tail + "\n")
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-42s OK (VERSION + VERSION_NAME)" % rel)


def patch_legacy_dashboard_stat():
    """The ONE <div class="v">v3.5.2x</div> stat card inside the engine's
    legacy dashboard HTML."""
    n = 0
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        t = io.open(p, encoding="utf-8").read()
        old = '<div class="stat"><div class="d">hub</div>' \
              '<div class="v">v%s</div>' % V_OLD
        new = '<div class="stat"><div class="d">hub</div>' \
              '<div class="v">v%s</div>' % V_NEW
        if old in t:
            t = t.replace(old, new, 1)
            io.open(p, "w", encoding="utf-8", newline="").write(t)
            n += 1
        elif new in t:
            n += 1
    if n != 2:
        die("legacy dashboard stat card: %d/2 patched" % n)
    print("  %-42s OK (2 copies)" % "legacy dashboard stat card")


def patch_build_all_header():
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if "21. v3.5.24 DOMAIN MODE RELIABILITY" in text:
        print("  %-42s already OK" % "scripts/build-all.py (step 21)")
        return
    anchor = "#      twins via the byte-copy + embed.\n# ============================================================"
    new = '''#      twins via the byte-copy + embed.
#
#  21. v3.5.24 DOMAIN MODE RELIABILITY (the owner: "printer.local's
#      DNS address could not be found DNS_PROBE_POSSIBLE ... only
#      access same pc ... any access domain not work for same network
#      ... QR code show different on qrcode and bottom text both is
#      different ... domain name default be advprint.local fixed").
#      (1) THE RESOLVER DRAIN FIX - the responder loop read at most
#      ONE packet per 3 s tick, so the query from ANOTHER device was
#      almost always dropped while the hub PC's own cache stayed warm
#      via looped announcements; now the blocking recv answers EVERY
#      packet and the tick only runs when the line is quiet. (2) RFC
#      6762 polish - QU-bit unicast replies, no echoed questions in
#      multicast replies, per-interface multicast joins +
#      IP_MULTICAST_IF + TTL 255, socket reopen + goodbye + 2x
#      startup burst on a DHCP IP change. (3) the DEFAULT domain is
#      advprint.local (one-time .domain-migrated-3524 migration).
#      (4) the QR modal caption now matches the QR payload exactly,
#      the ipp:// forms sit in their own labelled rows. (5) /health
#      hub_mdns_fw + the LAN card diagnose a blocked UDP 5353.
# ============================================================'''
    if anchor not in text:
        die("build-all.py header anchor missing")
    text = text.replace(anchor, new, 1)
    io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-42s OK (step 21)" % "scripts/build-all.py")


CHANGELOG_ENTRY = '''## v3.5.24 - DOMAIN MODE RELIABILITY - THE NAME RESOLVES ON OTHER DEVICES + DEFAULT advprint.local + THE QR/CAPTION MATCH (2026-11-30)

The owner ordered: "printer.local's DNS address could not be found.
Diagnosing the problem. DNS_PROBE_POSSIBLE
http://printer.local:9235/send?token=... only access same pc not
access from other pc. phone etc but http://192.168.0.121:9235 work
but not http://printer.local:9235 any access domain not work for same
network. QR code show different on qrcode and bottom text both is
different. domain name default be advprint.local fixed".

(1) THE RESOLVER DRAIN FIX - why other devices could not resolve the
name: the mDNS responder loop ran its maintenance tick AND read at
most ONE packet per 3 s window (settimeout(2.0) + a single recvfrom).
On a real LAN that one slot was almost always consumed by the hub's
own looped-back announcements (IP_MULTICAST_LOOP is on by default) or
other devices' mDNS chatter - the actual A query for the domain
arriving from another PC/phone was dropped and nothing ever answered
it. The OS caches on the hub PC itself stayed warm from the looped
announcements, which is exactly why the name resolved on the same PC
and nowhere else. Now the tick only runs when the line is quiet (>=
2.5 s since the last tick) and the blocking recv answers EVERY packet
the moment it arrives - a burst of queries (Windows fires 2-3, phones
retry) is all answered.

(2) RFC 6762 ANSWER POLISH: a question with the QU bit (top QCLASS
bit) gets a UNICAST reply straight to the asker even when it listens
on 5353; legacy clients (source port != 5353) keep the unicast reply
WITH the echoed question; multicast replies now carry NO echoed
questions (QDCOUNT 0); the socket joins the multicast group on EVERY
non-loopback IPv4 interface (the kernel used to pick only the
default-route NIC), pins IP_MULTICAST_IF to the LAN IP with TTL 255;
a DHCP IP change reopens the socket so membership + the outbound
interface follow the NEW IP, then a goodbye + the startup burst
(2 announces ~1 s apart, RFC 6762 8.3) republish every record.

(3) THE DEFAULT DOMAIN IS advprint.local: the config default changed
and a one-time .domain-migrated-3524 migration upgrades a stored
printer.local on the first 3.5.24 boot (a deliberately set custom
name - including "" = off - is never touched). The LAN tab, the
add-printer card chips and the /ipp/print landing page all say
advprint.local; the claim probe + passive watch still keep ONE unique
name per network (advprint.local taken -> advprint-2.local ...).

(4) THE QR/CAPTION MATCH: the big line under the QR in the modal is
EXACTLY the link the QR encodes (the http:// page any phone camera
opens); the ipp:// add-printer URL and the domain form sit in their
own labelled rows with a clearly labelled Copy add-printer URL
button.

(5) READABLE BLOCKED-MDNS DIAGNOSIS: /health carries hub_mdns_fw (the
'AdvPrint Pro mDNS' UDP 5353 firewall-rule state on Windows) and the
LAN Domain card says when Windows Firewall blocks mDNS (ip:port still
works); the card note carries the AP-isolation hint; a stale conflict
message can never stick any more.

CARRIED UNCHANGED: the 3.5.23 DOMAIN MODE (custom unique domain,
claim probe, passive watch), the ONE-UI console fixes, FAST PRINT,
the IPP job status fix and every older story.

'''

README_ENTRY = '''## What's new in v3.5.24 (DOMAIN MODE RELIABILITY - the name resolves on OTHER devices, default advprint.local, the QR/caption match)

**The fix you asked for:** `printer.local` resolved only on the hub PC
itself - the responder read at most ONE mDNS packet per 3 s window and
on a real LAN that slot was always consumed by chatter, so queries
from other PCs/phones were never answered. The responder now answers
EVERY packet the moment it arrives (plus RFC 6762 QU-bit unicast
replies, per-interface multicast joins and the RFC startup burst), so
`advprint.local:9235` resolves on the phone, the other PC, the TV.
**The default domain is now `advprint.local`** (a one-time migration
renames a stored `printer.local`; a custom name you set is kept), the
QR modal's caption is now EXACTLY the link inside the QR with the
`ipp://` add-printer forms in their own labelled rows, and /health +
the LAN card diagnose a blocked UDP 5353 firewall rule. Full details:
RELEASE-NOTES-v3.5.24.md.

'''

STARTHERE_ENTRY = '''QUICK NOTE ON v3.5.24 - DOMAIN MODE RELIABILITY
The domain name now resolves on OTHER devices too (the responder used
to answer at most ONE mDNS packet per 3 s - real LANs eat that slot
with chatter, so your phone/other PC never got an answer). The default
domain is now advprint.local (a stored printer.local is renamed once,
automatically; your own custom name is never touched). The QR dialog
shows the exact link the QR carries, with the ipp:// add-printer URLs
in their own labelled rows. If the name still does not resolve from
another device: Windows Firewall must allow inbound UDP 5353 (the LAN
card tells you when it is blocked) and some Wi-Fi routers block
multicast between devices (AP isolation) - use ip:port there.

'''

API_ENTRY = '''**v3.5.24 - DOMAIN MODE RELIABILITY:** `/health` adds `hub_mdns_fw`
(the "AdvPrint Pro mDNS" UDP 5353 firewall-rule state on Windows -
`false` means other devices cannot resolve the domain while `ip:port`
still works). The default `hub_domain` is `advprint.local` (a one-time
`.domain-migrated-3524` migration renames a stored `printer.local`);
the mDNS responder answers EVERY query now (QU-bit questions get
unicast replies, multicast replies carry no echoed questions) and
re-binds per interface on an IP change. Everything else is unchanged.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.24 - DOMAIN MODE RELIABILITY
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-30

## The problem you reported

"printer.local's DNS address could not be found ... DNS_PROBE_POSSIBLE
... http://printer.local:9235 only access same pc, not from other pc /
phone - but http://192.168.0.121:9235 works ... any access domain not
work for same network. QR code show different on qrcode and bottom
text. Domain name default be advprint.local fixed."

## Why the name only worked on the hub PC

The mDNS responder loop ran its maintenance tick and read AT MOST ONE
packet per 3 s window. On a real LAN that one slot is almost always
consumed by chatter: the hub's own looped-back announcements
(IP_MULTICAST_LOOP is on by default) and every other device's mDNS
traffic. The real query for the domain arriving from your phone or the
other PC was the packet that got DROPPED - nothing ever answered it.
The hub PC's own OS cache stayed warm from the looped announcements,
which is exactly why the name resolved there and nowhere else.

## What v3.5.24 changes

1. **THE RESOLVER DRAIN FIX** - the tick only runs when the line is
   quiet (>= 2.5 s); the blocking recv answers EVERY packet the moment
   it arrives. A burst of queries (Windows fires 2-3, phones retry) is
   all answered now.
2. **RFC 6762 answer polish** - QU-bit questions get a unicast reply
   straight to the asker even on port 5353; legacy clients (source
   port != 5353) keep the unicast reply with the echoed question;
   multicast replies carry no echoed questions (QDCOUNT 0); the socket
   joins the multicast group on EVERY non-loopback IPv4 interface
   (multi-homed PCs answer on all NICs), pins IP_MULTICAST_IF to the
   LAN IP with TTL 255; a DHCP IP change reopens the socket (membership
   follows the new IP), says goodbye for the old records and republishes
   everything with a 2-announce startup burst ~1 s apart.
3. **THE DEFAULT DOMAIN IS advprint.local** - the config default
   changed and a one-time `.domain-migrated-3524` migration renames a
   stored `printer.local` on the first 3.5.24 boot. A name you set
   yourself (including "" = off) is never touched. The LAN tab, the
   add-printer card chips and the /ipp/print landing page all say
   advprint.local. Uniqueness machinery unchanged: the claim probe
   detects a taken name and auto-switches to advprint-2.local / -3 ...
4. **THE QR/CAPTION MATCH** - in the QR dialog the big line under the
   QR is EXACTLY the link the QR encodes (the http:// printer page any
   phone camera opens); the ipp:// add-printer URL and the domain form
   sit in their own labelled rows with a clearly labelled
   "Copy add-printer URL" button.
5. **READABLE BLOCKED-MDNS DIAGNOSIS** - /health carries hub_mdns_fw
   (the "AdvPrint Pro mDNS" UDP 5353 firewall-rule state on Windows);
   when the rule is missing the LAN Domain card says so in plain words
   (ip:port keeps working) and the note carries the AP-isolation hint.
   A stale conflict message can never stick any more.

## If the name STILL does not resolve from another device

1. Windows Firewall must allow inbound UDP 5353 - the Setup installer
   adds the rule ("AdvPrint Pro mDNS"); the LAN card tells you when it
   is missing (hub_mdns_fw=false in /health). Run the latest Setup exe
   over the install to re-add it.
2. Some Wi-Fi routers block multicast between wireless devices (AP
   isolation / guest mode). mDNS cannot cross that - use ip:port there
   (or a router DNS entry for a non-.local name).
3. The name must be unique on the network - the hub renames itself to
   advprint-2.local when another device already claims the name (the
   LAN card shows CONFLICT and the reason).

## Upgrade

Run AdvPrint-Pro-Setup-3.5.24.exe over 3.5.23 (config / printers /
history kept), then chrome://extensions -> Reload (extension ID
unchanged, same signing key). The one-time migration renames
printer.local to advprint.local automatically on the first boot.

## Carried unchanged

The 3.5.23 DOMAIN MODE (custom unique domain, claim probe, passive
watch), the ONE-UI console fixes (instant history filter, offline-card
hardening, subtitle under title, Docs in every tab, never-stale
quick-start), FAST PRINT, the IPP job status fix, the version-free
guide with ipp:// paste texts, HIDE PRINTERS and every older story.
'''

TEST3523_DEPIN = [
    # 1. VERSION.txt - version-relative
    ('''    assert V == "3.5.23", V
    assert "AdvPrint Pro (Advanced Printer) 3.5.23" in vt''',
     '''    assert re.fullmatch(r"\\d+\\.\\d+\\.\\d+", V), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt'''),
    # 2. VERSION + VERSION_NAME - version-relative
    ("""        assert 'VERSION = "3.5.23"' in t
        assert 'VERSION_NAME = ("v3.5.23 (CRX SIGNATURE VERIFIED' in t""",
     """        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (CRX SIGNATURE VERIFIED' % V) in t"""),
    # 3. extension surface - version-relative
    ('''    assert '"version": "3.5.23"' in man''',
     '''    assert ('"version": "%s"' % V) in man'''),
    ('''    assert '<span class="ver" id="ver">v3.5.23</span>' in pop''',
     '''    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop'''),
    ('''    assert 'var _apVerFallback = "3.5.23";' in api''',
     '''    assert ('var _apVerFallback = "%s";' % V) in api'''),
    ('''    assert 'brandLine: "Version 3.5.23 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n'''),
    ('''    assert 'brandLine: "সংস্করণ 3.5.23 - AdvPrint Pro' in i18n''',
     '''    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n'''),
    ('''    assert "· v3.5.23" in opts''',
     '''    assert ("· %s" % V) in opts'''),
    # 4. console surface - version-relative
    ("""        assert '<div class="v">v3.5.23</div>' in t
        assert t.count('(BOOT.version || "3.5.23")') == 3
    assert '<div class="v">v3.5.23</div>' in adv()
    assert '(BOOT.version || "3.5.23")' in adv()""",
     """        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()"""),
    # 5. nsi OutFile + deb control - version-relative
    ("""    assert 'OutFile "../dist/AdvPrint-Pro-Setup-3.5.23.exe"' in nsi""",
     """    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi"""),
    ("""    assert "Version: 3.5.23" in ctl""",
     """    assert ("Version: %s" % V) in ctl"""),
    # 6. the landing-page template now teaches the NEW default name
    ('''    assert "ipp://printer.local:@@PORT@@/ipp/print" in docs''',
     '''    assert "ipp://advprint.local:@@PORT@@/ipp/print" in docs'''),
    # 7. the CFG default in the source is advprint.local now
    ("""    assert advprint.CFG.get("hub_domain") == "printer.local\"""",
     """    assert advprint.CFG.get("hub_domain") == "advprint.local\""""),
    ('''    assert '"hub_domain": "printer.local"' in src''',
     '''    assert '"hub_domain": "advprint.local"' in src'''),
    # 8. CHANGELOG / README / START-HERE / API.md - keep the v3.5.23
    #    history AND require the fresh release story
    ('''    assert "## v3.5.23 - DOMAIN MODE" in ch''',
     '''    assert "## v3.5.24 - DOMAIN MODE RELIABILITY" in ch
    assert "## v3.5.23 - DOMAIN MODE" in ch'''),
    ('''    assert "What's new in v3.5.23 (DOMAIN MODE" in rd''',
     '''    assert "What's new in v3.5.24 (DOMAIN MODE RELIABILITY" in rd
    assert "What's new in v3.5.23 (DOMAIN MODE" in rd'''),
    ('''    assert "QUICK NOTE ON v3.5.23 - DOMAIN MODE" in st''',
     '''    assert "QUICK NOTE ON v3.5.24 - DOMAIN MODE RELIABILITY" in st
    assert "QUICK NOTE ON v3.5.23 - DOMAIN MODE" in st'''),
    ('''    assert "v3.5.23 - DOMAIN MODE" in ap''',
     '''    assert "v3.5.24 - DOMAIN MODE RELIABILITY" in ap
    assert "v3.5.23 - DOMAIN MODE" in ap'''),
]


def depin_tests():
    rel = "tests/test_v3523.py"
    t = read(rel)
    n = 0
    for old, new in TEST3523_DEPIN:
        if new in t:
            continue                      # already de-pinned - re-run
        if old not in t:
            die("de-pin anchor missing in %s:\n%s" % (rel, old[:120]))
        t = t.replace(old, new, 1)
        n += 1
    write(rel, t)
    print("  %-42s OK (%d de-pins)" % (rel, n))


def bump_docs():
    # CHANGELOG - new entry on top, history kept
    ch = read("CHANGELOG.md")
    if "## v3.5.24 - DOMAIN MODE RELIABILITY" not in ch:
        anchor = "## v3.5.23 - DOMAIN MODE - ip:port AND domain:port"
        if anchor not in ch:
            die("CHANGELOG anchor missing")
        ch = ch.replace(anchor, CHANGELOG_ENTRY + anchor, 1)
        write("CHANGELOG.md", ch)
        print("  %-42s OK" % "CHANGELOG.md")
    # README - new what's-new on top, history kept
    rd = read("README.md")
    if "What's new in v3.5.24 (DOMAIN MODE RELIABILITY" not in rd:
        anchor = "## What's new in v3.5.23 (DOMAIN MODE"
        if anchor not in rd:
            die("README anchor missing")
        rd = rd.replace(anchor, README_ENTRY + anchor, 1)
        write("README.md", rd)
        print("  %-42s OK" % "README.md")
    # START-HERE - new quick note on top, history kept
    st = read("START-HERE.txt")
    if "QUICK NOTE ON v3.5.24 - DOMAIN MODE RELIABILITY" not in st:
        anchor = "QUICK NOTE ON v3.5.23 - DOMAIN MODE"
        if anchor not in st:
            die("START-HERE anchor missing")
        st = st.replace(anchor, STARTHERE_ENTRY + "\n" + anchor, 1)
        write("START-HERE.txt", st)
        print("  %-42s OK" % "START-HERE.txt")
    # API.md - new section on top of the v3.5.23 one, history kept
    ap = read("docs/API.md")
    if "v3.5.24 - DOMAIN MODE RELIABILITY" not in ap:
        anchor = "**v3.5.23 - DOMAIN MODE + THE ipp:// DOC FIX:**"
        if anchor not in ap:
            die("API.md anchor missing")
        ap = ap.replace(anchor, API_ENTRY + "\n" + anchor, 1)
        write("docs/API.md", ap)
        print("  %-42s OK" % "docs/API.md")
    # RELEASE-NOTES-v3.5.24.md
    rn = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.24.md")
    if not os.path.exists(rn):
        io.open(rn, "w", encoding="utf-8", newline="\n").write(RELEASE_NOTES)
        print("  %-42s OK" % "docs/RELEASE-NOTES-v3.5.24.md")


def bump_version_txt():
    write("VERSION.txt",
          "AdvPrint Pro (Advanced Printer) %s - built %s\n"
          "by Bit Dream IT - Innovative Healthcare Solutions\n"
          % (V_NEW, TODAY))
    print("  %-42s OK" % "VERSION.txt")


def reembed():
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        die("embed_console.py failed:\n" + r.stdout + r.stderr)
    print("  %-42s OK" % "re-embed console into both twins")


def verify():
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        t = read(rel)
        assert ('VERSION = "3.5.24"' in t), rel
        assert "WHAT SHIPPED IN v3.5.24" in t, rel
        assert "THE RESOLVER DRAIN FIX" in t, rel
        assert "advprint.local" in t, rel
        assert "CARRIED FROM v3.5.23 UNCHANGED" in t, rel
        assert "CARRIED FROM v3.5.22 UNCHANGED" in t, rel
        assert "domain_default_migrate" in t, rel
        assert "_mdns_socket_open(ip)" in t, rel
        assert "hub_mdns_fw" in t, rel
    for rel in ("tool/unix/hub/console.html",
                "tool/windows/portable/hub/console.html"):
        t = read(rel)
        assert 'v3.5.24</div>' in t, rel
        assert 'advprint.local' in t, rel
        assert "DOM_NOTE_DEFAULT" in t, rel
        assert "Copy add-printer URL" in t, rel
    assert '"version": "3.5.24"' in read("extension/manifest.json")
    assert "Version: 3.5.24" in read("installer/deb/DEBIAN/control")
    assert "3.5.24" in read("installer/setup.nsi")
    print("  %-42s OK" % "verify()")
    # twins must stay byte-identical
    a = io.open(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                "rb").read()
    b = io.open(os.path.join(ROOT, "tool", "windows", "portable", "hub",
                             "advprint.py"), "rb").read()
    assert a == b, "twins drifted!"
    print("  %-42s OK" % "twins byte-identical")


def main():
    print("bump_3524: %s -> %s" % (V_OLD, V_NEW))
    patch_hub_versions()
    patch_legacy_dashboard_stat()
    bump_version_txt()
    replace_all("extension/manifest.json")
    replace_all("extension/popup.html")
    replace_all("extension/content/api.js")
    replace_all("extension/i18n.js", must_have=2)
    replace_all("extension/options.html")
    replace_all("installer/setup.nsi", must_have=8,
                forbid_older=("3.5.23", "3.5.22"))
    replace_all("installer/deb/DEBIAN/control", forbid_older=("3.5.23",))
    # the console version stamps (both copies; windows copy is mirrored
    # by the embed afterwards, but bump it here too so the embed source
    # of truth is consistent)
    for rel in ("tool/unix/hub/console.html",
                "tool/windows/portable/hub/console.html"):
        replace_all(rel, must_have=4)
    patch_build_all_header()
    bump_docs()
    depin_tests()
    reembed()
    verify()
    print("bump_3524: DONE")


if __name__ == "__main__":
    main()
