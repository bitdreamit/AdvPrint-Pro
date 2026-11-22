#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - HUB PATCH (both advprint.py twins)
#
# Owner ask: "update extra feture and ui add this share ip lock
#   when comput open some time it ip change how solve this can
#   static ip hub repen try last ip to diagian ip previous ip same
#   if failed it tray own then when laptop printer connect a
#   network when it goes other network it ip problem and change
#   this time share connect ip ipp or share from other not work
#   how also solve"
#
# SHARE IP LOCK + IP-CHANGE RECOVERY (the extra feature + UI):
#   1. SHARE IP LOCK (share_ip_lock config): the owner pins the
#      static IP of this PC - every share URL (LAN, Send, invite,
#      IPP, QRs) advertises THAT IP. If the locked IP is not on any
#      adapter right now, the hub falls back to the auto IP and
#      says so in /health + the LAN tab instead of advertising a
#      dead address.
#   2. LAST-IP DIAGNOSIS ("try last IP"): the hub persists the LAN
#      IP it served on (share_last_ip + the last-8 ring
#      share_ip_history). Every boot compares: SAME -> "IP unchanged
#      since the last run - saved links keep working"; CHANGED ->
#      "IP CHANGED <old> -> <new>" with the concrete fix (re-copy
#      URLs, re-add the printer, static IP / DHCP reservation, or
#      keep the printer added by the mDNS name, which follows IP
#      changes by itself). The bind never depends on the old IP -
#      bind_listener_sockets already serves EVERY current address;
#      this is the explanation + memory half of the problem.
#   3. LIVE WATCH: the health refresher (every 3 s) notices a
#      runtime IP change (DHCP renew, laptop moved networks), logs
#      it, persists it and forces the mDNS/AirPrint re-announce so
#      phones discover the hub at the NEW address.
#   4. POST /share/ip/retry: the LAN tab "Try last IP" button -
#      re-runs the diagnosis NOW + re-announces discovery
#      (token-gated + audited like every config action).
#   5. The 421 foreign-Host answer gains a readable hint naming the
#      mDNS name and the re-copy path (the stale-bookmark case).
#
# The script patches tool/unix/hub/advprint.py, then writes the
# result byte-identically to tool/windows/portable/hub/advprint.py
# (the build gate hard-fails on drifted twins).
# ============================================================
import ast
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")

NEW_VERSION = "3.5.14"

# ---- the new VERSION_NAME lead (keeps the full v3.5.13 tail) ----
OLD_VN_ANCHOR = 'VERSION_NAME = ("v3.5.13 (CRX SIGNATURE VERIFIED'
NEW_LEAD = (
    'VERSION_NAME = ("v3.5.14 (CRX SIGNATURE VERIFIED + SHARE IP LOCK '
    '+ IP-CHANGE RECOVERY - the owner asked \\"share ip lock when '
    'comput open some time it ip change how solve this can static ip '
    'hub repen try last ip to diagian ip previous ip same if failed '
    'it tray own ... when laptop printer connect a network when it '
    'goes other network it ip problem and change this time share '
    'connect ip ipp or share from other not work how also solve\\" - '
    'DHCP can hand this PC a NEW IP after every reboot, and then '
    'every saved Send link, invite and ipp:// printer URL on the '
    'OTHER PCs silently stops working. NEW IN v3.5.14 - (1) SHARE IP '
    'LOCK: pin this PC\'s static IP (Console > LAN Sharing > Share '
    'IP lock) and every share URL advertises exactly that IP; when '
    'the locked IP is not on any adapter right now the hub falls '
    'back to the auto IP and SAYS SO in /health + the LAN card '
    'instead of advertising a dead address. (2) LAST-IP DIAGNOSIS '
    '(\\"try last IP\\"): the hub remembers the LAN IP it served on '
    '(share_last_ip + a last-8 ring in config.json); every boot '
    'compares and says the readable verdict - IP UNCHANGED (saved '
    'links keep working) or IP CHANGED <old> -> <new> with the '
    'concrete fix: re-copy the URLs, re-add the printer, keep it '
    'added by the mDNS name <host>.local which follows IP changes '
    'by itself, or set a static IP / DHCP reservation and pin it as '
    'the lock. The bind never depends on the old IP - the '
    'per-interface listeners already serve EVERY current address. '
    '(3) LIVE WATCH: the health refresher notices a runtime IP '
    'change, logs it, persists it and forces the mDNS/AirPrint '
    're-announce so phones discover the hub at the new address '
    'without touching anything. (4) LAN TAB CARD \\"Share IP lock\\": '
    'current + last + history IPs, LOCKED/AUTO/CHANGED chips, lock '
    'input with Lock/Clear, the Try-last-IP button (POST '
    '/share/ip/retry) and Copy-URLs, plus the static-IP how-to. '
    '(5) The 421 foreign-Host answer now names the mDNS name and '
    'the re-copy path. ')

# the old lead from 'NEW IN v3.5.13' is dropped; everything from
# 'KEEPS the v3.5.12' onward is preserved verbatim - find it in the
# current VERSION_NAME and re-attach.
KEEP_FROM = 'KEEPS the v3.5.12 PAGE-TRIGGERED SILENT PRINT RATE LIMIT'


def patch(text):
    """Apply every v3.5.14 edit; raises when an anchor is missing."""
    n0 = text

    # ---- 1. VERSION + VERSION_NAME ----
    text = replace1(
        text,
        'VERSION = "3.5.13"',
        'VERSION = "3.5.14"')
    i = text.find(OLD_VN_ANCHOR)
    if i < 0:
        fail("VERSION_NAME anchor not found")
    k = text.find(KEEP_FROM, i)
    if k < 0:
        fail("VERSION_NAME KEEP_FROM anchor not found")
    text = text[:i] + NEW_LEAD + text[k:]
    # the r-prefixed? no - VERSION_NAME = ("...") is a plain tuple of
    # one big double-quoted string; keep the exact closing shape
    # (the old text after KEEP_FROM continues inside the same quote).

    # ---- 2. CFG: the three new keys (before history_days) ----
    text = replace1(
        text,
        '    "history_days": 30,               # v3.2.1 Settings tab: keep jobs (days)',
        CFG_KEYS_SNIPPET + '\n    "history_days": 30,               # v3.2.1 Settings tab: keep jobs (days)')

    # ---- 3. CONFIG_KEYS ----
    text = replace1(
        text,
        '               "ui_admin_mode",       # v3.5.6 CONSOLE ADMIN ACCESS\n'
        '               "admin_ips")           # v3.5.6 EXTRA CONSOLE ADMINS',
        '               "ui_admin_mode",       # v3.5.6 CONSOLE ADMIN ACCESS\n'
        '               "admin_ips",           # v3.5.6 EXTRA CONSOLE ADMINS\n'
        '               "share_ip_lock",       # v3.5.14 SHARE IP LOCK (static IP)\n'
        '               "share_last_ip",       # v3.5.14 last served LAN IP\n'
        '               "share_ip_history")    # v3.5.14 last 8 served LAN IPs')

    # ---- 4. CONFIG_TYPES ----
    text = replace1(
        text,
        '                "ui_admin_mode": str,  # v3.5.6 self|lan|any (LAN tab)\n'
        '                "admin_ips": list}     # v3.5.6 extra console admins',
        '                "ui_admin_mode": str,  # v3.5.6 self|lan|any (LAN tab)\n'
        '                "admin_ips": list,     # v3.5.6 extra console admins\n'
        '                "share_ip_lock": str,  # v3.5.14 SHARE IP LOCK (static IP)\n'
        '                "share_last_ip": str,  # v3.5.14 last served LAN IP\n'
        '                "share_ip_history": list}  # v3.5.14 served-IP ring')

    # ---- 5. POST /config validation (before the port check) ----
    text = replace1(
        text,
        '                if key == "port":\n'
        '                    # v3.4.7 CONFIGURABLE HUB PORT - validate BEFORE it',
        CONFIG_VALIDATE_SNIPPET +
        '                if key == "port":\n'
        '                    # v3.4.7 CONFIGURABLE HUB PORT - validate BEFORE it')

    # ---- 6. the share-IP engine (before the v2.8.2 rebind block) ----
    text = replace1(
        text,
        '# ------------------------------------------------------------\n'
        '# v2.8.2 LIVE LAN REBIND - fixes "toggled LAN sharing ON but',
        SHARE_ENGINE_SNIPPET +
        '# ------------------------------------------------------------\n'
        '# v2.8.2 LIVE LAN REBIND - fixes "toggled LAN sharing ON but')

    # ---- 7. /health payload ----
    text = replace1(
        text,
        '        "lan_bind_addrs": list(_LAN_BINDS),\n'
        '        "lan_bind_ip": (_LAN_BINDS[0] if _LAN_BINDS else None),',
        '        "lan_bind_addrs": list(_LAN_BINDS),\n'
        '        "lan_bind_ip": (_LAN_BINDS[0] if _LAN_BINDS else None),\n'
        '        # v3.5.14 SHARE IP LOCK + IP-CHANGE RECOVERY - the LAN\n'
        '        # tab card + the boot diagnosis render from this object\n'
        '        "share_ip": share_ip_state(),')

    # ---- 8. POST /share/ip/retry route (before /ip-printer/test) ----
    text = replace1(
        text,
        '        # POST /ip-printer/test - v2.9: check the upstream IP printer',
        SHARE_ROUTE_SNIPPET +
        '        # POST /ip-printer/test - v2.9: check the upstream IP printer')

    # ---- 9. _host_error hint ----
    text = replace1(
        text,
        '        return self._send(421, {\n'
        '            "ok": False,\n'
        '            "error": "this is the AdvPrint Pro hub - reach it on"\n'
        '                     " 127.0.0.1, the PC\'s hostname or its LAN IP"\n'
        '                     " (Host header \'%s\' is not allowed)" % host})',
        '        return self._send(421, {\n'
        '            "ok": False,\n'
        '            "error": "this is the AdvPrint Pro hub - reach it on"\n'
        '                     " 127.0.0.1, the PC\'s hostname or its LAN IP"\n'
        '                     " (Host header \'%s\' is not allowed)" % host,\n'
        '            # v3.5.14: a saved link with a STALE IP (the PC\n'
        '            # rebooted on a new DHCP lease) is the most common\n'
        '            # way a share client ends up misdirected - name the\n'
        '            # address class that never breaks + the re-copy path.\n'
        '            "hint": "if the hub IP changed after a reboot, re-copy"\n'
        '                    " the share URLs from the hub PC (Console > LAN"\n'
        '                    " Sharing > Share IP lock) or use the mDNS name"\n'
        '                    " \'%s\' which follows IP changes by itself"\n'
        '                    % _mdns_host_target()})')

    # ---- 10. boot wiring (before _start_tray) ----
    text = replace1(
        text,
        '    _start_tray(httpd)\n',
        BOOT_WIRE_SNIPPET + '    _start_tray(httpd)\n')

    # ---- 11. health refresher wiring (before the RAW comment) ----
    text = replace1(
        text,
        '            # v2.9.0: same for the RAW JetDirect printer port (9100).',
        WATCH_WIRE_SNIPPET +
        '            # v2.9.0: same for the RAW JetDirect printer port (9100).')

    if text == n0:
        fail("nothing changed")
    return text


def replace1(text, old, new):
    """Exactly-one-occurrence replace; hard-fail otherwise."""
    c = text.count(old)
    if c != 1:
        fail("anchor %d times (want 1): %.90s" % (c, old))
    return text.replace(old, new, 1)


def fail(msg):
    sys.exit("PATCH FAIL: %s" % msg)


CFG_KEYS_SNIPPET = '''    # ---- v3.5.14 SHARE IP LOCK + IP-CHANGE RECOVERY ----
    "share_ip_lock": "",              # pin the LAN IP every share URL
                                      #  advertises (the STATIC IP the
                                      #  owner set on this PC / the
                                      #  router DHCP reservation).
                                      #  Empty = auto (follow the
                                      #  default route). When the
                                      #  locked IP is missing the hub
                                      #  falls back to the auto IP and
                                      #  says so in /health + LAN tab.
    "share_last_ip": "",              # the LAN IP this hub SERVED on
                                      #  the last run (persisted). The
                                      #  boot diagnosis compares it
                                      #  with the current IP: same =
                                      #  "IP unchanged - saved links
                                      #  keep working", different =
                                      #  "IP CHANGED old -> new" with
                                      #  the concrete fix. Written
                                      #  back at boot + on every
                                      #  live change.
    "share_ip_history": [],           # the last 8 LAN IPs this hub
                                      #  served (newest first) - the
                                      #  LAN tab lists them and the
                                      #  diagnosis recognises "the IP
                                      #  is BACK on a previous
                                      #  address" (old saved links
                                      #  work again by themselves).
'''

CONFIG_VALIDATE_SNIPPET = '''                if key == "share_ip_lock":
                    # v3.5.14 SHARE IP LOCK - only a valid IPv4 literal
                    # (or empty = auto) may pin the share IP. A hostname
                    # or garbage would advertise a dead share URL.
                    _s = str(val or "").strip()
                    if _s:
                        try:
                            _a = ipaddress.ip_address(_s)
                            if _a.version != 4:
                                raise ValueError("not IPv4")
                        except ValueError:
                            return self._send(400, {
                                "ok": False,
                                "error": "share_ip_lock must be an IPv4"
                                         " address like 192.168.1.200"
                                         " (this PC's static IP) - empty"
                                         " clears the lock"})
                        val = _s
                    else:
                        val = ""
                if key == "share_last_ip":
                    # v3.5.14 - the hub owns this key (the boot
                    # diagnosis persists it); a stale/foreign value
                    # must not corrupt the diagnosis.
                    _s = str(val or "").strip()
                    val = _s if re.fullmatch(
                        r"\\d{1,3}(\\.\\d{1,3}){3}", _s) else ""
                if key == "share_ip_history":
                    # v3.5.14 - keep the ring small and IPv4-only.
                    _hist = []
                    for _x in (val if isinstance(val, list) else []):
                        _s = str(_x).strip()
                        if re.fullmatch(r"\\d{1,3}(\\.\\d{1,3}){3}", _s) \\
                                and _s not in _hist:
                            _hist.append(_s)
                    val = _hist[:8]
'''

SHARE_ENGINE_SNIPPET = '''# ------------------------------------------------------------
# v3.5.14 SHARE IP LOCK + IP-CHANGE RECOVERY.
# The owner's report: "share ip lock when comput open some time it
# ip change how solve this can static ip hub repen try last ip to
# diagian ip previous ip same if failed it tray own ... when laptop
# printer connect a network when it goes other network it ip
# problem and change this time share connect ip ipp or share from
# other not work how also solve". Four answers, automatic wherever
# possible:
#
#   1. SHARE IP LOCK (share_ip_lock): the owner sets a STATIC IP on
#      this PC (or a DHCP reservation in the router) and pins it -
#      every share URL then advertises THAT IP. If the locked IP is
#      not on any adapter right now (cable out, PC moved), the hub
#      falls back to the auto-detected LAN IP and SAYS SO (/health
#      share_ip + the LAN tab card) instead of advertising a dead
#      address.
#
#   2. LAST-IP DIAGNOSIS ("try last IP"): the hub persists the LAN
#      IP it served on (share_last_ip + the last-8 ring
#      share_ip_history). Every boot compares: SAME -> "IP unchanged
#      since the last run - saved links keep working"; CHANGED ->
#      "IP CHANGED <old> -> <new>" with the concrete fix (re-copy
#      URLs, re-add the printer, static IP / DHCP reservation, or
#      keep the printer added by the mDNS name, which follows IP
#      changes by itself); "back on a previous address" is
#      recognised too (old saved links work again). The bind itself
#      never depends on the old IP - bind_listener_sockets already
#      serves EVERY current address (v3.3.0); the diagnosis is the
#      explanation + memory half of the IP-change problem.
#
#   3. LIVE WATCH: the health refresher (every 3 s) notices when the
#      advertised IP changes at runtime (DHCP renew, laptop moved
#      networks) - logs it, updates the ring, persists, and forces
#      the mDNS/AirPrint re-announce so phones discover the hub at
#      the NEW address without touching anything.
#
#   4. POST /share/ip/retry: the LAN tab "Try last IP" button -
#      re-runs the diagnosis NOW + re-announces discovery.
# ------------------------------------------------------------
_SHARE_IP_WATCH = {"ip": None}


def share_ip():
    """The LAN IP every share URL should advertise right now.
    The locked IP wins WHEN it is really on this PC; everything
    else falls back to the auto-detected LAN address."""
    lock = str(CFG.get("share_ip_lock") or "").strip()
    if lock:
        try:
            if lock in list_lan_ips():
                return lock
        except Exception:
            pass
        # locked IP absent -> fall back; /health + the LAN tab card
        # explain it (lock_active False)
    return lan_ip()


def _share_ip_persist():
    """Persist share_last_ip + share_ip_history - only when something
    actually changed (config writes are 0600 + atomic already)."""
    try:
        cur = share_ip()
        if not cur or cur.startswith("127."):
            return
        changed = False
        if CFG.get("share_last_ip") != cur:
            CFG["share_last_ip"] = cur
            changed = True
        hist = [str(x) for x in (CFG.get("share_ip_history") or [])]
        if cur not in hist:
            hist.insert(0, cur)
            CFG["share_ip_history"] = hist[:8]
            changed = True
        if changed:
            write_config_file({k: CFG[k] for k in CONFIG_KEYS})
    except Exception:
        pass


def share_ip_state():
    """Everything the LAN tab card + /health need about the share IP
    (tokenless URLs only - the console builds the tokened ones)."""
    lock = str(CFG.get("share_ip_lock") or "").strip()
    cur = share_ip()
    ips = list_lan_ips()
    last = str(CFG.get("share_last_ip") or "")
    hist = [str(x) for x in (CFG.get("share_ip_history") or [])][:8]
    lock_active = bool(lock) and lock in ips
    port = int(CFG.get("port", 9235))
    base = "http://%s:%d" % (cur, port)
    std = int(CFG.get("ipp_standard_port") or 0)
    return {
        "lock": lock,
        "lock_active": lock_active,
        "lock_note": ("" if not lock else
                      ("locked IP is on this PC - every share URL uses it"
                       if lock_active else
                       "locked IP %s is NOT on any adapter right now - the"
                       " hub advertises the auto IP until it is back" % lock)),
        "current": cur,
        "ips": ips[:8],
        "last_ip": last,
        "last_run_same": (None if not last else last == cur),
        "changed": bool(last and last != cur),
        "changed_from": (last if (last and last != cur) else ""),
        "history": hist,
        "mdns_name": _mdns_host_target(),
        "port": port,
        "urls": {
            "lan": base,
            "ipp_http": "%s/ipp/print" % base,
            "ipp": _ipp_scheme_url("%s/ipp/print" % base),
            "ipp631": ("ipp://%s:631/ipp/print" % cur if std > 0 else ""),
        },
    }


def share_ip_boot_check():
    """BOOT DIAGNOSIS ("try last IP"). Runs once at startup after the
    listeners are up: compares the IP served LAST RUN with the one on
    the wire now, logs the readable verdict and persists the new one.
    If the LAST IP failed (not on any adapter any more) the hub does
    not die on it - the per-interface binds already serve every
    CURRENT address; this explains what happened instead."""
    lock = str(CFG.get("share_ip_lock") or "").strip()
    cur = share_ip()
    last = str(CFG.get("share_last_ip") or "")
    if lock and lock not in list_lan_ips():
        log("[SHARE-IP] locked IP %s is not on any adapter this boot -"
            " serving on the auto IP %s instead (re-set the static IP /"
            " plug the cable and the lock re-activates by itself)"
            % (lock, cur))
    if not last:
        log("[SHARE-IP] first diagnosis: this hub serves shares on %s -"
            " remembering it (the next boot compares against it)" % cur)
    elif last == cur:
        log("[SHARE-IP] last run served %s - IP UNCHANGED since the last"
            " run: every saved Send/IPP link on other PCs still works"
            % cur)
    else:
        log("[SHARE-IP] IP CHANGED since the last run: %s -> %s - saved"
            " links pointing at %s stopped working. Fix it: re-copy the"
            " share URLs (Console > LAN Sharing > Share IP lock),"
            " re-add the printer at the new URL, keep it added by the"
            " mDNS name %s (follows IP changes by itself), or set a"
            " static IP / DHCP reservation and pin it as the Share IP"
            " lock" % (last, cur, last, _mdns_host_target()))
        if cur in [str(x) for x in (CFG.get("share_ip_history") or [])]:
            log("[SHARE-IP] %s is a PREVIOUS address of this hub - saved"
                " links pointing at it work again without any change"
                % cur)
    _share_ip_persist()
    _SHARE_IP_WATCH["ip"] = cur
    try:
        build_health_snapshot()
    except Exception:
        pass


def share_ip_watch():
    """Health-refresher hook (every 3 s): follow the ADVERTISED share
    IP at runtime. A DHCP renew / network move mid-run is logged,
    persisted and re-announced over mDNS so discovery follows."""
    cur = share_ip()
    if not cur or cur.startswith("127."):
        return
    prev = _SHARE_IP_WATCH["ip"]
    if prev is None:
        _SHARE_IP_WATCH["ip"] = cur
        return
    if cur == prev:
        return
    log("[SHARE-IP] share IP changed live: %s -> %s - mDNS re-announces"
        " at the new address; saved IP links need the new URL (Console"
        " > LAN Sharing shows every current address)" % (prev, cur))
    _share_ip_persist()
    _SHARE_IP_WATCH["ip"] = cur
    try:
        _mdns_state["ip"] = None
        _mdns_state["announced"] = False
        _mdns_state["last_announce"] = 0.0
    except Exception:
        pass
    try:
        build_health_snapshot()
    except Exception:
        pass


def share_ip_retry():
    """The LAN tab's "Try last IP" button: re-run the boot diagnosis
    NOW, refresh the persisted memory and re-announce discovery.
    Returns the fresh state for the UI toast."""
    share_ip_boot_check()
    try:
        _mdns_state["ip"] = None
        _mdns_state["announced"] = False
        _mdns_state["last_announce"] = 0.0
    except Exception:
        pass
    try:
        lan_listen_ensure()
    except Exception:
        pass
    try:
        build_health_snapshot()
    except Exception:
        pass
    return share_ip_state()


'''

SHARE_ROUTE_SNIPPET = '''        # POST /share/ip/retry - v3.5.14 SHARE IP LOCK: re-run the
        # last-IP diagnosis NOW (the LAN tab's "Try last IP" button):
        # compares the remembered last-run IP with the current one,
        # refreshes the persisted memory and forces the mDNS
        # re-announce. Token-gated + audited like every config action.
        if route == "/share/ip/retry":
            _sip = share_ip_retry()
            db_audit("share.ip_retry", ip=ip, site=site,
                     details="current=%s last=%s lock=%s"
                             % (_sip.get("current"),
                                _sip.get("last_ip") or "-",
                                _sip.get("lock") or "-"))
            return self._send(200, {"ok": True, "share_ip": _sip})

'''

BOOT_WIRE_SNIPPET = '''    # v3.5.14 SHARE IP BOOT DIAGNOSIS ("try last IP"): compare the IP
    # served last run with the current one and say which one changed -
    # the readable answer to "the PC rebooted and the share IP changed".
    try:
        share_ip_boot_check()
    except Exception:
        pass
'''

WATCH_WIRE_SNIPPET = '''            # v3.5.14: follow the ADVERTISED share IP at runtime (DHCP
            # renew / network move) - log + persist + mDNS re-announce.
            try:
                share_ip_watch()
            except Exception:
                pass
'''


def main():
    src = open(UNIX, encoding="utf-8").read()
    out = patch(src)
    # hard gate: the patched file must still be valid Python
    ast.parse(out)
    with open(UNIX, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(WIN, "w", encoding="utf-8") as fh:
        fh.write(out)
    a = open(UNIX, "rb").read()
    b = open(WIN, "rb").read()
    if a != b:
        sys.exit("PATCH FAIL: twins drifted")
    print("patch_3514_hub: OK - VERSION=%s, both twins %d bytes identical"
          % (NEW_VERSION, len(a)))
    for probe in ("share_ip_lock", "share_last_ip", "share_ip_history",
                  "def share_ip(", "def share_ip_state(",
                  "def share_ip_boot_check(", "def share_ip_watch(",
                  "def share_ip_retry(", "/share/ip/retry",
                  '"share_ip": share_ip_state()', '"hint": "if the hub IP'):
        c = out.count(probe)
        print("  probe %-38s x%d" % (probe, c))
        if c == 0:
            sys.exit("PATCH FAIL: probe missing: %s" % probe)


if __name__ == "__main__":
    main()
