# AdvPrint Pro v3.5.29 - THE SIMPLE CONNECT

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

### Carried release themes (the release history rides along)

Every older guarantee stays in force and stays documented:
SILENT WINDOWS (no CMD window flashes, v3.5.7), REAL WINDOW BUTTONS
+ BRAND + TAB MEMORY (v3.5.8), the UNBREAKABLE DEB BUILD (v3.5.9),
ONE POWER SWITCH + auto-ON (v3.5.10), the security hardening + the
audit trail work (v3.5.11/3.5.12), SCANNER-PROOF printing and the
`_read_visible` lock (v3.5.13+, with the `held_reason` job gate) -
plus THE FLEET (3.5.27), THE ONE
PRINTER IP (3.5.26), the ZIP delivery (3.5.25), the SETUP PANEL +
per-hub memory + FLEET PREMIUM & SECURE (3.5.28).

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.29.exe` over 3.5.28 (config / printers /
history kept), chrome://extensions -> Reload (extension ID
unchanged, same signing key). Then: extension > Setup > the center
PC's `ip:port` + the hub token (the Token chip in the hub console's
top bar) > Connect. The hub's Fleet tab shows the connection
immediately. Firewall one-time on the center PC: `netsh advfirewall
firewall add rule name="AdvPrint Hub" dir=in action=allow
protocol=TCP localport=9235`.
