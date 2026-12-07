# AdvPrint Pro v3.5.28 - THE SETUP PANEL + THE ONE CHOICE PER HUB + FLEET PREMIUM & SECURE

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

### 7. Carried unchanged (the full history keeps its guarantees)

- **Security hardening carried**: the v3.5.10/3.5.11 audit trail +
  `held_reason`, the auth lockout + rate-limit control, the
  management gates and the token masking all still apply (3.5.28
  adds the FLEET SECURE layer on top: the join nonce, the beat rate
  limit and the fleet audit trail).
- **AUDIT + held_reason**: every management action is still audited;
  the auto-queued answer still carries the real `held_reason`.
- **THE ZIP WAY** (3.5.25): the hub self-hosts the extension ZIP;
  Chrome deletes a downloaded .crx, so the ZIP + Load-unpacked flow
  stays the human install path.
- **SILENT WINDOWS** (3.5.7): no CMD window flashes - the hub runs
  windowless (pythonw / service).
- **REAL WINDOW BUTTONS** (3.5.8): the tray tool keeps real window
  buttons and tab memory.
- **SCANNER-PROOF** (3.5.9): the DEB builder stages + verifies the
  tree (`_read_visible`) before packing - the deb stays unbreakable.
- THE FLEET (3.5.27), THE ONE PRINTER IP (3.5.26), DOMAIN MODE
  (3.5.23/3.5.24), FAST PRINT (3.5.21) and every older feature are
  untouched.
