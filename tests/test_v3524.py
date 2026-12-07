"""v3.5.24 - DOMAIN MODE RELIABILITY - the name resolves on OTHER
devices + default advprint.local + the QR/caption match.

The owner asked (3.5.24):
  "printer.local's DNS address could not be found ... DNS_PROBE_POSSIBLE
   ... only access same pc not access from other pc. phone etc but
   http://192.168.0.121:9235 work but not http://printer.local:9235 any
   access domain not work for same network. QR code show different on
   qrcode and bottom text both is different. domain name default be
   advprint.local fixed"

This file locks the v3.5.24 release:
  1. the version bump surface carries 3.5.24 (both twins),
  2. THE RESOLVER DRAIN FIX - the loop no longer reads ONE packet per
     3 s tick; the blocking recv answers every packet and the tick is
     throttled, so a real query from another device cannot be starved
     by the hub's own looped announcements or LAN chatter,
  3. the RFC 6762 answer polish - QU-bit questions get unicast replies
     (with the QU bit masked in the echo), multicast replies carry no
     echoed questions, the socket joins EVERY interface + pins
     IP_MULTICAST_IF + TTL 255, and re-opens on an IP change,
  4. the default domain is advprint.local + the one-time migration,
  5. the QR modal caption matches the QR payload exactly,
  6. /health carries hub_mdns_fw and the console diagnoses a blocked
     UDP 5353,
  7. every carried guarantee (DOMAIN MODE machinery, ONE-UI fixes,
     FAST PRINT, ...) is untouched (test_v3523 runs beside this file).
"""
import io
import os
import re
import socket

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
if sys_paths not in __import__("sys").path:
    __import__("sys").path.insert(0, sys_paths)

import advprint  # noqa: E402

HUB_DIR = os.path.join(ROOT, "tool", "windows", "portable", "hub")
UNIX_HUB = os.path.join(ROOT, "tool", "unix", "hub")
EXT = os.path.join(ROOT, "extension")

V = re.search(r"\d+\.\d+\.\d+", io.open(
    os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()).group(0)

CONSOLE_PATHS = [os.path.join(HUB_DIR, "console.html"),
                 os.path.join(UNIX_HUB, "console.html")]
ADV_PATHS = [os.path.join(HUB_DIR, "advprint.py"),
             os.path.join(UNIX_HUB, "advprint.py")]


def adv():
    return io.open(os.path.join(HUB_DIR, "advprint.py"),
                   encoding="utf-8").read()


def _loop_src():
    """The responder loop source (between def and the next def)."""
    t = adv()
    return t[t.index("def _ipp_mdns_loop():"):
             t.index("def ipp_mdns_ensure():")]


def _answer_src():
    t = adv()
    i = t.index("def _mdns_answer_query(")
    j = t.index("\ndef ", i + 10)
    return t[i:j]


# ============================================================
# 1. the version bump surface (3.5.24)
# ============================================================

def test_v3524_version_surface():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"), encoding="utf-8").read()
    assert re.fullmatch(r"\d+\.\d+\.\d+", V), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (THE SIMPLE CONNECT' % V) in t
        # the new release story + every carried story
        assert "DOMAIN MODE RELIABILITY" in t
        assert "THE RESOLVER DRAIN FIX" in t
        assert "advprint.local" in t
        assert "THE QR/CAPTION MATCH" in t
        assert "hub_mdns_fw" in t
        assert "CARRIED FROM v3.5.23 UNCHANGED" in t
        assert "THE DOMAIN ADDRESS CARD" in t
        assert "CARRIED FROM v3.5.22 UNCHANGED" in t
        assert "FAST PRINT" in t
    assert '"version": "%s"' % V in io.open(
        os.path.join(EXT, "manifest.json"), encoding="utf-8").read()
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.23", "3.5.22", "3.5.21", "3.5.20", "3.5.19",
                  "3.5.18", "3.5.17", "3.5.16"):
        assert old_v not in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "21. v3.5.24 DOMAIN MODE RELIABILITY" in ba
    assert "20. v3.5.23 DOMAIN MODE" in ba          # history kept


def test_v3524_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    assert "## v3.5.24 - DOMAIN MODE RELIABILITY" in ch
    assert "## v3.5.23 - DOMAIN MODE" in ch          # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.24 (DOMAIN MODE RELIABILITY" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.24 - DOMAIN MODE RELIABILITY" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.24 - DOMAIN MODE RELIABILITY" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.24.md"),
                 encoding="utf-8").read()
    assert "THE RESOLVER DRAIN FIX" in rn
    assert "advprint.local" in rn
    assert "DNS_PROBE_POSSIBLE" in rn


# ============================================================
# 2. THE RESOLVER DRAIN FIX
# ============================================================

def test_v3524_loop_drains_not_one_packet_per_tick():
    src = _loop_src()
    # the blocking recv with the SHORT timeout inside the loop
    assert "sock.settimeout(0.5)" in src
    assert "recvfrom(9000)" in src
    # the tick is throttled - it only runs when the line is quiet
    assert '"last_tick"' in src and ">= 2.5" in src
    # the OLD one-recv-per-3 s shape is gone
    assert "time.sleep(3.0)" not in src
    assert "sock.settimeout(2.0)" not in src
    # the startup burst (RFC 6762 8.3: 2 announces ~1 s apart)
    assert '"burst"] = 2' in src
    # an IP change reopens the socket so membership follows the new IP
    assert "_mdns_socket_open(ip)" in src


def test_v3524_socket_joins_every_interface():
    t = adv()
    src = t[t.index("def _mdns_socket_open("):
            t.index("def _mdns_answer_query(")]
    assert "def _mdns_socket_open(lan_ip" in src
    assert "IP_MULTICAST_TTL" in src
    assert "IP_MULTICAST_IF" in src
    assert "list_lan_ips()" in src          # join EVERY interface
    assert 'socket.inet_aton(_MDNS_GROUP)' in src


def test_v3524_answer_unicast_qu_and_clean_multicast():
    src = _answer_src()
    # legacy clients (source port != 5353) + QU-bit questions -> unicast
    assert "want_unicast = addr[1] != _MDNS_PORT" in src
    assert "qclass & 0x8000" in src
    # the QU bit is masked in the echoed question
    assert "(qclass & 0x7FFF).to_bytes(2, \"big\")" in src
    # multicast replies carry NO echoed questions (QDCOUNT 0)
    assert 'questions=(echoed if want_unicast else b"")' in src
    assert 'qdcount=(qdcount if want_unicast else 0)' in src


def _fake_sock():
    class _FakeSock:
        def __init__(self):
            self.sent = []

        def sendto(self, pkt, addr):
            self.sent.append((pkt, addr))

        def settimeout(self, t):
            pass

        def recvfrom(self, n):
            raise socket.timeout()
    return _FakeSock()


def _a_query(name, qclass=0x0001):
    return ((0).to_bytes(2, "big") + (0).to_bytes(2, "big") +
            (1).to_bytes(2, "big") + (0).to_bytes(2, "big") * 3 +
            advprint._mdns_encode_name(name) +
            (1).to_bytes(2, "big") + qclass.to_bytes(2, "big"))


@pytest.fixture()
def answer_state():
    saved = dict(advprint._mdns_state)
    saved_cfg = advprint.CFG.get("hub_domain")
    advprint.CFG["ipp_mdns"] = False
    advprint.CFG["ipp_printer"] = False
    advprint.CFG["share_lan"] = False
    advprint._mdns_state.update({"sock": None, "dom": "",
                                 "dom_conflict": ""})
    yield
    advprint._mdns_state.clear()
    advprint._mdns_state.update(saved)
    if saved_cfg is None:
        advprint.CFG.pop("hub_domain", None)
    else:
        advprint.CFG["hub_domain"] = saved_cfg


def test_v3524_qu_question_gets_unicast_reply(answer_state):
    advprint._mdns_state["dom"] = "advprint.local"
    sock = _fake_sock()
    advprint._mdns_state["sock"] = sock
    pkt = _a_query("advprint.local", 0x8001)     # QU bit set, src ON 5353
    advprint._mdns_answer_query(pkt, ("192.168.1.60", 5353),
                                "192.168.1.50")
    assert len(sock.sent) == 1
    dest, reply = None, None
    (dest, reply), = [(a, p) for p, a in sock.sent]
    assert dest == ("192.168.1.60", 5353)        # UNICAST to the asker
    assert int.from_bytes(reply[2:4], "big") & 0x8000   # QR=1
    assert int.from_bytes(reply[4:6], "big") == 1       # echoed question
    assert int.from_bytes(reply[6:8], "big") >= 1       # the A answer
    # the echoed question carries the MASKED qclass (no QU bit)
    name_w = advprint._mdns_encode_name("advprint.local")
    assert name_w in reply
    tail = reply[reply.index(name_w) + len(name_w):]
    assert int.from_bytes(tail[2:4], "big") == 0x0001


def test_v3524_multicast_reply_has_no_echoed_questions(answer_state):
    advprint._mdns_state["dom"] = "advprint.local"
    sock = _fake_sock()
    advprint._mdns_state["sock"] = sock
    # a normal QM question FROM port 5353 (an mDNS-capable client)
    pkt = _a_query("advprint.local", 0x0001)
    advprint._mdns_answer_query(pkt, ("192.168.1.60", 5353),
                                "192.168.1.50")
    ((dest, reply),) = [(a, p) for p, a in sock.sent]
    assert dest == ("224.0.0.251", 5353)         # multicast
    assert int.from_bytes(reply[4:6], "big") == 0   # QDCOUNT 0, RFC 6762


def test_v3524_legacy_client_gets_unicast_with_echo(answer_state):
    advprint._mdns_state["dom"] = "advprint.local"
    sock = _fake_sock()
    advprint._mdns_state["sock"] = sock
    pkt = _a_query("advprint.local", 0x0001)
    advprint._mdns_answer_query(pkt, ("192.168.1.60", 53471),  # ephemeral
                                "192.168.1.50")
    ((dest, reply),) = [(a, p) for p, a in sock.sent]
    assert dest == ("192.168.1.60", 53471)       # unicast to the asker
    assert int.from_bytes(reply[4:6], "big") == 1   # echoed question


# ============================================================
# 3. the default domain is advprint.local + the migration
# ============================================================

def test_v3524_default_domain_and_migration_source():
    t = adv()
    assert '"hub_domain": "advprint.local"' in t
    assert '"hub_domain": "printer.local"' not in t   # old default gone
    assert "def domain_default_migrate()" in t
    assert ".domain-migrated-3524" in t
    assert "domain_default_migrate()" in t            # wired in init_config
    # the landing page + the config error teach the NEW default name
    assert "ipp://advprint.local:@@PORT@@/ipp/print" in t
    assert "name like advprint.local or" in t


def test_v3524_migration_upgrades_stored_old_default(tmp_path):
    saved_cfg = dict((k, advprint.CFG.get(k)) for k in
                     ("hub_domain", "data_dir"))
    saved_marker = os.path.join(advprint.CFG.get("data_dir") or "/tmp",
                                ".domain-migrated-3524")
    try:
        advprint.CFG["data_dir"] = str(tmp_path)
        marker = os.path.join(str(tmp_path), ".domain-migrated-3524")
        # (a) a stored OLD default upgrades to advprint.local
        advprint.CFG["hub_domain"] = "printer.local"
        advprint.domain_default_migrate()
        assert advprint.CFG["hub_domain"] == "advprint.local"
        assert os.path.isfile(marker)
        # (b) the marker makes it a ONE-TIME migration - a hand-set
        #     printer.local afterwards is KEPT
        advprint.CFG["hub_domain"] = "printer.local"
        advprint.domain_default_migrate()
        assert advprint.CFG["hub_domain"] == "printer.local"
        # (c) a fresh data dir: a deliberate custom name is never touched
        os.remove(marker)
        advprint.CFG["hub_domain"] = "office-printer.local"
        advprint.domain_default_migrate()
        assert advprint.CFG["hub_domain"] == "office-printer.local"
        # (d) "" = off is never touched either
        os.remove(marker)
        advprint.CFG["hub_domain"] = ""
        advprint.domain_default_migrate()
        assert advprint.CFG["hub_domain"] == ""
    finally:
        for k, v in saved_cfg.items():
            if v is None:
                advprint.CFG.pop(k, None)
            else:
                advprint.CFG[k] = v
        if os.path.isfile(saved_marker):
            os.remove(saved_marker)


# ============================================================
# 4. the QR/caption match + the blocked-mDNS diagnosis
# ============================================================

def test_v3524_console_qr_caption_match():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the line under the QR is EXACTLY the payload the QR encodes
        assert "QR/CAPTION MATCH" in t
        assert 'var payload = shareUrl(kind);' in t
        assert '$("qr-url").textContent = payload;' in t
        # the ipp:// forms get their OWN labelled rows
        assert '"Add-printer URL (paste in Windows / macOS / Android): "' \
            in t
        assert '"domain printer-add URL (survives IP changes): "' in t
        assert '"\\uD83D\\uDCCB Copy add-printer URL"' in t


def test_v3524_console_default_domain_and_fw_hint():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert "advprint.local:9235" in t
        assert "Default <span class=\"mono\">advprint.local</span>" in t
        assert "var DOM_NOTE_DEFAULT" in t
        # the note restores (a stale conflict message can never stick)
        assert "else dMsg.textContent = DOM_NOTE_DEFAULT;" in t
        # the blocked-mDNS diagnosis rides the live health flag
        assert "hub_mdns_fw" in t
        assert "BLOCKING mDNS (UDP 5353 inbound)" in t
        # the AP-isolation hint is in the static note
        assert "AP isolation" in t
        # the default domain chips all say advprint.local
        assert 'id="ippUrlDomain" style="background:#f1f5f9;border:1px' \
            ' solid #e2e8f0;border-radius:4px;padding:2px 8px;' \
            'color:var(--blue-deep)">ipp://advprint.local:9235/ipp/print' \
            in t
        assert 'id="ippGuideWinDomain">ipp://advprint.local:9235/ipp/print' \
            in t
        assert 'id="ippGuideMacDomain">advprint.local:9235' in t
        assert 'id="ippGuideAndroidDomain">ipp://advprint.local:631/' \
            'ipp/print' in t


def test_v3524_health_carries_mdns_fw():
    t = adv()
    assert '"hub_mdns_fw": mdns_fw_rule_ok(),' in t
    assert "def mdns_fw_rule_ok():" in t
    assert '"name=AdvPrint Pro mDNS"' in t
    # on non-Windows the check is None without touching netsh
    if not getattr(advprint, "IS_WIN", False):
        assert advprint.mdns_fw_rule_ok() is None


# ============================================================
# 5. carried guarantees
# ============================================================

def test_v3524_carried_surfaces_untouched():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert t.count('data-docs="') == 18   # v3.5.27: + the Fleet tab
        assert "function bindHistoryFilters()" in t
        assert "var _docsGen = 0;" in t
        assert 'id="hubDomainInput"' in t and 'id="hubDomainSave"' in t
        assert "function ippUrlDomain()" in t
    t = adv()
    assert '"hub_domain": (_mdns_state.get("dom") or None),' in t
    assert "_mdns_domain_tick(" in t
    assert "_mdns_watch_domain_claim(" in t
    assert "hold_grace_seconds" in t
    assert "printer_ready_fast" in t
    assert "job-printer-uri" in t
    assert "time-at-completed" in t
    assert "printer_hide_preset" in t


def test_v3524_console_embedded_in_engine():
    con = io.open(os.path.join(UNIX_HUB, "console.html"),
                  encoding="utf-8").read()
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert 'CONSOLE_HTML = r"""' in t
        block = t.split('CONSOLE_HTML = r"""')[1]
        assert "Copy add-printer URL" in block
        assert "DOM_NOTE_DEFAULT" in block
    # the ONE UI source itself carries the release markers
    assert "QR/CAPTION MATCH" in con
