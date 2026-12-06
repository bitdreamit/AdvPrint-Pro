# AdvPrint Pro v3.5.27 - THE FLEET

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


## Carried release themes (still in force, unchanged)

- **SILENT WINDOWS** (v3.5.7): CREATE_NO_WINDOW on every helper the
  hub launches - zero flicker, no CMD window flashes.
- **REAL WINDOW BUTTONS + BRAND + TAB MEMORY** (v3.5.8): the console
  keeps its real minimize/maximize/close buttons, the brand and the
  last-open tab.
- **SCANNER-PROOF DEB STAGING** (v3.5.9): the unbreakable deb build
  stages a complete tree before dpkg-deb runs.
- **SECURITY HARDENING** (v3.5.11): the external-audit fixes ride
  every release - chunked-body pre-auth gate, boolean auto_queued,
  0600 config.json, Referrer-Policy, mkstemp raw spool files, the
  user-activation print hook, the JOB_UPDATE_COLUMNS allow-list.
- **AUDIT + held_reason** (v3.5.10/3.5.11): every management action
  lands in the audit trail; a held job's reason travels in its own
  `held_reason` response field (auto_queued stays a real boolean).
- **THE LOCKED PREVIEW + _read_visible** (v3.5.13): the locked
  ?view=1 viewer never prints; ?raw=1 serves the PDF inline.
- **THE ONE PRINTER IP** (v3.5.26) and **THE FLEET** (v3.5.27) as
  documented above.
