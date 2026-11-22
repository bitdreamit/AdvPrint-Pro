#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - HUB PATCH 2 (both advprint.py twins)
# Refinement: the CHANGED verdict must SURVIVE the memory update.
# share_ip_boot_check() persists share_last_ip = current (that is
# the memory for the NEXT boot), so share_ip_state() computed
# "changed" from the persisted value alone would flip back to
# False immediately after boot. Fix: the runtime record
# _SHARE_IP_WATCH["boot_changed_from"] keeps the verdict for THIS
# run; share_ip_state() reports it and adds a human "verdict"
# string the LAN card renders directly.
# ============================================================
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py")


def replace1(text, old, new):
    c = text.count(old)
    if c != 1:
        sys.exit("PATCH2 FAIL: anchor %d times (want 1): %.90s" % (c, old))
    return text.replace(old, new, 1)


def patch(text):
    # 1. the watch record gains the boot verdict slot
    text = replace1(
        text,
        '_SHARE_IP_WATCH = {"ip": None}',
        '_SHARE_IP_WATCH = {"ip": None, "boot_changed_from": ""}')

    # 2. share_ip_state(): changed/changed_from come from the runtime
    #    verdict record first (survives the persist), then a human
    #    verdict string is added.
    text = replace1(
        text,
        '''        "last_ip": last,
        "last_run_same": (None if not last else last == cur),
        "changed": bool(last and last != cur),
        "changed_from": (last if (last and last != cur) else ""),
        "history": hist,''',
        '''        "last_ip": last,
        "last_run_same": (None if not last else last == cur),
        # the verdict survives THIS run even though the persisted
        # memory (share_last_ip) was already updated for the NEXT boot
        "changed": bool(_SHARE_IP_WATCH.get("boot_changed_from")),
        "changed_from": str(_SHARE_IP_WATCH.get("boot_changed_from") or ""),
        "verdict": verdict,
        "history": hist,''')

    # 3. share_ip_state(): build the verdict text before the return
    text = replace1(
        text,
        '''    lock_active = bool(lock) and lock in ips
    port = int(CFG.get("port", 9235))
    base = "http://%s:%d" % (cur, port)
    std = int(CFG.get("ipp_standard_port") or 0)
    return {''',
        '''    lock_active = bool(lock) and lock in ips
    port = int(CFG.get("port", 9235))
    base = "http://%s:%d" % (cur, port)
    std = int(CFG.get("ipp_standard_port") or 0)
    # v3.5.14: the human verdict for the LAN card - which of the four
    # diagnosis branches applies RIGHT NOW (first run / unchanged /
    # changed / back on a previous address).
    boot_from = str(_SHARE_IP_WATCH.get("boot_changed_from") or "")
    if boot_from:
        verdict = ("IP CHANGED since the last run: %s -> %s - saved links"
                   " pointing at %s stopped working. Fix: re-copy the URLs"
                   " here, re-add the printer, keep it added by the mDNS"
                   " name (follows IP changes by itself), or set a static"
                   " IP / DHCP reservation and pin it as the lock"
                   % (boot_from, cur, boot_from))
    elif not last:
        verdict = ("first run on this network - the hub now remembers %s"
                   " and every next boot compares against it" % cur)
    elif last == cur:
        verdict = ("IP unchanged since the last run (%s) - saved links on"
                   " other PCs still work" % cur)
    else:
        verdict = ("last run served %s - the hub serves on %s now"
                   % (last, cur))
    return {''')

    # 4. boot_check: record the verdict for this run (before persist)
    text = replace1(
        text,
        '''        if cur in [str(x) for x in (CFG.get("share_ip_history") or [])]:
            log("[SHARE-IP] %s is a PREVIOUS address of this hub - saved"
                " links pointing at it work again without any change"
                % cur)
    _share_ip_persist()''',
        '''        if cur in [str(x) for x in (CFG.get("share_ip_history") or [])]:
            log("[SHARE-IP] %s is a PREVIOUS address of this hub - saved"
                " links pointing at it work again without any change"
                % cur)
        _SHARE_IP_WATCH["boot_changed_from"] = last   # survives the run
    _share_ip_persist()''')

    # 5. watch: a LIVE change also feeds the verdict record
    text = replace1(
        text,
        '''    log("[SHARE-IP] share IP changed live: %s -> %s - mDNS re-announces"
        " at the new address; saved IP links need the new URL (Console"
        " > LAN Sharing shows every current address)" % (prev, cur))
    _share_ip_persist()''',
        '''    log("[SHARE-IP] share IP changed live: %s -> %s - mDNS re-announces"
        " at the new address; saved IP links need the new URL (Console"
        " > LAN Sharing shows every current address)" % (prev, cur))
    _SHARE_IP_WATCH["boot_changed_from"] = prev    # the card shows it
    _share_ip_persist()''')

    return text


def main():
    src = open(UNIX, encoding="utf-8").read()
    out = patch(src)
    ast.parse(out)
    with open(UNIX, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(WIN, "w", encoding="utf-8") as fh:
        fh.write(out)
    a = open(UNIX, "rb").read()
    b = open(WIN, "rb").read()
    if a != b:
        sys.exit("PATCH2 FAIL: twins drifted")
    print("patch_3514_hub2: OK - both twins %d bytes identical" % len(a))
    for probe in ('"verdict": verdict', 'boot_changed_from'):
        print("  probe %-24s x%d" % (probe, out.count(probe)))
        if out.count(probe) == 0:
            sys.exit("PATCH2 FAIL: probe missing: %s" % probe)


if __name__ == "__main__":
    main()
