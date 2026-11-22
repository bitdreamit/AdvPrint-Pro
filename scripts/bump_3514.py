#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - VERSION BUMP + FEATURE DOCS (everything
# outside the hub/console feature code, which patch_3514_hub*.py
# and patch_3514_console.py own; the console stat card + BOOT
# fallbacks are bumped HERE, then re-embedded).
#
# Bump surface (every spot v3.5.13 bumped, per its 7-point test):
# console.html stat card + BOOT.version fallbacks x3 (then
# scripts/embed_console.py refreshes the CONSOLE_HTML r-string in
# BOTH advprint.py twins), VERSION.txt, manifest.json, popup.html
# (comment + ver span), api.js _apVerFallback, i18n.js (header +
# en + bn brandLine), options.html bar, setup.nsi (7 spots),
# deb control, CHANGELOG / README / START-HERE new-release
# sections, docs/RELEASE-NOTES-v3.5.14.md (new), docs/API.md
# (POST /share/ip/retry + /health share_ip), build-all.py header
# note (step 13). Historical feature tags (v3.5.13 view-lock
# comment tags, v3.5.12 power-panel rows, RELEASE-NOTES-v3.5.13)
# stay untouched - they name the version that INTRODUCED the thing.
# test_v3513.py is de-pinned the same way test_v3512.py was
# (dynamic version, dynamic START-HERE title, release-notes file
# pinned to v3.5.13 as immutable history).
# ============================================================
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V_OLD, V_NEW = "3.5.13", "3.5.14"

CHANGES = [
    # ---------------- VERSION.txt ----------------
    ("VERSION.txt", None),  # rewritten wholesale below

    # ---------------- extension ----------------
    ("extension/manifest.json", [
        ('"version": "3.5.13"', '"version": "3.5.14"'),
    ]),
    ("extension/popup.html", [
        ('<!-- AdvPrint Pro v3.5.13 - the toolbar popup (user-approved ONE design).',
         '<!-- AdvPrint Pro v3.5.14 - the toolbar popup (user-approved ONE design).'),
        ('<span class="ver" id="ver">v3.5.13</span>',
         '<span class="ver" id="ver">v3.5.14</span>'),
    ]),
    ("extension/content/api.js", [
        ('var _apVerFallback = "3.5.13";', 'var _apVerFallback = "3.5.14";'),
    ]),
    ("extension/i18n.js", [
        ('/* AdvPrint Pro v3.5.13 - UI language: English + Bangla',
         '/* AdvPrint Pro v3.5.14 - UI language: English + Bangla'),
        ('brandLine: "Version 3.5.13 - AdvPrint Pro',
         'brandLine: "Version 3.5.14 - AdvPrint Pro'),
        ('brandLine: "সংস্করণ 3.5.13 - AdvPrint Pro',
         'brandLine: "সংস্করণ 3.5.14 - AdvPrint Pro'),
    ]),
    ("extension/options.html", [
        ('by Bit Dream IT — Innovative Healthcare Solutions · v3.5.13',
         'by Bit Dream IT — Innovative Healthcare Solutions · v3.5.14'),
    ]),

    # ---------------- installer ----------------
    ("installer/setup.nsi", [
        ("3.5.13", "3.5.14"),  # all 7 spots are bump surface
    ]),
    ("installer/deb/DEBIAN/control", [
        ("Version: 3.5.13", "Version: 3.5.14"),
    ]),

    # ---------------- build-all.py header note ----------------
    ("scripts/build-all.py", [
        ('''#      ?raw=1 serves the original PDF inline without the lock; the
#      default stays a download. The History tab gains a Refresh
#      button (one-click re-fetch, date-filter aware). No
#      gate-chain change - this note documents the release.
# ============================================================''',
         '''#      ?raw=1 serves the original PDF inline without the lock; the
#      default stays a download. The History tab gains a Refresh
#      button (one-click re-fetch, date-filter aware). No
#      gate-chain change - this note documents the release.
#
#  13. v3.5.14 SHARE IP LOCK + IP-CHANGE RECOVERY (the owner's
#      ask). New config keys share_ip_lock / share_last_ip /
#      share_ip_history; the boot "try last IP" diagnosis, the
#      3-second live share-IP watcher, POST /share/ip/retry and
#      the /health share_ip object; the LAN tab "Share IP lock"
#      card; the 421 answer names the mDNS name. No gate-chain
#      change - this note documents the release.
# ============================================================'''),
    ]),

    # ---------------- docs ----------------
    ("docs/API.md", [
        ('| `POST /jobs/{id}/reprint` | Queue an exact copy of the job |',
         '| `POST /share/ip/retry` | **v3.5.14** Re-run the SHARE IP boot '
         'diagnosis NOW ("Try last IP" button, Console > LAN Sharing > '
         'Share IP lock): compares the remembered last-run IP with the '
         'current one, refreshes the persisted memory (config.json '
         'share_last_ip + share_ip_history) and forces the mDNS/AirPrint '
         're-announce. Token-gated + audited. Response: `{ok, share_ip:{'
         'lock, lock_active, current, ips, last_ip, last_run_same, changed, '
         'changed_from, verdict, history, mdns_name, urls}}`. `GET /health` '
         'carries the same `share_ip` object live. Set/clear the lock with '
         '`POST /config {"share_ip_lock": "192.168.1.200"}` (IPv4 or empty '
         '= auto) |'),
    ]),

    # ---------------- console version spots (then re-embed) ----------
    ("tool/unix/hub/console.html", [
        ('<div class="stat"><div class="d">hub</div><div class="v">v3.5.13</div><div class="l">Version</div></div>',
         '<div class="stat"><div class="d">hub</div><div class="v">v3.5.14</div><div class="l">Version</div></div>'),
        ('td[1].textContent = "v" + (BOOT.version || "3.5.13");',
         'td[1].textContent = "v" + (BOOT.version || "3.5.14");'),
        ('(BOOT.version || "3.5.13") + " READY";',
         '(BOOT.version || "3.5.14") + " READY";'),
        ('var v = esc(BOOT.version || "3.5.13");',
         'var v = esc(BOOT.version || "3.5.14");'),
    ]),

    # ---------------- test de-pin (test_v3512 pattern) ----------------
    ("tests/test_v3513.py", [
        ('''    assert V == "3.5.13"
    assert advprint.VERSION == V
    # the older release tests (v351-v355) pin the source shape
    # 'VERSION_NAME = ("v<version> (CRX SIGNATURE VERIFIED' - keep it
    assert advprint.VERSION_NAME.startswith(
        "v%s (CRX SIGNATURE VERIFIED + HISTORY VIEW LOCK" % V)''',
         '''    # v3.5.14: dynamic version (reads VERSION.txt) - the feature
    # strings stay asserted, the version number itself must NOT
    # be pinned or every later bump would break this file (same
    # pattern as test_v3511 / test_v3512 / test_v353 / test_v359).
    assert advprint.VERSION == V
    # the older release tests (v351-v355) pin the source shape
    # 'VERSION_NAME = ("v<version> (CRX SIGNATURE VERIFIED' - keep it
    assert advprint.VERSION_NAME.startswith("v%s (CRX SIGNATURE VERIFIED" % V)'''),
        ('''    st = io.open(os.path.join(ROOT, "START-HERE.txt"), encoding="utf-8").read()
    assert "v3.5.13 - START HERE" in st
    assert "QUICK NOTE ON v3.5.13" in st''',
         '''    st = io.open(os.path.join(ROOT, "START-HERE.txt"), encoding="utf-8").read()
    # v3.5.14: the START-HERE title follows the current release
    assert ("AdvPrint Pro (Advanced Printer) v%s - START HERE" % V) in st
    assert "QUICK NOTE ON v3.5.13" in st   # the v3.5.13 note stays'''),
    ]),
]

VERSION_TXT = ("AdvPrint Pro (Advanced Printer) 3.5.14 - built 2026-11-22\n"
               "by Bit Dream IT - Innovative Healthcare Solutions\n")

README_SECTION = '''## What's new in v3.5.14 (share IP lock + IP-change recovery)

1. **The "PC rebooted and the share IP changed" problem is solved in
   depth.** DHCP can hand this PC a NEW IP at every boot - the Send
   links, invites and `ipp://IP/ipp/print` printers saved on OTHER
   PCs still point at the old address and silently stop working.
   The hub now remembers the LAN IP it served on (`share_last_ip` +
   a last-8 ring in config.json), compares at every boot and says
   the readable verdict in the LAN tab + hub.log: **IP unchanged**
   (saved links keep working), **IP CHANGED old -> new** (with the
   concrete fix), or **back on a previous address** (old links work
   again by themselves).
2. **Share IP lock.** Set a static IP (or a DHCP reservation), then
   pin it in Console > LAN Sharing > Share IP lock - every share
   URL advertises exactly that IP. While the locked IP is not on
   this PC right now, the hub falls back to the auto IP and says so
   instead of advertising a dead address.
3. **"Try last IP" button + live watch.** The card re-runs the
   diagnosis on demand (`POST /share/ip/retry`); the health
   refresher notices a runtime IP change (DHCP renew, laptop moved
   networks), logs it and forces the mDNS/AirPrint re-announce so
   phones discover the hub at the new address without touching
   anything. The IP-change-proof address is the mDNS name
   (`<hostname>.local`) - add the printer with it once and it
   follows IP changes by itself.

'''

README_ANCHOR = "## What's new in v3.5.13 (history view lock + history refresh)"

START_TITLE_OLD = "AdvPrint Pro (Advanced Printer) v3.5.13 - START HERE"
START_TITLE_NEW = "AdvPrint Pro (Advanced Printer) v3.5.14 - START HERE"
START_SECTION = '''QUICK NOTE ON v3.5.14 - SHARE IP LOCK + IP-CHANGE RECOVERY
----------------------------------------------------------
1. Shares broke after a reboot? The hub now diagnoses it: it
   remembers the LAN IP it served on, compares at every boot and
   says IP UNCHANGED / IP CHANGED old -> new / back on a previous
   address - in hub.log and in Console > LAN Sharing > Share IP
   lock (new v3.5.14 card with the served-IP history).
2. Fix it permanently: set a STATIC IP (Windows: Settings > Network
   > IP assignment > Manual; or a DHCP reservation in the router),
   then LOCK it in the new card - every share URL then advertises
   that IP. Or add the printer once by the mDNS name shown in the
   card (<hostname>.local): it follows IP changes by itself.
3. "Try last IP" re-runs the diagnosis now; a live IP change
   (DHCP renew, laptop moved networks) is logged and re-announced
   over mDNS automatically.

'''
START_ANCHOR = "QUICK NOTE ON v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH"

CHANGELOG_SECTION = '''## v3.5.14 - SHARE IP LOCK + IP-CHANGE RECOVERY (2026-11-22)

The extra feature + UI the owner asked for ("share ip lock when
comput open some time it ip change how solve this can static ip hub
repen try last ip to diagian ip previous ip same if failed it tray
own ... when laptop printer connect a network when it goes other
network it ip problem and change this time share connect ip ipp or
share from other not work how also solve"):

### Added

- **SHARE IP LOCK** (`share_ip_lock` config key): pin this PC's
  static IP and every share URL (LAN, Send portal, invite, IPP,
  QRs) advertises exactly that IP. While the locked IP is not on
  any adapter right now, the hub falls back to the auto-detected
  IP and SAYS SO (`/health share_ip.lock_active` + the LAN card)
  instead of advertising a dead address.
- **LAST-IP DIAGNOSIS ("try last IP")**: the hub persists the LAN
  IP it served on (`share_last_ip` + the last-8 `share_ip_history`
  ring, written 0600/atomic like every config write). Every boot
  compares and logs the readable verdict: IP UNCHANGED (saved
  links keep working) / IP CHANGED `<old> -> <new>` (with the
  concrete fix: re-copy URLs, re-add the printer, keep it added by
  the mDNS name, or set a static IP / DHCP reservation and pin it
  as the lock) / back on a PREVIOUS address (old links work
  again). The bind never depends on the old IP - the per-interface
  listeners already serve every current address (v3.3.0).
- **LIVE WATCH**: the health refresher (every 3 s) notices a
  runtime IP change (DHCP renew, laptop moved networks), logs it,
  persists it and forces the mDNS/AirPrint re-announce so phones
  discover the hub at the NEW address without touching anything.
- **POST /share/ip/retry**: the LAN tab "Try last IP" button -
  re-runs the boot diagnosis now + re-announces discovery
  (token-gated + audited `share.ip_retry`).
- **LAN TAB CARD "Share IP lock"**: current + last + history IPs,
  LOCKED / AUTO / CHANGED chips, the mDNS name
  (`<hostname>.local` - the IP-change-proof address), lock input
  with Lock/Clear, Try-last-IP, Copy-URLs, and the static-IP /
  moved-laptop how-to.
- **421 hint**: the foreign-Host answer now names the mDNS name
  and the re-copy path (the stale-bookmark case).

### Version data in ALL files

VERSION.txt, manifest.json (+ update_url), popup.html, api.js
_apVerFallback, i18n.js en+bn brandLine, options.html, setup.nsi
(7 spots), deb control, hub VERSION + VERSION_NAME ("v3.5.14 (CRX
SIGNATURE VERIFIED + SHARE IP LOCK + IP-CHANGE RECOVERY ...)"),
console boot fallbacks x3 + hub stat card (both twins + embedded),
CHANGELOG/README/START-HERE sections, docs/API.md - all carry
3.5.14.

'''
CHANGELOG_ANCHOR = "## v3.5.13 - HISTORY VIEW LOCK + HISTORY REFRESH"

RELEASE_NOTES = '''# Release notes - AdvPrint Pro v3.5.14
## SHARE IP LOCK + IP-CHANGE RECOVERY
by Bit Dream IT - Innovative Healthcare Solutions - built 2026-11-22

### The owner's ask

> "update extra feture and ui add this share ip lock when comput
> open some time it ip change how solve this can static ip hub repen
> try last ip to diagian ip previous ip same if failed it tray own
> then when laptop printer connect a network when it goes other
> network it ip problem and change this time share connect ip ipp or
> share from other not work how also solve"

### Why shares break after a reboot (the problem)

DHCP hands this PC a NEW IP at every boot. The hub itself follows
fine - since v3.3.0 the LAN listeners bind EVERY current interface
IPv4 + IPv6 and the 3-second health refresher rebinds on any
interface change. What BREAKS is the OTHER side: the Send links,
invites and `ipp://IP/ipp/print` printers saved on other PCs still
point at the OLD address. Phones that discovered the hub via
AirPrint/mDNS recover by themselves (the hub re-announces with the
new IP + cache-flush records); PCs that added the printer BY IP do
not - until now nothing explained that or remembered the old IP.

### 1. SHARE IP LOCK (the static-IP answer)

`share_ip_lock` (config key + Console > LAN Sharing > Share IP
lock): set a static IP on this PC (Windows: Settings > Network >
Ethernet/Wi-Fi > IP assignment > Manual; or reserve the IP in the
router - a DHCP reservation), then pin it here. Every share URL
advertises exactly that IP. Validation: IPv4 literal only (or
empty = auto). While the locked IP is not on any adapter right now
(cable out, PC moved networks), the hub falls back to the
auto-detected IP and says so (`lock_active: false` + a readable
lock_note in /health + the card) instead of advertising a dead
address - and the lock re-activates by itself when the IP is back.

### 2. LAST-IP DIAGNOSIS - "try last IP"

The hub persists the LAN IP it served on: `share_last_ip` plus a
last-8 `share_ip_history` ring (same 0600 + atomic write as every
config.json update). At every boot (`share_ip_boot_check`):

- **IP unchanged since the last run** - "every saved Send/IPP link
  on other PCs still works";
- **IP CHANGED `<old> -> <new>`** - "saved links pointing at <old>
  stopped working. Fix it: re-copy the share URLs (Console > LAN
  Sharing > Share IP lock), re-add the printer at the new URL,
  keep it added by the mDNS name <hostname>.local (follows IP
  changes by itself), or set a static IP / DHCP reservation and
  pin it as the Share IP lock";
- **back on a PREVIOUS address** - "saved links pointing at it
  work again without any change";
- **locked IP missing** - the hub serves on the auto IP and says
  when the lock re-activates.

The bind itself never depends on the remembered IP - the
per-interface listeners already serve every current address; the
diagnosis is the explanation + memory half. The verdict survives
the run in `/health share_ip.changed / changed_from / verdict`
even though the memory was already updated for the NEXT boot.

### 3. LIVE WATCH + discovery re-announce

The health refresher (every 3 s) follows the ADVERTISED IP at
runtime: a DHCP renew or a network move mid-run is logged
(`[SHARE-IP] share IP changed live: old -> new`), persisted, and
the mDNS/AirPrint loop is forced to re-announce at the new
address - phones discover the hub there without touching anything.

### 4. The LAN tab card + the retry endpoint

Console > LAN Sharing > **Share IP lock** (v3.5.14 card): current
share IP + URLs, last run served (SAME / CHANGED / FIRST RUN
chips), the mDNS name with Copy, the served-IP history, the
readable verdict, the lock input with Lock/Clear, **Try last IP**
(`POST /share/ip/retry`, token-gated + audited `share.ip_retry`)
and Copy-URLs. The note explains the three fixes (static IP,
mDNS name, moved laptop = use the same network or an extra admin
IP from the Console admin access card).

### 5. Stale-bookmark hint on 421

The 421 Misdirected Request answer (foreign Host header) now
carries a `hint` naming the mDNS name and the re-copy path - the
most common way a stale link surfaces.

### Version data in ALL files (the full bump surface)

VERSION.txt - manifest.json (version + update_url) - popup.html
(comment + ver span) - api.js _apVerFallback - i18n.js (header +
en + bn brandLine) - options.html bar - setup.nsi (7 spots incl.
VIProductVersion 3.5.14.0) - deb control - hub advprint.py VERSION
+ VERSION_NAME ("v3.5.14 (CRX SIGNATURE VERIFIED + SHARE IP LOCK +
IP-CHANGE RECOVERY ...)") - console.html + embedded CONSOLE_HTML
boot fallbacks x3 + hub stat card - CHANGELOG.md - README.md -
START-HERE.txt - docs/API.md - docs/RELEASE-NOTES-v3.5.14.md
(this file).

### Kept from v3.5.13 (untouched)

- the HISTORY VIEW LOCK: /jobs/<id>/file?view=1 stays a locked HTML
  viewer (window.print overridden, Ctrl+P / Cmd+P intercepted,
  ?raw=1 embed, Reprint stays the one deliberate way to reprint);
- the History tab Refresh button;
- the v3.5.12 rate-limit control + automatic extension updates ON
  by default; the v3.5.11 security hardening; the v3.5.10 one-
  power-switch model; the v3.5.8 REAL WINDOW BUTTONS + BRAND + TAB
  MEMORY console; the v3.5.7 SILENT WINDOWS guarantee (CREATE_NO_
  WINDOW everywhere); the v3.5.6 LAN ADMIN CONSOLE (ui_admin_mode
  + admin_ips); the v3.5.9 SCANNER-PROOF DEB staging.

### Tests

- NEW tests/test_v3514.py locks the version coherence, the three
  config keys, the diagnosis/watch/retry engine, the /health
  payload, the /share/ip/retry route, the 421 hint, the LAN card
  and the docs;
- tests/test_v3513.py de-pinned (dynamic version + dynamic
  START-HERE title, release-notes file pinned to v3.5.13 as
  immutable history) - same pattern as test_v3511/test_v3512;
- NEW scripts/smoke_v3514.py boots the real hub and verifies the
  /health share_ip object, the retry endpoint, the config lock
  round-trip, the LAN card UI and the carried v3.5.13 features.
'''


def die(msg):
    sys.exit("bump_3514: " + msg)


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
        print("  %-28s OK" % rel)
    else:
        print("  %-28s already OK" % rel)


def main():
    # ---- 1. simple pair-patches ----
    for rel, pairs in CHANGES:
        if pairs is None:
            continue
        patch(rel, pairs)

    # setup.nsi: report the count so the 7-spot promise is checked
    nsi = io.open(os.path.join(ROOT, "installer/setup.nsi"),
                  encoding="utf-8").read()
    if "3.5.13" in nsi or nsi.count("3.5.14") < 7:
        die("setup.nsi bump incomplete (%d new-version spots)"
            % nsi.count("3.5.14"))

    # ---- 2. VERSION.txt ----
    io.open(os.path.join(ROOT, "VERSION.txt"), "w",
            encoding="utf-8", newline="").write(VERSION_TXT)
    print("  %-28s OK" % "VERSION.txt")

    # ---- 3. CHANGELOG.md ----
    p = os.path.join(ROOT, "CHANGELOG.md")
    text = io.open(p, encoding="utf-8").read()
    if "## v3.5.14" not in text:
        i = text.index(CHANGELOG_ANCHOR)
        text = text[:i] + CHANGELOG_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "CHANGELOG.md")

    # ---- 4. README.md ----
    p = os.path.join(ROOT, "README.md")
    text = io.open(p, encoding="utf-8").read()
    if "What's new in v3.5.14" not in text:
        i = text.index(README_ANCHOR)
        text = text[:i] + README_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "README.md")

    # ---- 5. START-HERE.txt ----
    p = os.path.join(ROOT, "START-HERE.txt")
    text = io.open(p, encoding="utf-8").read()
    if "QUICK NOTE ON v3.5.14" not in text:
        if text.count(START_TITLE_OLD) != 1:
            die("START-HERE title anchor missing")
        text = text.replace(START_TITLE_OLD, START_TITLE_NEW)
        i = text.index(START_ANCHOR)
        text = text[:i] + START_SECTION + text[i:]
        io.open(p, "w", encoding="utf-8", newline="").write(text)
    print("  %-28s OK" % "START-HERE.txt")

    # ---- 6. new release notes ----
    p = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.14.md")
    if not os.path.exists(p):
        io.open(p, "w", encoding="utf-8", newline="").write(RELEASE_NOTES)
    print("  %-28s OK" % "docs/RELEASE-NOTES-v3.5.14.md")

    # ---- 7. re-embed the bumped console into BOTH hub twins ----
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    print("bump_3514 OK")


if __name__ == "__main__":
    main()
