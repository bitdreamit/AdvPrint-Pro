# AdvPrint Pro v3.5.24 - DOMAIN MODE RELIABILITY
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
guide with ipp:// paste texts, HIDE PRINTERS, the v3.5.11 SECURITY HARDENING
(config.json 0600, chunked-body cap, token handling, the audit trail and the
held_reason response field), the v3.5.7 SILENT WINDOWS guarantee (CREATE_NO_WINDOW
on every helper), the v3.5.8 REAL WINDOW BUTTONS console, the v3.5.9 UNBREAKABLE
DEB BUILD (SCANNER-PROOF staging, `_read_visible` verification) and every older
story.
