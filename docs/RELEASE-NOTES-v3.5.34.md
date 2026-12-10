# Release Notes - AdvPrint Pro v3.5.34 - THE CENTER STATUS FIX
by Bit Dream IT - Innovative Healthcare Solutions

The owner: "Hub offline - jobs are saved and will retry / Retry now /
Select printer: Microsoft Print to PDF [default] (ready) / Power: Hub
not reachable. Start it: python advprint.py serve - connect hub print
from also print work but view it extention show hub offline, work but
why show hub offline i think it show status off 127.0.0.1 but it
connected enterpchub, also option not goes ceter pc view not goes,
chrome extention diffrent pc connect bug exist".

## The one-line summary

The extension PRINTED through the center hub but the STATUS always
asked 127.0.0.1 - so the popup showed "Hub offline" while every job
printed fine, and the Options page could never reach the center PC
view. v3.5.34 makes the status, the Options page and every sync path
follow the SAME active hub the printing uses.

## What was wrong (root causes, all four found)

1. **hubStatus probed the wrong hub.** With Share Send off, the
   `hubStatus` handler probed ONLY `cfg.hubUrl` (127.0.0.1:9235) and
   answered with that result alone - even though printing resolves its
   target through the self/center ladder (`activeHub`). A child PC
   with `hubMode=center` (the "Simple Connect" to the center PC) had a
   dead 127.0.0.1 by design, so the popup ALWAYS showed "Hub offline -
   jobs are saved and will retry" + "Start it: python advprint.py
   serve" while printing worked.
2. **The Options page ignored center mode + hid its own input.**
   `options.js` probed `hubUrl` (127.0.0.1) only; `#hubRow` (the hub
   address input) carried `display:none` and NO code ever showed it -
   the offline text even said "check the hub address above" while no
   address field existed on screen. The center PC view was impossible
   to reach ("option not goes ceter pc view not goes").
3. **The background config cache never saw external writes.** The
   options page writes `hubUrl` / token keys straight into
   chrome.storage; `loadCfg()` cached the config forever, so a hub
   switch could stay invisible to the print path until the service
   worker was killed (part of the "different PC connect bug").
4. **Rules mirror, prefs sync, update checks, token heal - all on the
   self hub.** `hubRulesSyncBase()`, `autoHealToken()` and
   `tokenDetect()` hardcoded `cfg.hubUrl`: a child PC synced its rules
   into nothing, never saw hub-served updates, and token heal tried to
   overwrite the WRONG token field.

## What changed

- `hubStatus` probes the SELF hub (for the Share Receive facts) and
  the ACTIVE hub (the same self/center ladder the printing uses); the
  active hub's answer IS the status. The self probe seeds the
  auto-mode probe cache so no hub is asked twice.
- The popup names WHICH hub is offline: "Center hub offline" +
  "Center hub not reachable - start AdvPrint Pro on THAT PC (python
  advprint.py serve) and allow inbound TCP 9235 (FIX-FIREWALL.bat),
  then press Retry now" with the center address shown. When the
  center answers, the status line shows the center's own version and
  the "(center hub)" tag (EN + BN strings added).
- Options page: the hub address row is ALWAYS visible (with a hint
  line), the page resolves the ACTIVE hub via `hubState`, "Use this
  hub" runs the SAME `/connect/pair` handshake as the popup (loopback
  = This PC hub, LAN address = the center; exact wrong-token vs
  firewall vs down reasons), the pasted token lands in the RIGHT
  field (`token` vs `centerToken`), and when the center hub answers:
  the extension's own panel (printer + history ON THAT HUB) AND the
  center hub's console opens in a new tab automatically (once).
- `chrome.storage.onChanged` now invalidates the background config
  cache + the self/center probe cache the moment any routing-relevant
  key changes - a hub switch reaches the print path instantly.
- `hubRulesSyncBase()` follows the ACTIVE hub (rules mirror, ext_prefs
  sync, extension update check); `autoHealToken()` + `tokenDetect()`
  heal the ACTIVE hub's own token field, loopback-guarded (a healed
  local token can never overwrite the center profile).
- Hub-served extension rebuilt from this tree: the embedded ZIP
  (EXT_ZIP_B64, the human "ZIP way" install) and the signed CRX (same
  extension ID likldbkamojokkfdlcjibiljpgbbnohc, signature verified)
  both carry 3.5.34 now.
- Version bump across the kit: extension 3.5.34, hub VERSION +
  VERSION_NAME, gui_app, console stat, run_hub.bat/.sh,
  FIX-FIREWALL.bat, setup.nsi (installer builds
  AdvPrint-Pro-Setup-3.5.34.exe), VERSION.txt, START-HERE.txt,
  README, docs/API.md; CHANGELOG entry added; tests/test_v3534.py +
  scripts/smoke_v3534.py lock the release.

## Verified

- Behavioural harness (Node VM + mock chrome + mock hubs): 25/25 -
  hubMode=center + dead 127.0.0.1 + live center => status ok=true,
  active_is_center=true, version from the center; auto ladder falls
  to the center; no center => honest offline; wrong pairing token =>
  exact reason; unreachable center => firewall reason; hubState =>
  activeUrl=center; tokenDetect on a remote hub => "the hub only
  gives the token to programs on the hub PC itself"; printers come
  from the center hub.
- The hub twins (tool/unix/hub + tool/windows/portable/hub) compile
  and stay byte-identical after the bump + re-embed.
- CRX verify: ID matches the release key, RSA signature OK, payload
  zip OK, extension version 3.5.34.
- All extension JS passes `node --check`; manifest.json parses.

## Update checklist (the "different PC" fix needs BOTH sides)

1. Center PC: replace the hub with this zip's `advprint.py` (or rerun
   the Setup exe once built) and keep it running (`python advprint.py
   serve` / run_hub.bat). Run FIX-FIREWALL.bat on the CENTER PC once
   if other PCs still cannot reach it.
2. Every child PC (operator browser): update the extension - the hub
   serves it at http://<center-ip>:9235/extension (the ZIP way), or
   load this zip's `extension/` folder via chrome://extensions >
   Developer mode > Load unpacked. The popup then shows
   "Connected ... (center hub)".
