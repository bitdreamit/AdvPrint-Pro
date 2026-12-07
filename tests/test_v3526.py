"""v3.5.26 - THE ONE PRINTER IP - the URL you type stays + the
multihomed mDNS A records.

The owner asked (3.5.26):
  "ipp off diffrent pc show own pc ip or own network ip auto suppos
   ipp:/192.168.1.101:5235/ipp/print add but this pc ip 192.168.1.102
   whenthis pc ipp:/192.168.1.101:5235/ipp/print menualy this it auto
   goes ipp:/192.168.1.102:5235/ipp/print need fixed version 3.5.26"

This file locks the v3.5.26 release:
  1. the version bump surface carries 3.5.26 (both twins, byte
     identical, VERSION.txt / setup.nsi / deb / manifest),
  2. THE ONE PRINTER IP - printer_ip() exists, is deterministic, pins
     to hub_ip when valid, ignores a foreign pin, and EVERY
     server-side printer-URL surface uses it (IPP uri base, queue
     URLs, lan_share_url, BOTH QR payloads, selftest, landing page
     fallback, boot JSON, /health),
  3. THE URL YOU TYPE STAYS - the client-requested URI LEADS
     printer-uri-supported on the wire,
  4. the console add-printer card carries the canonical URL row, the
     per-IP ipp:// chips and the hub_ip picker; hubIp() prefers the
     server-canonical BOOT.printer_ip,
  5. MULTIHOMED mDNS - rrset/announce/answer carry extra A records
     and the loop tracks the address-set signature,
  6. every carried guarantee (3.5.25 ZIP delivery, 3.5.24 DOMAIN
     MODE, ...) is untouched (test_v3525 runs beside this file).
"""
import io
import os
import re

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def console():
    return io.open(os.path.join(UNIX_HUB, "console.html"),
                   encoding="utf-8").read()


# ============================================================
# 1. the version bump surface (3.5.26)
# ============================================================
def test_v3526_version_txt():
    # de-pinned per the established pattern: the release lock rides
    # the CURRENT version (v3.5.29)
    assert V == "3.5.29"


def test_v3526_twins_carry_3526_and_are_identical():
    a = io.open(os.path.join(HUB_DIR, "advprint.py"), encoding="utf-8").read()
    b = io.open(os.path.join(UNIX_HUB, "advprint.py"), encoding="utf-8").read()
    assert 'VERSION = "3.5.29"' in a
    assert 'VERSION = "3.5.29"' in b
    assert a == b, "the twins drifted - copy unix -> windows again"


def test_v3526_version_name_head():
    t = adv()
    i = t.index("VERSION_NAME = (")
    head = t[i:i + 120]
    assert "v3.5.29 (THE SIMPLE CONNECT" in head
    assert "CARRIED FROM v3.5.26 UNCHANGED" in t[i:i + 4200]


def test_v3526_installers_carry_3526():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert "3.5.29" in nsi and "3.5.28" not in nsi
    ctrl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                                "control"), encoding="utf-8").read()
    assert "3.5.29" in ctrl and "3.5.28" not in ctrl
    man = io.open(os.path.join(ROOT, "extension", "manifest.json"),
                  encoding="utf-8").read()
    assert "3.5.29" in man and "3.5.28" not in man


# ============================================================
# 2. THE ONE PRINTER IP - printer_ip()
# ============================================================
def test_v3526_printer_ip_exists_and_deterministic():
    assert hasattr(advprint, "printer_ip")
    assert hasattr(advprint, "default_gateway_ip")
    one = advprint.printer_ip(max_age=0.0)
    two = advprint.printer_ip(max_age=0.0)
    assert one == two
    assert one
    assert not one.startswith("127.") or one == "127.0.0.1"


def test_v3526_printer_ip_honours_valid_pin():
    own = advprint.list_lan_ips()
    assert own, "no LAN IPs on this test PC - pin test skipped"
    advprint.CFG["hub_ip"] = own[0]
    try:
        assert advprint.printer_ip(max_age=0.0) == own[0]
    finally:
        advprint.CFG["hub_ip"] = ""


def test_v3526_printer_ip_ignores_foreign_pin():
    foreign = "203.0.113.99"
    own = advprint.list_lan_ips()
    advprint.CFG["hub_ip"] = foreign
    try:
        got = advprint.printer_ip(max_age=0.0)
        assert got != foreign
        assert got in (own + ["127.0.0.1"])
    finally:
        advprint.CFG["hub_ip"] = ""


def test_v3526_hub_ip_config_key_registered():
    assert "hub_ip" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES.get("hub_ip") is str
    assert '    "hub_ip": "",' in adv()


def test_v3526_config_post_validates_hub_ip():
    t = adv()
    assert 'if key == "hub_ip":' in t
    assert "must be one of this PC's " in t
    assert 'own IPv4 addresses (%s) or empty ' in t


def test_v3526_ipp_uri_base_uses_printer_ip():
    t = adv()
    seg = t[t.index("def _ipp_uri_base():"):t.index("def _ipp_printer_uris")]
    assert "printer_ip() if CFG.get(\"share_lan\")" in seg
    assert "lan_ip() if CFG" not in seg
    # functional: loopback when sharing off, the pin when pinned
    old_share = advprint.CFG.get("share_lan")
    advprint.CFG["share_lan"] = False
    try:
        assert advprint._ipp_uri_base()[0] == "127.0.0.1"
    finally:
        advprint.CFG["share_lan"] = old_share
    advprint.CFG["share_lan"] = True
    try:
        own = advprint.list_lan_ips()
        advprint.CFG["hub_ip"] = own[0]
        advprint._PRINTER_IP_CACHE["ip"] = ""
        assert advprint._ipp_uri_base()[0] == own[0]
        advprint.CFG["hub_ip"] = ""
        advprint._PRINTER_IP_CACHE["ip"] = ""
    finally:
        advprint.CFG["share_lan"] = old_share
        advprint.CFG["hub_ip"] = ""


def test_v3526_every_url_surface_uses_printer_ip():
    t = adv()
    # QR payloads (hub + ipp kinds)
    assert '("http://%s:%d" % (printer_ip(), CFG["port"]))' in t
    assert "printer_ip() if CFG.get(\"share_lan\") else \"127.0.0.1\"," in t
    # send/invite
    seg = t[t.index("def lan_share_url("):
            t.index("def _ipp_scheme_url(")]
    assert "printer_ip() if CFG.get(\"share_lan\")" in seg
    # queue URL default
    seg = t[t.index("def ipp_queue_url("):
            t.index("def default_printer(")]
    assert "printer_ip() if CFG.get(\"share_lan\")" in seg
    # selftest
    assert 'u = "http://%s:%d/health" % (printer_ip(), CFG["port"])' in t
    # landing page loopback fallback
    seg = t[t.index("def ipp_landing_html("):
            t.index("def ipp_landing_html(") + 2600]
    assert "printer_ip() if CFG.get(\"share_lan\")" in seg
    # the old raw probe is GONE from every URL surface (it stays only
    # inside printer_ip() itself + list_lan_ips' cache seed)
    assert t.count("lan_ip() if CFG.get(\"share_lan\")") == 0


def test_v3526_boot_and_health_carry_printer_ip():
    t = adv()
    # boot JSON
    assert '"printer_ip": printer_ip(),' in t
    assert '"hub_ip_cfg": str(CFG.get("hub_ip") or ""),' in t
    assert '"gateway_ip": default_gateway_ip(),' in t
    # /health
    assert '"printer_ip": printer_ip(),' in t
    assert t.count('"hub_ip_cfg"') >= 2
    assert t.count('"gateway_ip"') >= 2


# ============================================================
# 3. THE URL YOU TYPE STAYS - echo-first on the wire
# ============================================================
def _wire_uris(blob):
    """Decode V_URI attributes out of an encoded IPP attribute group."""
    uris, i = [], 1                      # skip the group tag byte
    while i < len(blob):
        tag = blob[i]
        nl = int.from_bytes(blob[i + 1:i + 3], "big")
        name = blob[i + 3:i + 3 + nl].decode("utf-8", "replace")
        j = i + 3 + nl
        vl = int.from_bytes(blob[j:j + 2], "big")
        raw = blob[j + 2:j + 2 + vl]
        i = j + 2 + vl
        if tag == advprint.V_URI:
            try:
                uris.append((name or "(additional)", raw.decode("utf-8")))
            except UnicodeDecodeError:
                pass
    return uris


def test_v3526_typed_uri_leads_printer_uri_supported():
    typed_http = "http://192.168.1.101:9235/ipp/print"
    typed_ipp = "ipp://192.168.1.101:9235/ipp/print"
    blob = advprint._ipp_printer_group(extra_uris=[typed_http, typed_ipp])
    supp_first = []
    for nm, v in _wire_uris(blob):
        if nm == "printer-uri-supported":
            supp_first = [v]
        elif nm == "(additional)" and supp_first:
            supp_first.append(v)
    # the FIRST printer-uri-supported values are the URI the user typed
    assert supp_first[:2] == [typed_http, typed_ipp]
    # the canonical pair follows (whatever address this PC has -
    # loopback pair when sharing is off, printer_ip() when on)
    assert len(supp_first) >= 4
    assert supp_first[2].startswith("http://")


def test_v3526_typed_uri_leads_with_queue_slug():
    typed = "http://192.168.1.101:9235/ipp/print"
    blob = advprint._ipp_printer_group(queue_slug="hp-laser",
                                       extra_uris=[typed])
    supp_first = []
    for nm, v in _wire_uris(blob):
        if nm == "printer-uri-supported":
            supp_first = [v]
        elif nm == "(additional)" and supp_first:
            supp_first.append(v)
    assert supp_first[0] == typed
    rest = supp_first[1:]
    assert any("/ipp/print/hp-laser" in u for u in rest)


# ============================================================
# 4. THE CONSOLE - canonical row, IP chips, the pin picker
# ============================================================
def test_v3526_console_canonical_row():
    c = console()
    for marker in ("ippUrlCanon", "ippCanonChip", "PRINTER IP",
                   "copy-ipp-canon", "ippCanonNote",
                   "the SAME address the QR codes, the mDNS discovery "
                   "record and the IPP answer"):
        assert marker in c


def test_v3526_console_ip_chips_and_picker():
    c = console()
    for marker in ('id="ippIps"', 'id="hubIpSel"', 'id="hubIpSave"',
                   'id="hubIpMsg"', 'data-act="copy-ipp-canon"',
                   "This hub answers on every address below",
                   "PINNED", "auto (recommended)"):
        assert marker in c


def test_v3526_console_helpers_and_wiring():
    c = console()
    assert "function printerIpServer()" in c
    assert "function ippUrlCanon()" in c
    assert "BOOT.printer_ip" in c
    assert "BOOT.hub_ip_cfg" in c
    # hubIp() prefers the server-canonical address on the hub PC
    seg = c[c.index("function hubIp(){"):c.index("function hubHost(")]
    assert "BOOT.printer_ip && !isLoopHost(BOOT.printer_ip)" in seg
    # the picker POSTs /config { hub_ip }
    seg = c[c.index('var sel = $("hubIpSel")'):
            c.index("DOMAIN MODE: save the custom domain name")]
    assert 'api("/config", { method: "POST", body: { hub_ip: v } })' in seg
    # the ACTIONS map carries the canonical copy
    assert '"copy-ipp-canon": function(){ copyText(ippUrlCanon());' in c


# ============================================================
# 5. MULTIHOMED mDNS A RECORDS
# ============================================================
def _count_a_records(records, name_prefix):
    n = 0
    for r in records:
        # NAME(1+) TYPE(2) CLASS(2) TTL(4) RDLENGTH(2) RDATA(4 for A)
        i = 0
        labels = []
        while True:
            ln = r[i]
            i += 1
            if ln == 0:
                break
            labels.append(r[i:i + ln].decode("utf-8", "replace"))
            i += ln
        nm = ".".join(labels)
        rtype = int.from_bytes(r[i:i + 2], "big")
        if nm == name_prefix and rtype == 1:
            n += 1
    return n


def test_v3526_mdns_rrset_multihomed():
    target = advprint._mdns_host_target()
    recs = advprint._mdns_rrset("192.168.1.101", extra_ips=[
        "192.168.1.102", "192.168.1.101", "127.0.0.5"])
    # primary + ONE extra (dedup vs primary, 127.x skipped)
    assert _count_a_records(recs, target) == 2
    recs1 = advprint._mdns_rrset("192.168.1.101")
    assert _count_a_records(recs1, target) == 1


def test_v3526_mdns_announce_and_answer_carry_extras():
    import inspect
    sig = inspect.signature(advprint._mdns_announce)
    assert "extra_ips" in sig.parameters
    sig = inspect.signature(advprint._mdns_answer_query)
    assert "extra_ips" in sig.parameters
    t = adv()
    # the loop announces/answers with the extra set + tracks it
    assert "extra_ips=extras" in t
    assert 'extra_ips=_mdns_state.get("ips")' in t
    assert '_mdns_state["ips"] = extras' in t
    assert '"ip": None,\n               "ips": [],' in t
    # the change detection compares the whole address set
    assert '_mdns_state.get("ips") != extras' in t
    # the loop picks the CANONICAL printer_ip (not the raw probe)
    assert "ip = printer_ip() if want else None" in t


# ============================================================
# 6. carried guarantees untouched
# ============================================================
def test_v3526_carried_extension_zip_delivery():
    t = adv()
    assert "EXT_ZIP_B64" in t
    assert "/extension/advprint-pro-extension.zip" in t
    c = console()
    assert "extZipCard" in c


def test_v3526_carried_domain_mode():
    t = adv()
    assert '"hub_domain": "advprint.local"' in t
    assert "_mdns_domain_tick" in t
    assert "fix-mdns-firewall" in t
    c = console()
    assert "hubDomainFwFix" in c


def test_v3526_build_all_has_step_23():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "23. v3.5.26 THE ONE PRINTER IP" in ba
    assert "22. v3.5.25 EXTENSION DELIVERY FIX" in ba
