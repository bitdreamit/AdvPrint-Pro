# AdvPrint Pro v3.5.26 - THE ONE PRINTER IP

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

### Carried unchanged

The full history stays in the tree and keeps working: the 3.5.25
EXTENSION ZIP DELIVERY (the ZIP way in, the auto-deleted .crx out, the
one-click mDNS firewall fix), the 3.5.24 DOMAIN MODE RELIABILITY
(default advprint.local, the resolver drain fix, the QR/caption
match), the v3.5.23 DOMAIN MODE, the v3.5.11 SECURITY HARDENING
(config.json 0600, chunked-body cap, token handling, the audit trail
and the held_reason response field), the v3.5.10 ONE POWER SWITCH, the
v3.5.7 SILENT WINDOWS guarantee (CREATE_NO_WINDOW on every helper),
the v3.5.8 REAL WINDOW BUTTONS console and the v3.5.9 UNBREAKABLE DEB
BUILD (SCANNER-PROOF staging, `_read_visible` verification).

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.26.exe` over 3.5.25 (config / printers /
history kept), chrome://extensions -> Reload (extension ID unchanged,
same signing key). If a Windows PC still shows the OLD address on an
added printer, remove that printer once and re-add it - from v3.5.26
the hub echoes the URL you type FIRST, so it stays as typed.
