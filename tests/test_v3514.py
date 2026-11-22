r"""v3.5.14 - SHARE IP LOCK + IP-CHANGE RECOVERY

The owner asked for the extra feature + UI on top of the v3.5.13
history-lock release:

  "share ip lock when comput open some time it ip change how solve
   this can static ip hub repen try last ip to diagian ip previous
   ip same if failed it tray own then when laptop printer connect a
   network when it goes other network it ip problem and change this
   time share connect ip ipp or share from other not work how also
   solve"

DHCP can hand the hub PC a NEW IP at every boot; the hub itself
rebinds fine (v3.3.0 per-interface listeners), but the OTHER PCs'
saved Send links / ipp:// printers still point at the old address.
v3.5.14 adds:

  1. SHARE IP LOCK      (share_ip_lock config: pin the static IP)
  2. LAST-IP DIAGNOSIS  (share_last_ip + share_ip_history ring;
                         boot "try last IP" verdict, survives the run)
  3. LIVE WATCH         (3 s refresher notices + re-announces mDNS)
  4. POST /share/ip/retry + the LAN tab "Share IP lock" card
  5. the 421 hint naming the mDNS name + re-copy path

This file locks the features AND the full version bump surface.
"""
import io
import json
import os
import re
import filecmp

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"\d+\.\d+\.\d+", open(os.path.join(ROOT, "VERSION.txt"),
                                     encoding="utf-8").read()).group(0)
EXT = os.path.join(ROOT, "extension")

ADV_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]
CONSOLE_PATHS = [
    os.path.join(ROOT, "tool", "unix", "hub", "console.html"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "console.html"),
]

sys_path = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_path not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_path)
import advprint  # noqa: E402


def adv():
    return io.open(ADV_PATHS[0], encoding="utf-8").read()


def console():
    return io.open(CONSOLE_PATHS[0], encoding="utf-8").read()


# ---------------- version coherence 3.5.14 ------------------------------

def test_v3514_hub_version():
    assert advprint.VERSION == V
    # the older release tests (v351-v355) pin the source shape
    # 'VERSION_NAME = ("v<version> (CRX SIGNATURE VERIFIED' - keep it
    assert advprint.VERSION_NAME.startswith("v%s (CRX SIGNATURE VERIFIED" % V)
    # the NEW v3.5.14 features are named in the release string
    assert "SHARE IP LOCK" in advprint.VERSION_NAME
    assert "IP-CHANGE RECOVERY" in advprint.VERSION_NAME
    assert "try last IP" in advprint.VERSION_NAME
    assert "share_ip_lock" in advprint.VERSION_NAME
    assert "share_last_ip" in advprint.VERSION_NAME
    assert "/share/ip/retry" in advprint.VERSION_NAME
    assert "mDNS" in advprint.VERSION_NAME
    # carried guarantees stay in the release string
    assert "HISTORY VIEW LOCK" in advprint.VERSION_NAME
    assert "HISTORY REFRESH" in advprint.VERSION_NAME
    assert "?raw=1" in advprint.VERSION_NAME
    assert "view is locked" in advprint.VERSION_NAME
    assert "Reprint button in the History tab" in advprint.VERSION_NAME
    assert "PAGE-TRIGGERED SILENT PRINT RATE LIMIT" in advprint.VERSION_NAME
    assert "hookPrintAllow(tabId)" in advprint.VERSION_NAME
    assert "AUTOMATIC EXTENSION UPDATES" in advprint.VERSION_NAME
    assert "update_url" in advprint.VERSION_NAME
    assert "extension/updates.xml" in advprint.VERSION_NAME
    assert "SECURITY HARDENING" in advprint.VERSION_NAME
    assert "ONE POWER SWITCH" in advprint.VERSION_NAME
    assert "POPUP + CONSOLE + OPTIONS" in advprint.VERSION_NAME
    assert "UNBREAKABLE DEB BUILD" in advprint.VERSION_NAME
    assert "REAL WINDOW BUTTONS" in advprint.VERSION_NAME
    assert "LAN ADMIN CONSOLE" in advprint.VERSION_NAME
    assert "SILENT WINDOWS" in advprint.VERSION_NAME
    assert "CREATE_NO_WINDOW" in advprint.VERSION_NAME
    assert "ipp://" in advprint.VERSION_NAME


def test_v3514_full_bump_surface():
    # manifest (update_url from v3.5.12 stays)
    m = json.load(io.open(os.path.join(EXT, "manifest.json"),
                          encoding="utf-8"))
    assert m["version"] == V
    assert m.get("update_url", "").endswith("/extension/updates.xml")
    # popup: comment + ver span
    ph = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert "AdvPrint Pro v%s" % V in ph
    assert '<span class="ver" id="ver">v%s</span>' % V in ph
    # api.js fallback
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert '_apVerFallback = "%s"' % V in api
    # i18n: header + en + bn brand lines
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert "AdvPrint Pro v%s" % V in i18n
    assert "Version %s - AdvPrint Pro" % V in i18n
    assert ("সংস্করণ %s - AdvPrint Pro" % V) in i18n
    # options bar
    oh = io.open(os.path.join(EXT, "options.html"), encoding="utf-8").read()
    assert ("· v%s" % V) in oh
    # setup.nsi: the 7 bump spots
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.13" not in nsi
    assert 'OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V in nsi
    assert 'VIProductVersion "%s.0"' % V in nsi
    assert 'VIAddVersionKey FileVersion "%s.0"' % V in nsi
    assert 'VIAddVersionKey ProductVersion "%s.0"' % V in nsi
    assert '"DisplayVersion" "%s"' % V in nsi
    assert "AdvPrint-Pro-Setup-%s.exe /S" % V in nsi
    assert "AdvPrint-Pro-Setup-%s.exe (the file may be damaged" % V in nsi
    # deb control (the spot test_v3511/3512 caught in every bump)
    control = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                   "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in control
    assert "3.5.13" not in control
    # VERSION.txt
    vt = io.open(os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    # console twins byte-identical, fallbacks + stat card
    assert filecmp.cmp(CONSOLE_PATHS[0], CONSOLE_PATHS[1], shallow=False)
    c = console()
    assert c.count('BOOT.version || "%s"' % V) == 3
    assert '<div class="v">v%s</div>' % V in c
    # advprint twins byte-identical, VERSION everywhere
    assert filecmp.cmp(ADV_PATHS[0], ADV_PATHS[1], shallow=False)
    a = adv()
    assert 'VERSION = "%s"' % V in a
    assert a.count('BOOT.version || "%s"' % V) == 3
    assert '<div class="v">v%s</div>' % V in a


# ---------------- config keys + validation ------------------------------

def test_v3514_share_ip_config_keys():
    assert "share_ip_lock" in advprint.CONFIG_KEYS
    assert "share_last_ip" in advprint.CONFIG_KEYS
    assert "share_ip_history" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES["share_ip_lock"] is str
    assert advprint.CONFIG_TYPES["share_last_ip"] is str
    assert advprint.CONFIG_TYPES["share_ip_history"] is list
    assert advprint.CFG["share_ip_lock"] == ""
    assert advprint.CFG["share_last_ip"] == ""
    assert advprint.CFG["share_ip_history"] == []
    # every persisted config write includes the new keys
    a = adv()
    assert 'disk = {k: CFG[k] for k in CONFIG_KEYS}' in a
    # POST /config validation: IPv4-only lock, ring capped at 8
    assert 'if key == "share_ip_lock":' in a
    assert 'ipaddress.ip_address(_s)' in a
    assert 'share_ip_lock must be an IPv4' in a
    assert 'if key == "share_last_ip":' in a
    assert 'if key == "share_ip_history":' in a
    assert '_hist[:8]' in a


# ---------------- the engine (source shape) -----------------------------

def test_v3514_engine_source_shape():
    a = adv()
    for fn in ("def share_ip():", "def _share_ip_persist():",
               "def share_ip_state():", "def share_ip_boot_check():",
               "def share_ip_watch():", "def share_ip_retry():"):
        assert fn in a, fn
    # the lock wins when present, falls back when absent
    assert "if lock in list_lan_ips():" in a
    # the boot diagnosis is wired in cmd_serve
    assert "share_ip_boot_check()" in a
    assert "# v3.5.14 SHARE IP BOOT DIAGNOSIS" in a
    # the live watcher rides the health refresher loop
    assert "share_ip_watch()" in a
    assert "# v3.5.14: follow the ADVERTISED share IP at runtime" in a
    # the diagnosis logs the four verdicts
    assert "[SHARE-IP] locked IP" in a
    assert "[SHARE-IP] first diagnosis" in a
    assert "IP UNCHANGED since the last" in a
    assert "[SHARE-IP] IP CHANGED since the last run" in a
    assert "PREVIOUS address of this hub" in a
    assert "[SHARE-IP] share IP changed live" in a
    # the verdict survives the run (boot_changed_from record)
    assert '"boot_changed_from"' in a
    # the mDNS re-announce is forced on change
    assert '_mdns_state["announced"] = False' in a


# ---------------- endpoints + health payload ----------------------------

def test_v3514_routes_and_health():
    a = adv()
    assert 'if route == "/share/ip/retry":' in a
    assert 'db_audit("share.ip_retry"' in a
    assert '"share_ip": share_ip_state()' in a
    # the 421 hint names the mDNS name + the re-copy path
    assert '"hint": "if the hub IP changed after a reboot, re-copy"' in a
    assert "_mdns_host_target()})" in a


def test_v3514_console_card():
    c = console()
    # the card exists with its controls
    assert 'id="shareIpCard"' in c
    assert "Share IP lock &#8212; survive IP changes" in c
    assert 'id="sipMode"' in c
    assert 'id="sipCurrent"' in c
    assert 'id="sipLastChip"' in c
    assert 'id="sipMdns"' in c
    assert 'id="sipHist"' in c
    assert 'id="sipDiagChip"' in c
    assert 'id="sipVerdict"' in c
    assert 'id="sipLockInput"' in c
    assert 'id="sipLockSave"' in c
    assert 'id="sipLockClear"' in c
    assert 'id="sipRetry"' in c
    assert ">Try last IP</button>" in c
    # the renderer + its call
    assert "function renderShareIp(){" in c
    assert "renderShareIp();   /* v3.5.14: the Share IP lock card */" in c
    # the retry call + the config lock save
    assert 'api("/share/ip/retry"' in c
    assert "share_ip_lock: v" in c
    assert "share_ip_lock: \"\"" in c
    # the how-to note names the three fixes
    assert "static IP / DHCP reservation" in c
    assert "mDNS name" in c
    assert "extra admin IP" in c
    # carried v3.5.13 History features untouched
    assert 'id="histRefresh"' in c
    assert 'title="LOCKED preview - view only, never prints (v3.5.13)"' in c


def test_v3514_engine_behavior():
    """Exercise the REAL engine functions (offline-safe)."""
    cur = advprint.share_ip()
    assert cur, "share_ip() must answer (loopback fallback ok offline)"
    st = advprint.share_ip_state()
    for k in ("lock", "lock_active", "lock_note", "current", "ips",
              "last_ip", "last_run_same", "changed", "changed_from",
              "verdict", "history", "mdns_name", "port", "urls"):
        assert k in st, k
    assert st["current"] == cur
    assert st["mdns_name"].endswith(".local")
    assert st["urls"]["ipp"].startswith("ipp://")
    # lock present -> wins; lock absent -> fallback + note
    old_lock = advprint.CFG["share_ip_lock"]
    try:
        advprint.CFG["share_ip_lock"] = cur
        st2 = advprint.share_ip_state()
        assert st2["lock_active"] is True and st2["current"] == cur
        advprint.CFG["share_ip_lock"] = "203.0.113.99"  # TEST-NET-3
        st3 = advprint.share_ip_state()
        assert st3["lock_active"] is False and st3["current"] == cur
        assert "NOT on any adapter" in st3["lock_note"]
    finally:
        advprint.CFG["share_ip_lock"] = old_lock
    # boot diagnosis: first run / unchanged / changed verdicts
    old_last = advprint.CFG["share_last_ip"]
    old_hist = advprint.CFG["share_ip_history"]
    try:
        advprint.CFG["share_last_ip"] = ""
        advprint.CFG["share_ip_history"] = []
        advprint.share_ip_boot_check()
        assert advprint.CFG["share_last_ip"] == cur
        assert cur in advprint.CFG["share_ip_history"]
        advprint.share_ip_boot_check()          # unchanged
        st = advprint.share_ip_state()
        assert st["last_run_same"] is True and not st["changed"]
        assert "IP unchanged" in st["verdict"]
        advprint.CFG["share_last_ip"] = "10.99.99.99"
        advprint.share_ip_boot_check()          # changed
        st = advprint.share_ip_state()
        assert st["changed"] is True and st["changed_from"] == "10.99.99.99"
        assert "IP CHANGED" in st["verdict"]
        # the verdict SURVIVES the persisted memory update
        assert advprint.CFG["share_last_ip"] == cur
        assert advprint.share_ip_state()["changed"] is True
    finally:
        advprint.CFG["share_last_ip"] = old_last
        advprint.CFG["share_ip_history"] = old_hist
    # retry returns a fresh state
    st = advprint.share_ip_retry()
    assert st["current"] == advprint.share_ip()


# ---------------- docs ---------------------------------------------------

def test_v3514_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    assert "## v3.5.14 - SHARE IP LOCK + IP-CHANGE RECOVERY" in ch
    assert "share_ip_lock" in ch
    assert "Try last IP" in ch
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert ("What's new in v3.5.14 (share IP lock + IP-change recovery)"
            in rd)
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert ("AdvPrint Pro (Advanced Printer) v%s - START HERE" % V) in st
    assert "QUICK NOTE ON v3.5.14" in st
    assert "QUICK NOTE ON v3.5.13" in st    # the v3.5.13 note stays
    rn = os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.14.md")
    assert os.path.exists(rn), "docs/RELEASE-NOTES-v3.5.14.md missing"
    body = io.open(rn, encoding="utf-8").read()
    assert "SHARE IP LOCK" in body and "try last IP" in body
    assert "share_ip_lock" in body and "share_ip_history" in body
    # carried-guarantee strings the older release-doc tests require
    assert "security hardening" in body.lower()
    assert "audit" in body.lower()
    assert "held_reason" in body
    assert "_read_visible" in body
    assert "SCANNER-PROOF" in body
    assert "REAL WINDOW BUTTONS" in body
    assert "SILENT WINDOWS" in body
    apidoc = io.open(os.path.join(ROOT, "docs", "API.md"),
                     encoding="utf-8").read()
    assert "`POST /share/ip/retry`" in apidoc
    assert "share_ip_lock" in apidoc
    assert "`share_ip`" in apidoc
    # the carried v3.5.13 docs stay untouched (immutable history)
    ch13 = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.13.md"),
                   encoding="utf-8").read()
    assert "HISTORY VIEW LOCK" in ch13
    # the smoke for THIS release exists (follows-current-release)
    assert os.path.exists(os.path.join(ROOT, "scripts",
                          "smoke_v%s.py" % V.replace(".", "")))


def test_v3514_carried_features():
    """v3.5.14 must NOT regress any v3.5.13/v3.5.12 feature."""
    a = adv()
    # v3.5.13 view lock stays
    assert "_send_view_lock_html" in a
    assert "window.print=function(){say();}" in a
    assert 'q.get("raw")' in a
    # v3.5.12 rate limit + updater stay
    assert "hookPrintRateMax" in a
    assert "hookPrintWindowSec" in a
    assert "autoUpdate" in a
    assert "extension/updates.xml" in a
    # v3.5.11 hardening stays
    assert "bad chunk size header" in a
    assert "0o600" in a
    # v3.5.10 power switch lives in the EXTENSION service worker
    bg = io.open(os.path.join(EXT, "background.js"),
                 encoding="utf-8").read()
    assert "_extPrefPushPending" in bg
    assert "pushExtPrefsToHub" in bg
