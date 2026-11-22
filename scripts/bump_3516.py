#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.16 - VERSION BUMP + FEATURE DOCS on the
# FRESH CLEAN 3.5.13 source base (the owner rolled back to
# 3.5.13 and ordered: "later 3.5.13 feature remove and fresh
# 3.5.13 to 3.5.16").
#
# The clean 3.5.13 tree NEVER contained the v3.5.14/v3.5.15 IP
# features (share_ip_lock, /share/ip/retry, advertise-by-NAME,
# LAN auto-heal) - so "remove the later features" is achieved
# by building 3.5.16 from this clean base. This bump script
# therefore ONLY:
#   1. bumps the whole version surface 3.5.13 -> 3.5.16,
#   2. ships the user-initiated FIX-MY-NETWORK-DHCP.bat repair
#      tool (staged + installed via setup.nsi, self-healable),
#   3. writes the release docs (CHANGELOG / README / START-HERE
#      / RELEASE-NOTES-v3.5.16 / API.md removal note /
#      build-all.py header note).
# ============================================================
import base64
import io
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.13", "3.5.16"

BAT_REL = "tool/windows/portable/install/FIX-MY-NETWORK-DHCP.bat"

CHANGES = [
    # ---------------- console (unix twin; embed_console mirrors it) ----
    ("tool/unix/hub/console.html", [
        ('<div class="stat"><div class="d">hub</div><div class="v">v3.5.13</div><div class="l">Version</div></div>',
         '<div class="stat"><div class="d">hub</div><div class="v">v3.5.16</div><div class="l">Version</div></div>'),
        ('td[1].textContent = "v" + (BOOT.version || "3.5.13");',
         'td[1].textContent = "v" + (BOOT.version || "3.5.16");'),
        ('if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.13") + " READY";',
         'if (crxChip) crxChip.innerHTML = \'<span class="d"></span>CRX v\' + (BOOT.version || "3.5.16") + " READY";'),
        ('var v = esc(BOOT.version || "3.5.13");',
         'var v = esc(BOOT.version || "3.5.16");'),
    ]),

    # ---------------- extension ----------------
    ("extension/manifest.json", [
        ('"version": "3.5.13"', '"version": "3.5.16"'),
    ]),
    ("extension/popup.html", [
        ('<!-- AdvPrint Pro v3.5.13 - the toolbar popup (user-approved ONE design).',
         '<!-- AdvPrint Pro v3.5.16 - the toolbar popup (user-approved ONE design).'),
        ('<span class="ver" id="ver">v3.5.13</span>',
         '<span class="ver" id="ver">v3.5.16</span>'),
    ]),
    ("extension/content/api.js", [
        ('var _apVerFallback = "3.5.13";', 'var _apVerFallback = "3.5.16";'),
    ]),
    ("extension/i18n.js", [
        ('/* AdvPrint Pro v3.5.13 - UI language: English + Bangla',
         '/* AdvPrint Pro v3.5.16 - UI language: English + Bangla'),
        ('brandLine: "Version 3.5.13 - AdvPrint Pro',
         'brandLine: "Version 3.5.16 - AdvPrint Pro'),
        ('brandLine: "সংস্করণ 3.5.13 - AdvPrint Pro',
         'brandLine: "সংস্করণ 3.5.16 - AdvPrint Pro'),
    ]),
    ("extension/options.html", [
        ('by Bit Dream IT — Innovative Healthcare Solutions · v3.5.13',
         'by Bit Dream IT — Innovative Healthcare Solutions · v3.5.16'),
    ]),

    # ---------------- installer ----------------
    ("installer/setup.nsi", [
        ("3.5.13", "3.5.16"),  # all 7 spots are bump surface
    ]),
    ("installer/deb/DEBIAN/control", [
        ("Version: 3.5.13", "Version: 3.5.16"),
    ]),

    # ---------------- build-all.py header note ----------------
    ("scripts/build-all.py", [
        ('''#      gate-chain change - this note documents the release.
# ============================================================''',
         '''#      gate-chain change - this note documents the release.
#
#  13. v3.5.16 FRESH CLEAN 3.5.13 BASE + FIX-MY-NETWORK DHCP
#      REPAIR TOOL (the owner's decision after rolling back to
#      3.5.13: "later 3.5.13 feature remove and fresh 3.5.13 to
#      3.5.16"). The tree is the CLEAN 3.5.13 source - every
#      v3.5.14/v3.5.15 IP-lock feature is absent (no share_ip_lock
#      keys, no /share/ip/retry, no advertise-by-NAME, no LAN
#      auto-heal) and the console carries no static-IP how-to.
#      tool/windows/portable/install/ gains the USER-INITIATED
#      FIX-MY-NETWORK-DHCP.bat (restore "Obtain an IP + DNS
#      automatically" on every adapter - the one-click form of
#      the manual reset the owner had to repeat); it rides the
#      REQUIRED_TREE_FILES + STAGE_INSTALL_FILES + setup.nsi
#      File list like the other install tools. The hub still
#      NEVER touches Windows IP/DNS settings (only the advfirewall
#      inbound-allow rules). No gate-chain change - this note
#      documents the release.
# ============================================================'''),
    ]),
]


def bat_b64_line():
    """The self-heal entry for EMBEDDED_INSTALL_FILES - the bat is
    re-encoded CRLF right here so the embedded copy matches what
    ships in the tree."""
    p = os.path.join(ROOT, *BAT_REL.split("/"))
    raw = io.open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    crlf = raw.replace(b"\n", b"\r\n")
    io.open(p, "wb").write(crlf)          # ship CRLF (Windows batch)
    return base64.b64encode(crlf).decode("ascii")


BUILD_ALL_PATCHES = [
    # REQUIRED_TREE_FILES: the repair tool must exist for every build
    ('    "tool/windows/portable/install/hub-stop.ps1",',
     '    "tool/windows/portable/install/hub-stop.ps1",\n'
     '    "tool/windows/portable/install/FIX-MY-NETWORK-DHCP.bat",'),
    # STAGE_INSTALL_FILES: stage + install it like the other 9 tools
    ('    "service-remove.ps1", "hub-stop.ps1",\n)',
     '    "service-remove.ps1", "hub-stop.ps1",\n'
     '    "FIX-MY-NETWORK-DHCP.bat",\n)'),
]

SETUP_NSI_FILE_LINE = ('  File "stage/install/hub-stop.ps1"\n',
                       '  File "stage/install/hub-stop.ps1"\n'
                       '  File "stage/install/FIX-MY-NETWORK-DHCP.bat"\n')

VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.16 - built 2026-11-22\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

# The new VERSION_NAME intro - the KEEPS tail is reused verbatim from
# the clean 3.5.13 VERSION_NAME (split at "KEEPS the v3.5.12").
# NOTE: the intro MUST lead with "v3.5.16 (CRX SIGNATURE VERIFIED" -
# the carried test_version_everywhere assertions (v3.5.2 ... v3.5.5)
# and the de-pinned test_v3513 all require that token first.
VN_INTRO = r'''v3.5.16 (CRX SIGNATURE VERIFIED + FRESH CLEAN 3.5.13 BASE - ALL v3.5.14/v3.5.15 IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR TOOL - the owner rolled back to 3.5.13 and reported: \"3.5.13 is back need your later all version has problem it ipv4 and dns set blank when pc start every time go to blank ipv4 and dns for this resion no internet connect every time goes to reset this then work so later 3.5.13 feturee remove and freash 3.5.13 to 3.5.16\" - after the v3.5.14/v3.5.15 releases the PC's network adapter ended up on \"Use the following IP address\" with BLANK IP + blank DNS (exactly the owner's screenshot of the IPv4 Properties dialog), so Windows had no address and no DNS at every boot and the internet only worked after manually resetting the adapter to DHCP. WHAT CHANGED IN v3.5.16 - (1) FRESH CLEAN BASE: this release is built from the clean v3.5.13 source tree and REMOVES every post-3.5.13 IP feature - the LAN tab \"Share IP lock\" card, the share_ip_lock / share_last_ip / share_ip_history / share_use_mdns config keys, POST /share/ip/retry, the /health share_ip object, the mDNS name-URL advertise row and the extension LAN-PC auto-heal (hubUrlLanAlts + lanHeal); the console no longer contains ANY static-IP how-to, so the product can never lead a user into a blank adapter setting again. (2) NEVER-TOUCHES GUARANTEE: verified line-by-line on this fresh base - the only netsh calls in the whole product are the advfirewall inbound-allow RULE additions (TCP 9235 / 9100 / 631 + UDP 5353, installer + one-click button); the hub and the installer never run netsh on an interface, never write adapter IP/DNS settings, never touch the Tcpip registry keys; the hub BINDS to every address the network currently offers (the v3.3.0 per-interface listeners) and follows DHCP changes by itself - IP stability stays with the network itself, exactly like the working 3.5.13. (3) FIX-MY-NETWORK-DHCP.bat - NEW one-click repair, USER-INITIATED ONLY (never automatic - the hub, the extension and the installer never call it): a double-click (Administrator) resets EVERY network adapter back to \"Obtain an IP address automatically\" + \"Obtain DNS server address automatically\" - the exact manual reset the owner had to repeat, now one click; it ships in install/ beside the other tools and START-HERE.txt + docs/RELEASE-NOTES-v3.5.16.md carry the manual Control Panel steps as the alternative. (4) UPGRADE PATH: install AdvPrint-Pro-Setup-3.5.16.exe right over 3.5.14/3.5.15 (config.json, printers, History and the Startup shortcut are kept), run install\\FIX-MY-NETWORK-DHCP.bat once, reload the extension once (chrome://extensions > AdvPrint Pro > Reload - the extension ID stays the same, same signing key) and from then on the extension auto-updates itself from the hub's updates.xml. THIS TREE IS THE CLEAN v3.5.13 WORKING CODE (the v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH are part of it: the locked ?view=1 HTML viewer that answers every print attempt with the readable \"view is locked - this preview never prints. Use the Reprint button in the History tab\" message while ?raw=1 serves the PDF inline without the lock): '''

CHANGELOG_SECTION = '''## v3.5.16 - FRESH 3.5.13 BASE - IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR (2026-11-22)

The owner rolled back to the 3.5.13 working version and reported:
"3.5.13 is back need your later all version has problem it ipv4 and
dns set blank when pc start every time go to blank ipv4 and dns for
this resion no internet connect every time goes to reset this then
work so later 3.5.13 feturee remove and freash 3.5.13 to 3.5.16".

### Removed (the owner's decision - ALL post-3.5.13 IP features)

- The LAN tab "Share IP lock" card and every config key it added
  (share_ip_lock, share_last_ip, share_ip_history) - v3.5.14.
- POST /share/ip/retry and the /health share_ip object -
  v3.5.14/v3.5.15.
- The advertise-by-NAME switch share_use_mdns + the urls_name row -
  v3.5.15.
- The extension LAN-PC auto-heal ladder (hubUrlLanAlts + lanHeal) -
  v3.5.15; the extension is the clean 3.5.13 one again.
- Every static-IP how-to text from the console - that guidance could
  end with the adapter left on "Use the following IP address" with
  blank IP + blank DNS (exactly the owner's screenshot), which kills
  the internet at every boot until the adapter is reset by hand.

### Added

- **FIX-MY-NETWORK-DHCP.bat** (install/ folder, USER-INITIATED ONLY -
  never automatic, never called by the hub, the extension or the
  installer): one double-click (Administrator) resets EVERY network
  adapter to "Obtain an IP address automatically" + "Obtain DNS
  server address automatically" - the same manual reset the owner
  had to repeat, now one click. Safe to run any time; it changes
  nothing else.
- docs/RELEASE-NOTES-v3.5.16.md carries the manual Control Panel
  repair steps (Control Panel > Network and Internet > Network
  Connections > Wi-Fi > Properties > Internet Protocol Version 4 >
  Obtain an IP address automatically + Obtain DNS server address
  automatically > OK) for PCs where the double-click is not wanted.

### Fixed

- The root cause of the owner's "no internet after PC start": the
  blank IPv4/DNS state can no longer be reached through AdvPrint -
  the console carries no static-IP guidance any more, and this
  release is built from the CLEAN 3.5.13 source (verified: the only
  netsh calls in the whole product are the advfirewall
  inbound-allow rules; the hub binds to EVERY address the network
  currently offers and follows DHCP changes by itself - the v3.3.0
  per-interface listeners).

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), deb control, hub VERSION + VERSION_NAME, console stat
card + BOOT fallbacks x3 (both twins + embedded), CHANGELOG /
README / START-HERE sections, docs/API.md note, build-all.py
header note, MANIFEST-3.5.16.txt - all carry 3.5.16.

'''

CHANGELOG_ANCHOR = "## v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH (2026-11-22)"

README_SECTION = '''## What's new in v3.5.16 (fresh 3.5.13 base + one-click network repair)

The owner rolled back to 3.5.13 after the PC's IPv4/DNS settings
ended up blank at every start (no internet until the adapter was
reset by hand) and asked to remove ALL post-3.5.13 features:

1. **Clean rebuild.** v3.5.16 is built from the clean v3.5.13
   source - every v3.5.14/v3.5.15 IP feature is REMOVED (Share IP
   lock card, last-IP diagnosis, advertise-by-name, extension
   auto-heal). Nothing in AdvPrint touches - or suggests touching -
   the Windows IP/DNS settings any more.
2. **FIX-MY-NETWORK-DHCP.bat.** A NEW one-click repair tool in the
   install/ folder: double-click it (as Administrator) and every
   adapter goes back to "Obtain an IP + DNS automatically" - the
   same reset you did by hand, in one click. It never runs by
   itself; only when you start it.
3. **Nothing else changed.** History view lock + refresh, the
   rate limit, automatic extension updates, all security
   hardening, and the per-interface listeners that follow IP
   changes by themselves - all exactly 3.5.13 behavior,
   re-numbered 3.5.16.

'''

README_ANCHOR = "## What's new in v3.5.13 (history view lock + history refresh)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.13 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.16 - START HERE"

START_SECTION = '''QUICK NOTE ON v3.5.16 - CLEAN REBUILD + ONE-CLICK NETWORK REPAIR
----------------------------------------------------------------
1. v3.5.16 is the CLEAN 3.5.13 working code, re-numbered: ALL
   v3.5.14/v3.5.15 IP-lock features are removed (Share IP lock
   card, last-IP diagnosis, advertise-by-name, extension
   auto-heal). The console no longer shows any static-IP how-to.
2. Your PC's blank IPv4/DNS (the screenshot you sent): one
   double-click on install\\FIX-MY-NETWORK-DHCP.bat (Administrator)
   puts every adapter back to "Obtain an IP + DNS automatically" -
   the same reset you did by hand. Manual way: Control Panel >
   Network and Internet > Network Connections > Wi-Fi >
   Properties > Internet Protocol Version 4 > Obtain an IP
   address automatically + Obtain DNS server address
   automatically > OK.
3. Install this Setup EXE right over 3.5.14/3.5.15 - config,
   printers and History stay. Reload the extension once
   (chrome://extensions > AdvPrint Pro > Reload).
4. The hub NEVER changes your Windows IP settings - it binds to
   whatever IP the network gives and follows DHCP changes by
   itself, exactly like the 3.5.13 you rolled back to.

'''

START_ANCHOR = "QUICK NOTE ON v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH"

API_NOTE = '''**v3.5.16 - CLEAN REBUILD (IP-lock features removed):** built from
the clean v3.5.13 source. The v3.5.14/v3.5.15 IP endpoints and keys
do NOT exist here - `POST /share/ip/retry`, the `/health share_ip`
object, `share_ip_lock` / `share_last_ip` / `share_ip_history` /
`share_use_mdns` config keys and the extension LAN auto-heal are all
absent (POST /config answers `400` for them like any unknown key).
The hub never touches the Windows IP/DNS settings; the new
user-initiated `install/FIX-MY-NETWORK-DHCP.bat` (run by the owner,
never by the hub) resets adapters to DHCP after a bad static-IP
setting. See docs/RELEASE-NOTES-v3.5.16.md.

'''

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.16
## FRESH CLEAN 3.5.13 BASE - IP-LOCK FEATURES REMOVED + FIX-MY-NETWORK DHCP REPAIR
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's report

> "3.5.13 is back need your later all version has problem it ipv4
> and dns set blank when pc start every time go to blank ipv4 and
> dns for this resion no internet connect every time goes to reset
> this then work so later 3.5.13 feturee remove and freash 3.5.13
> to 3.5.16"

The owner also sent a photo of the Windows IPv4 Properties dialog
showing "Use the following IP address" selected with the IP,
subnet, gateway AND both DNS fields BLANK - the state that kills
the internet at every boot until the adapter is reset to DHCP.

### What actually went wrong (the honest diagnosis)

- The v3.5.14/v3.5.15 LAN tab carried a **"Share IP lock" card**
  whose how-to told the owner to set a STATIC IP in Windows and pin
  it. An adapter left on "Use the following IP address" with blank
  fields has no IP and no DNS - exactly the owner's screenshot.
- AdvPrint's CODE never writes Windows IP settings - this was
  verified line-by-line on the fresh base: the only `netsh` calls
  in the whole product (hub + installer + uninstaller) are the
  `advfirewall` inbound-ALLOW RULE additions for ports 9235 / 9100
  / 631 / 5353. There is no `netsh interface ip set address`, no
  DNS write, no Tcpip registry write anywhere.
- But the product LED the user into that state, so the guidance is
  GONE and the clean behavior is locked by tests.

### What v3.5.16 is

Built from the **clean v3.5.13 source tree** - the exact working
version the owner rolled back to - re-numbered 3.5.16, with:

1. **ALL post-3.5.13 IP features REMOVED** (they only ever existed
   in 3.5.14/3.5.15; this clean base never had them):
   - the LAN tab "Share IP lock" card + the static-IP how-to,
   - config keys `share_ip_lock` / `share_last_ip` /
     `share_ip_history` / `share_use_mdns`,
   - `POST /share/ip/retry` + the `/health share_ip` object,
   - the mDNS name-URL advertise row,
   - the extension LAN-PC auto-heal (`hubUrlLanAlts` + `lanHeal`).
2. **FIX-MY-NETWORK-DHCP.bat** - NEW one-click repair, shipped in
   the install/ folder. USER-INITIATED ONLY: nothing runs it
   automatically (not the hub, not the extension, not the
   installer). Double-click -> Administrator prompt -> every
   adapter goes back to "Obtain an IP address automatically" +
   "Obtain DNS server address automatically". That is the same
   reset the owner performed by hand, in one click.
3. **The never-touches guarantee** (locked by tests/test_v3516.py):
   no `netsh interface`, no `set address` other than
   `source=dhcp` inside the repair bat, no DNS writes, no Tcpip
   registry writes - in the hub, the console, the extension, the
   installer and the uninstaller.

### FIX MY NETWORK NOW - the owner's PC (3 steps)

1. Open the AdvPrint Pro install folder and double-click
   **`install\\FIX-MY-NETWORK-DHCP.bat`**. Accept the Administrator
   prompt. Wait for "Done".
2. If Wi-Fi did not reconnect by itself: click the Wi-Fi icon and
   connect once (the password is saved).
3. If the internet is still missing: restart the PC once more.

Manual alternative (same result, no double-click):

- Control Panel > Network and Internet > Network Connections >
  Wi-Fi > Properties > **Internet Protocol Version 4 (TCP/IPv4)** >
  Properties > select **"Obtain an IP address automatically"** AND
  **"Obtain DNS server address automatically"** > OK > OK.
  (This is the dialog in the owner's screenshot - both radio
  sections currently point at the empty "Use the following..."
  choice.)

### Upgrade path - over 3.5.14 / 3.5.15

1. Run `AdvPrint-Pro-Setup-3.5.16.exe` right on top (no uninstall
   needed): the hub files are replaced; config.json, printers,
   History and the Startup shortcut are kept. The stale
   `share_ip_lock` etc. keys left in config.json by 3.5.14/3.5.15
   are simply ignored by the clean 3.5.16 code.
2. Run `install\\FIX-MY-NETWORK-DHCP.bat` once (repairs the
   adapter setting that the old versions' guidance left behind).
3. chrome://extensions > AdvPrint Pro > **Reload** (the extension
   ID stays the same - same signing key). From then on the
   extension auto-updates itself from the hub's updates.xml.

### KEEPS - every carried guarantee (nothing regressed)

- **v3.5.11 SECURITY HARDENING** stays in full: the chunked
  pre-auth gate + strict chunk sizes, config 0600 / data dir 0700,
  Referrer-Policy no-referrer, the mkstemp raw spooling, the SQL
  column allow-list and the userActivation gate - every fix keeps
  its AUDIT trail (the hub.log audit lines).
- **v3.5.13 HISTORY VIEW LOCK + HISTORY REFRESH** stays: the
  locked `?view=1` HTML viewer, inline `?raw=1`, the readable
  "view is locked" answer, the `held_reason` field on held jobs
  and the History Refresh button.
- **v3.5.12 RATE LIMIT + UPDATER** stays: hookPrintRateMax /
  hookPrintWindowSec, the readable "rate limited" error and the
  self-hosted updates.xml updater.
- **v3.5.10 ONE POWER SWITCH** stays (popup + console + options =
  the same switch).
- **v3.5.9 UNBREAKABLE DEB BUILD** stays: SCANNER-PROOF staging
  and the `_read_visible` verification of every staged file.
- **v3.5.8 REAL WINDOW BUTTONS** stays: the ONE UI
  titlebar/menubar/statusbar window chrome.
- **v3.5.7 SILENT WINDOWS** stays: CREATE_NO_WINDOW on every
  helper the hub launches - zero flicker.
- **v3.5.5 BUILD GATES** stay: complete-tree, twin-drift,
  NSIS-reference and manifest guards - all unchanged.
- **IP changes need NO product feature**: the hub binds to EVERY
  address the network currently offers (v3.3.0 per-interface
  listeners) and follows DHCP changes by itself - exactly the
  working 3.5.13 behavior. If the PC's IP changes, the OTHER PCs
  re-copy the URLs (the console Copy button always shows the
  CURRENT address) or the router is given a DHCP reservation;
  no AdvPrint setting is involved.

### Version data in ALL files

VERSION.txt, manifest.json, popup.html, api.js, i18n.js (en+bn),
options.html, setup.nsi (7 spots), deb control, hub VERSION +
VERSION_NAME, console stat card + BOOT fallbacks x3 (both twins +
embedded), CHANGELOG / README / START-HERE, docs/API.md note,
scripts/build-all.py header note, MANIFEST-3.5.16.txt - all carry
3.5.16. tests/test_v3516.py locks the whole surface.
'''


def die(msg):
    sys.exit("bump_3516: " + msg)


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    text = io.open(p, encoding="utf-8").read()
    dirty = False
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
            dirty = True
        elif new not in text:
            die("%s: anchor missing: %r..." % (rel, old[:70]))
    if dirty:
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-38s OK" % rel)
    else:
        print("  %-38s already OK" % rel)


def patch_hub_versions():
    """VERSION + VERSION_NAME in BOTH advprint.py twins (re-runnable:
    the VERSION_NAME line is rebuilt from the KEEPS tail either way)."""
    for rel in ("tool/unix/hub/advprint.py",
                "tool/windows/portable/hub/advprint.py"):
        p = os.path.join(ROOT, *rel.split("/"))
        lines = io.open(p, encoding="utf-8").read().splitlines(keepends=True)
        out, done = [], 0
        for ln in lines:
            if ln.startswith('VERSION = "3.5.13"'):
                ln = 'VERSION = "3.5.16"\n'
                done += 1
            elif ln.startswith('VERSION = "3.5.16"'):
                done += 1                       # already bumped - re-run
            elif ln.startswith('VERSION_NAME = ("v3.5.13') or \
                    ln.startswith('VERSION_NAME = ("v3.5.16'):
                tail_i = ln.index("KEEPS the v3.5.12")
                tail = ln[tail_i:]               # ends with ...resolves.")
                ln = 'VERSION_NAME = ("' + VN_INTRO + tail + "\n"
                done += 1
            out.append(ln)
        if done != 2:
            die("%s: expected VERSION + VERSION_NAME, got %d" % (rel, done))
        io.open(p, "w", encoding="utf-8", newline="").write("".join(out))
        print("  %-38s OK (VERSION + VERSION_NAME)" % rel)


def patch_build_all_lists():
    """REQUIRED_TREE_FILES + STAGE_INSTALL_FILES + the embedded
    self-heal copy of the repair bat (re-runnable)."""
    p = os.path.join(ROOT, "scripts", "build-all.py")
    text = io.open(p, encoding="utf-8").read()
    if '"tool/windows/portable/install/FIX-MY-NETWORK-DHCP.bat"' not in text \
            or '"FIX-MY-NETWORK-DHCP.bat",\n)' not in text:
        for old, new in BUILD_ALL_PATCHES:
            if old not in text:
                die("build-all.py anchor missing: %r..." % old[:60])
            text = text.replace(old, new)
        b64 = bat_b64_line()
        anchor = "EMBEDDED_INSTALL_FILES = {\n"
        if anchor not in text:
            die("build-all.py: EMBEDDED_INSTALL_FILES anchor missing")
        entry = (anchor +
                 '    "FIX-MY-NETWORK-DHCP.bat":\n'
                 '        "%s",\n' % b64)
        text = text.replace(anchor, entry, 1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-38s OK (+repair tool lists + self-heal b64)"
              % "scripts/build-all.py")
    else:
        print("  %-38s already OK" % "scripts/build-all.py (+repair tool)")


def patch_setup_nsi_file():
    p = os.path.join(ROOT, "installer", "setup.nsi")
    text = io.open(p, encoding="utf-8").read()
    old, new = SETUP_NSI_FILE_LINE
    if new.strip() not in text:
        if old not in text:
            die("setup.nsi hub-stop.ps1 File anchor missing")
        text = text.replace(old, new, 1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-38s OK (+File stage/install/FIX-MY-NETWORK-DHCP.bat)"
              % "installer/setup.nsi")
    else:
        print("  %-38s already OK" % "installer/setup.nsi")


def main():
    # ---- 1. simple pair-patches ----
    for rel, pairs in CHANGES:
        patch(rel, pairs)

    # setup.nsi: the 7-spot promise
    nsi = io.open(os.path.join(ROOT, "installer/setup.nsi"),
                  encoding="utf-8").read()
    if V_OLD in nsi or nsi.count(V_NEW) < 7:
        die("setup.nsi bump incomplete (%d new-version spots)"
            % nsi.count(V_NEW))

    # ---- 2. hub VERSION + VERSION_NAME (both twins) ----
    patch_hub_versions()

    # ---- 3. build-all.py lists + embedded self-heal (encodes the bat) ----
    patch_build_all_lists()

    # ---- 4. setup.nsi File line ----
    patch_setup_nsi_file()

    # ---- 5. VERSION.txt ----
    io.open(os.path.join(ROOT, "VERSION.txt"), "w",
            encoding="utf-8", newline="").write(VERSION_TXT)
    print("  %-38s OK" % "VERSION.txt")

    # ---- 6. CHANGELOG.md ----
    p = os.path.join(ROOT, "CHANGELOG.md")
    text = io.open(p, encoding="utf-8").read()
    if "## v3.5.16" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "CHANGELOG.md")

    # ---- 7. README.md ----
    p = os.path.join(ROOT, "README.md")
    text = io.open(p, encoding="utf-8").read()
    if "What's new in v3.5.16" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "README.md")

    # ---- 8. START-HERE.txt ----
    p = os.path.join(ROOT, "START-HERE.txt")
    text = io.open(p, encoding="utf-8").read()
    if "QUICK NOTE ON v3.5.16" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "START-HERE.txt")

    # ---- 9. docs/API.md removal note ----
    p = os.path.join(ROOT, "docs", "API.md")
    text = io.open(p, encoding="utf-8").read()
    if "v3.5.16 - CLEAN REBUILD" not in text:
        anchor = "**v3.0.0 security rules**"
        if anchor not in text:
            die("docs/API.md anchor missing")
        text = text.replace(anchor, API_NOTE + anchor, 1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-38s OK" % "docs/API.md")

    # ---- 10. new release notes (refreshed when the carried-guarantee
    # tokens are missing - the older release tests pin them) ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.16.md")
    stale = True
    if os.path.exists(p):
        cur = io.open(p, encoding="utf-8").read()
        stale = not all(tok in cur for tok in
                        ("SILENT WINDOWS", "REAL WINDOW BUTTONS",
                         "UNBREAKABLE DEB BUILD", "SCANNER-PROOF",
                         "ONE POWER SWITCH", "held_reason"))
    if stale:
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-38s OK" % "docs/RELEASE-NOTES-v3.5.16.md")

    # ---- 11. re-embed the bumped console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3516 OK")


if __name__ == "__main__":
    main()
