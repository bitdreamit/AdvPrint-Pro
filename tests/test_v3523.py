"""v3.5.23 - DOMAIN MODE - ip:port AND domain:port AT THE SAME TIME + THE ipp:// DOC FIX.

The owner asked (3.5.23):
  "thanks 3.5.22 is now base extra ipp feature privious working +
   add extra domain:port printer.local:port same time ip:port so that
   when ip of center pc change it also work domain be customabae some
   network one unique domain must otherwise it conflect,so custom
   domain also support ,so any time new ip same network can acceess
   and print 192.168.x.x now ip:port and domain:port both working for
   hub so tools be pore profetional ,doc ipp:// but in doc it show
   httpp:// that not work ipp, now ip and domain both mode same time
   workable .update 3.5.23"

This file locks the v3.5.23 release:
  1. the version bump surface carries 3.5.23 (both twins),
  2. the DOMAIN MODE config + mDNS machinery at the wire level
     (cfg normalization, the rrset carries the domain A record, A
     queries for the name are answered, the claim probe detects a
     foreign claim and ignores unrelated answers, the conflict
     fallback chain, the passive watch rename),
  3. the live-hub /config validation + /health domain fields,
  4. the console domain card + the ipp:// doc fills,
  5. the landing page + guide ipp:// paste texts,
  6. every carried guarantee (the ONE-UI fixes, FAST PRINT, ...) is
     untouched.
"""
import io
import os
import re
import socket

import pytest

from conftest import ROOT

sys_paths = os.path.join(ROOT, "tool", "windows", "portable", "hub")
sys_path_added = False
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


# ============================================================
# 1. the version bump surface (3.5.23)
# ============================================================

def test_v3523_version_txt():
    vt = io.open(os.path.join(ROOT, "VERSION.txt"),
                 encoding="utf-8").read()
    assert re.fullmatch(r"\d+\.\d+\.\d+", V), V
    assert ("AdvPrint Pro (Advanced Printer) %s" % V) in vt
    assert "Bit Dream IT" in vt


def test_v3523_hub_version_and_name():
    for p in ADV_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('VERSION = "%s"' % V) in t
        assert ('VERSION_NAME = ("v%s (THE SIMPLE CONNECT' % V) in t
        # the release narrative names the DOMAIN MODE work AND carries
        # every older story
        assert "DOMAIN MODE" in t
        assert "ip:port AND domain:port WORK AT THE SAME TIME" in t
        assert "printer.local" in t
        assert "ONE UNIQUE DOMAIN PER NETWORK" in t
        assert "THE ipp:// DOC FIX" in t
        assert "paste THIS one" in t
        assert "THE DOMAIN ADDRESS CARD" in t
        assert "CARRIED FROM v3.5.22 UNCHANGED" in t
        assert "ONE-UI CONSOLE FIXES" in t
        assert "THE HISTORY FILTER ANSWERS INSTANTLY" in t
        assert "bindHistoryFilters" in t
        assert "DOCS IN EVERY TAB" in t
        assert "THE QUICK-START GUIDE NEVER GOES STALE" in t
        assert "_docsGen" in t
        assert "CARRIED FROM v3.5.21 UNCHANGED" in t
        assert "FAST PRINT" in t
        assert "SHARED IPP PRINTING: 1-5 MINUTES -> INSTANT" in t
        assert "WARN-AND-GO STATUS MAP" in t
        assert "hold_grace_seconds" in t
        assert "printer_ready_fast" in t
        assert ".fastprint-migrated-3521" in t
        assert "THE IPP JOB STATUS FIX" in t
        assert "job-printer-uri" in t
        assert "time-at-completed" in t
        assert "THE MODERN VERSION-FREE GUIDE" in t
        assert "NO-BLINK HIDDEN CARD" in t
        assert "COMPACT LOCKED PREVIEW" in t
        assert "HIDE PRINTERS" in t
        assert "HIDDEN PRINTERS ARE NEVER LOADED AGAIN" in t
        assert "printer-hide NAME" in t
        assert "printers_hidden" in t
        assert "HISTORY VIEW LOCK" in t


def test_v3523_extension_surface():
    man = io.open(os.path.join(EXT, "manifest.json"),
                  encoding="utf-8").read()
    assert ('"version": "%s"' % V) in man
    pop = io.open(os.path.join(EXT, "popup.html"), encoding="utf-8").read()
    assert ('<span class="ver" id="ver">v%s</span>' % V) in pop
    api = io.open(os.path.join(EXT, "content", "api.js"),
                  encoding="utf-8").read()
    assert ('var _apVerFallback = "%s";' % V) in api
    i18n = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert ('brandLine: "Version %s - AdvPrint Pro' % V) in i18n
    assert ('brandLine: "সংস্করণ %s - AdvPrint Pro' % V) in i18n
    opts = io.open(os.path.join(EXT, "options.html"),
                   encoding="utf-8").read()
    assert ("· v%s" % V) in opts


def test_v3523_console_surface():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        assert ('<div class="v">v%s</div>' % V) in t
        assert t.count('(BOOT.version || "%s")' % V) == 3
    assert ('<div class="v">v%s</div>' % V) in adv()
    assert ('(BOOT.version || "%s")' % V) in adv()


def test_v3523_setup_nsi_and_deb_control():
    nsi = io.open(os.path.join(ROOT, "installer", "setup.nsi"),
                  encoding="utf-8").read()
    assert nsi.count(V) >= 8
    for old_v in ("3.5.22", "3.5.21", "3.5.20", "3.5.19", "3.5.18",
                  "3.5.17", "3.5.16"):
        assert old_v not in nsi
    assert ('OutFile "../dist/AdvPrint-Pro-Setup-%s.exe"' % V) in nsi
    assert '!define MUI_FINISHPAGE_RUN' in nsi
    assert ('MUI_FINISHPAGE_SHOWREADME_TEXT "2. Open the full guide - '
            'http://127.0.0.1:9235/docs"') in nsi
    ctl = io.open(os.path.join(ROOT, "installer", "deb", "DEBIAN",
                               "control"), encoding="utf-8").read()
    assert ("Version: %s" % V) in ctl
    assert "3.5.22" not in ctl


def test_v3523_release_docs():
    ch = io.open(os.path.join(ROOT, "CHANGELOG.md"),
                 encoding="utf-8").read()
    assert "## v3.5.24 - DOMAIN MODE RELIABILITY" in ch
    assert "## v3.5.23 - DOMAIN MODE" in ch
    assert "## v3.5.22 - ONE-UI CONSOLE FIXES" in ch     # history kept
    rd = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "What's new in v3.5.24 (DOMAIN MODE RELIABILITY" in rd
    assert "What's new in v3.5.23 (DOMAIN MODE" in rd
    st = io.open(os.path.join(ROOT, "START-HERE.txt"),
                 encoding="utf-8").read()
    assert "QUICK NOTE ON v3.5.24 - DOMAIN MODE RELIABILITY" in st
    assert "QUICK NOTE ON v3.5.23 - DOMAIN MODE" in st
    ap = io.open(os.path.join(ROOT, "docs", "API.md"),
                 encoding="utf-8").read()
    assert "v3.5.24 - DOMAIN MODE RELIABILITY" in ap
    assert "v3.5.23 - DOMAIN MODE" in ap
    rn = io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v3.5.23.md"),
                 encoding="utf-8").read()
    assert "DOMAIN MODE" in rn
    assert "THE ipp:// DOC FIX" in rn
    assert "printer-2.local" in rn


def test_v3523_build_all_header_step20():
    ba = io.open(os.path.join(ROOT, "scripts", "build-all.py"),
                 encoding="utf-8").read()
    assert "20. v3.5.23 DOMAIN MODE" in ba
    assert "19. v3.5.22 ONE-UI CONSOLE FIXES" in ba       # older kept
    assert "18. v3.5.21 FAST PRINT" in ba
    assert "17. v3.5.20 IPP JOB STATUS FIX" in ba
    assert "16. v3.5.19 MODERN VERSION-FREE GUIDE" in ba
    assert "15. v3.5.18 NO-BLINK HIDDEN CARD" in ba
    assert "14. v3.5.17 HIDE PRINTERS" in ba
    assert "13. v3.5.16 FRESH CLEAN 3.5.13 BASE" in ba


# ============================================================
# 2. the DOMAIN MODE config + mDNS machinery (wire level)
# ============================================================

@pytest.fixture()
def dom_state():
    """Save/restore the mDNS domain state + CFG hub_domain around a
    test so the machinery checks never leak into the live hub. The
    discovery switches are turned OFF for the duration so a lingering
    responder thread from another test's hub cannot race the checks
    (with ipp_mdns/ipp_printer off the loop never claims a name)."""
    saved_cfg = advprint.CFG.get("hub_domain")
    saved_mdns = advprint.CFG.get("ipp_mdns")
    saved_ipp = advprint.CFG.get("ipp_printer")
    saved_lan = advprint.CFG.get("share_lan")
    saved_state = dict(advprint._mdns_state)
    advprint.CFG["ipp_mdns"] = False
    advprint.CFG["ipp_printer"] = False
    advprint.CFG["share_lan"] = False
    yield
    advprint._mdns_state.clear()
    advprint._mdns_state.update(saved_state)
    for key, val in (("hub_domain", saved_cfg), ("ipp_mdns", saved_mdns),
                     ("ipp_printer", saved_ipp), ("share_lan", saved_lan)):
        if val is None:
            advprint.CFG.pop(key, None)
        else:
            advprint.CFG[key] = val


class _FakeSock:
    """Records sendto; recvfrom times out (an empty network)."""
    def __init__(self):
        self.sent = []

    def sendto(self, pkt, addr):
        self.sent.append((pkt, addr))

    def settimeout(self, t):
        pass

    def recvfrom(self, n):
        raise socket.timeout()


def _claim_rr(name, ip):
    """One A resource record exactly like _mdns_rr builds it."""
    return (advprint._mdns_encode_name(name) +
            (1).to_bytes(2, "big") +            # QTYPE A
            (0x8001).to_bytes(2, "big") +       # class + cache-flush
            (120).to_bytes(4, "big") +          # ttl
            (4).to_bytes(2, "big") +            # rdlength
            socket.inet_aton(ip))               # rdata


def _response(rr):
    return ((0).to_bytes(2, "big") + (0x8400).to_bytes(2, "big") +
            (0).to_bytes(2, "big") * 4 + rr)


class _ClaimSock(_FakeSock):
    """Answers the FIRST probe query with a foreign A claim."""
    def __init__(self, name, ip):
        super().__init__()
        self.rr = _claim_rr(name, ip)
        self.ip = ip

    def recvfrom(self, n):
        if self.sent:
            self.sent = []
            return _response(self.rr), (self.ip, 5353)
        raise socket.timeout()


def test_v3523_hub_domain_config_surface():
    assert advprint.CFG.get("hub_domain") == "advprint.local"
    assert "hub_domain" in advprint.CONFIG_KEYS
    assert advprint.CONFIG_TYPES.get("hub_domain") is str
    # the doc comments explain the feature where the owner reads them
    src = adv()
    assert '"hub_domain": "advprint.local"' in src
    assert "v3.5.23 DOMAIN MODE" in src


def test_v3523_domain_cfg_normalization(dom_state):
    cases = {
        "Printer.LOCAL.": "printer.local",
        "  office-printer.local  ": "office-printer.local",
        "hub.print.local": "hub.print.local",
        "": "",
        "local": "",                # the mDNS zone itself
        "bad name!": "",
        "-lead.local": "",
        "ok-name.local": "ok-name.local",
    }
    for raw, want in cases.items():
        advprint.CFG["hub_domain"] = raw
        assert advprint._mdns_domain_cfg() == want, (raw, want)


def test_v3523_rrset_carries_domain_a_record(dom_state):
    advprint.CFG["hub_domain"] = "office-printer.local"
    sock = _FakeSock()
    dom = advprint._mdns_domain_tick(sock, "192.168.1.50")
    assert dom == "office-printer.local"
    # the claim probe really went out on the wire (3 QU queries; a
    # leaked "dom" state from another test's responder can add a
    # goodbye packet in front - the PROBE count is what matters)
    probe_pkts = [p for p, _a in sock.sent
                  if advprint._mdns_encode_name("office-printer.local")
                  in p]
    assert len(probe_pkts) >= 3
    for pkt, addr in sock.sent:
        assert addr == ("224.0.0.251", 5353)
    # the announce rrset carries the domain A record with the IP
    wire = b"".join(advprint._mdns_rrset("192.168.1.50"))
    assert advprint._mdns_encode_name("office-printer.local") in wire
    # ...and the hostname target is still there (BOTH names announced)
    target = advprint._mdns_host_target()
    assert wire.count(advprint._mdns_encode_name(target) +
                      (1).to_bytes(2, "big")) >= 1


def test_v3523_mdns_answers_domain_a_query(dom_state):
    advprint.CFG["hub_domain"] = "printer.local"
    advprint._mdns_domain_tick(_FakeSock(), "192.168.1.50")
    sock = _FakeSock()
    advprint._mdns_state["sock"] = sock
    q = (advprint._mdns_encode_name("printer.local") +
         (1).to_bytes(2, "big") + (1).to_bytes(2, "big"))
    pkt = ((0).to_bytes(2, "big") + (0).to_bytes(2, "big") +
           (1).to_bytes(2, "big") + (0).to_bytes(2, "big") * 3 + q)
    advprint._mdns_answer_query(pkt, ("192.168.1.99", 5353),
                                "192.168.1.50")
    assert sock.sent, "A query for the domain got no answer"
    reply = sock.sent[0][0]
    assert advprint._mdns_encode_name("printer.local") in reply


def test_v3523_probe_detects_claim_ignores_noise(dom_state):
    # a foreign host claiming the name -> taken
    assert advprint._mdns_domain_probe(
        _ClaimSock("office-printer.local", "192.168.1.77"),
        "office-printer.local", "192.168.1.50") is True
    # an unrelated response about ANOTHER name is not a conflict
    class _Noise(_FakeSock):
        def __init__(self):
            super().__init__()
            self.rr = _claim_rr("nas.local", "192.168.1.88")

        def recvfrom(self, n):
            if self.sent:
                self.sent = []
                return _response(self.rr), ("192.168.1.88", 5353)
            raise socket.timeout()

    assert advprint._mdns_domain_probe(
        _Noise(), "office-printer.local", "192.168.1.50") is False


def test_v3523_conflict_fallback_chain(dom_state):
    advprint.CFG["hub_domain"] = "office-printer.local"
    advprint._mdns_state.update({"dom": "", "dom_fallback": "",
                                 "dom_dead": [], "dom_probed": None,
                                 "dom_claims": 0})
    # tick 1: the name is taken -> no claim, fallback queued
    sock = _ClaimSock("office-printer.local", "192.168.1.77")
    assert advprint._mdns_domain_tick(sock, "192.168.1.50") == ""
    assert advprint._mdns_state["dom_fallback"] == "office-printer-2.local"
    assert "already used" in advprint._mdns_state["dom_conflict"]
    # tick 2: the fallback claims on a quiet network
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == \
        "office-printer-2.local"
    # _mdns_next_candidate never re-uses a dead name
    dead = ["office-printer.local", "office-printer-2.local"]
    assert advprint._mdns_next_candidate("office-printer.local",
                                         dead) == "office-printer-3.local"
    assert advprint._mdns_next_candidate("printer.local", []) == \
        "printer.local"


def test_v3523_passive_watch_renames_after_two_claims(dom_state):
    advprint.CFG["hub_domain"] = "printer.local"
    advprint._mdns_state.update({"dom": "", "dom_fallback": "",
                                 "dom_dead": [], "dom_probed": None,
                                 "dom_claims": 0})
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == "printer.local"
    resp_self = _response(_claim_rr("printer.local", "192.168.1.50"))
    resp = _response(_claim_rr("printer.local", "192.168.1.77"))
    # our own packets (the A record carries OUR ip) never count
    advprint._mdns_watch_domain_claim(resp_self, ("192.168.1.50", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom_claims"] == 0
    # two foreign sightings -> rename
    advprint._mdns_watch_domain_claim(resp, ("192.168.1.77", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom_claims"] == 1
    advprint._mdns_watch_domain_claim(resp, ("192.168.1.77", 5353),
                                      "192.168.1.50")
    assert advprint._mdns_state["dom"] == ""
    assert "printer.local" in advprint._mdns_state["dom_dead"]
    # the next tick answers with the unique suffix
    assert advprint._mdns_domain_tick(_FakeSock(),
                                      "192.168.1.50") == "printer-2.local"


# ============================================================
# 3. the live-hub API surface (/config + /health)
# ============================================================

def test_v3523_config_validates_hub_domain(hub, cfg_reset):
    # a broken name is refused BEFORE it reaches config.json
    code, d = hub.post("/config", {"hub_domain": "Not a name!"})
    assert code == 400, d
    assert "hub_domain" in (d.get("error") or "")
    code, d = hub.post("/config", {"hub_domain": "local"})
    assert code == 400
    # a good custom name passes and is stored normalized
    code, d = hub.post("/config", {"hub_domain": "Office-Printer.LOCAL."})
    assert code == 200, d
    code, d = hub.get("/config")
    assert d["hub_domain"] == "office-printer.local"
    # empty turns the extra name off
    code, d = hub.post("/config", {"hub_domain": ""})
    assert code == 200
    code, d = hub.get("/config")
    assert d["hub_domain"] == ""


def test_v3523_health_carries_domain_fields(hub):
    code, d = hub.get("/health")
    assert code == 200
    assert "hub_domain" in d
    assert "hub_domain_cfg" in d
    assert "hub_domain_conflict" in d
    # the domain URL forms ride the ipp_urls map when the name is live
    assert {"ipp", "http", "std"} <= set(d["ipp_urls"])
    if d["hub_domain"]:
        assert d["ipp_urls"]["domain_ipp"] == \
            ("ipp://%s:%d/ipp/print" % (d["hub_domain"], d["port"]))
        assert d["ipp_urls"]["domain_http"] == \
            ("http://%s:%d/ipp/print" % (d["hub_domain"], d["port"]))


# ============================================================
# 4. the console surface (domain card + ipp:// doc fills)
# ============================================================

def test_v3523_console_domain_card():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the Domain-address card exists with its controls
        assert 'id="hubDomainChip"' in t
        assert 'id="hubDomainUrl"' in t
        assert 'id="hubDomainInput"' in t
        assert 'id="hubDomainSave"' in t
        assert 'id="hubDomainMsg"' in t
        assert "Domain address" in t
        # the copy actions exist
        assert 'data-act="copy-domain-url"' in t
        assert 'data-act="copy-domain-ipp"' in t
        assert 'data-act="copy-ipp-domain"' in t
        # the helpers + the save handler are wired
        assert "function hubDomain()" in t
        assert "function lanBaseDomain()" in t
        assert "function ippUrlDomain()" in t
        assert '"copy-domain-url": function()' in t
        assert '"copy-ipp-domain": function()' in t
        assert ('api("/config", { method: "POST", '
                'body: { hub_domain: v } })') in t
        # the render fills the live values
        assert 'ipEl("ippUrlDomain"' in t
        assert 'ipEl("ippGuideWinDomain"' in t
        assert 'ipEl("ippGuideMacDomain"' in t
        assert 'ipEl("ippGuideAndroidDomain"' in t
        assert "_mdns_state" not in t      # engine internals stay out


def test_v3523_console_teaches_ipp_paste():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # the Windows row DEFAULTS to the ipp:// form (markup + JS fill)
        assert 'id="ippGuideWin">ipp://' in t
        assert 'ipEl("ippGuideWin", ippUrl())' in t
        # the http chip is demoted to a labelled browser-test link
        assert "Copy http:// URL (browser test only)" in t
        # the built-in quick-start fallback leads with ipp:// too
        assert "Printer URL (paste THIS form):</b> <code>ipp://" in t
        # the domain line rides the fallback when the name is live
        assert "var domLi = dom ?" in t
        # the QR note names the domain printer-add URL when live
        assert "domain printer-add URL" in t


def test_v3523_console_embedded_in_engine():
    t = adv()
    assert t.count('data-docs="') == 18   # v3.5.27: + the Fleet tab
    assert 'id="hubDomainInput"' in t
    assert 'id="ippGuideWin">ipp://' in t
    assert "function ippUrlDomain()" in t


# ============================================================
# 5. the landing page + the guide teach the ipp:// paste
# ============================================================

def test_v3523_landing_page_ipp_paste_and_domain(monkeypatch):
    monkeypatch.setattr(advprint, "lan_ip", lambda: "192.168.1.101")
    advprint.CFG["share_lan"] = True
    saved = dict(advprint._mdns_state)
    try:
        advprint._mdns_state["dom"] = "printer.local"
        html = advprint.ipp_landing_html(req_host=None, req_port=9235)
        # the page reports the address THE OPENING DEVICE used - the
        # req_port 9235 is what the URLs carry here
        # the paste instruction now points at the ipp:// URL
        assert "&larr; paste THIS one" in html
        assert "ipp://192.168.1.101:9235/ipp/print" in html
        # the domain address block rides along
        assert "ipp://printer.local:9235/ipp/print" in html
        assert "Domain address" in html
        # the Windows step pastes ipp:// (the second ipp_url arg)
        assert "Device type <b>IPP Device</b>" in html
        # the http form is still there but labelled browser-test only
        assert "the same endpoint as a plain web URL" in html
        assert ("browser test only, OS add-printer boxes want the "
                "ipp:// form") in html
        # opening FROM the domain itself hides the duplicate block
        html2 = advprint.ipp_landing_html(req_host="printer.local",
                                          req_port=9235)
        assert "Domain address" not in html2
    finally:
        advprint._mdns_state.clear()
        advprint._mdns_state.update(saved)


def test_v3523_guide_teaches_ipp_paste():
    docs = advprint.DOCS_HTML
    # the old wrong tip is gone
    assert "wants the <code>http://</code> form" not in docs
    assert "paste the hub URL in the\n   <code>http://</code> form" \
        not in docs
    # the new ipp:// tip + steps are in
    assert "the IPP Device field wants" in docs
    assert "<code>ipp://192.168.1.10:@@PORT@@/ipp/print</code>" in docs
    # the domain row + the domain form examples are in
    assert "ipp://advprint.local:@@PORT@@/ipp/print" in docs
    assert "The DOMAIN address" in docs
    # the guide stays VERSION-FREE (the owner's standing order)
    assert not re.findall(r"3\.5\.\d", docs)
    # the per-section addresses the Docs buttons point at still exist
    for anchor in ("d-lan", "ipp-win11", "ipp-win10", "ipp-mac",
                   "ipp-linux", "ipp-android", "ipp-ios", "ipp-queues"):
        assert ('id="%s"' % anchor) in docs, anchor


# ============================================================
# 6. the carried guarantees (nothing regressed)
# ============================================================

def test_v3523_carried_console_surfaces():
    for p in CONSOLE_PATHS:
        t = io.open(p, encoding="utf-8").read()
        # v3.5.22: the instant history filter + the never-stale modal
        assert 'id="histStatus"' in t
        assert "function bindHistoryFilters()" in t
        assert "var _docsGen = 0;" in t
        # v3.5.18: the no-blink hidden card
        assert "var _lastHiddenKey = null;" in t
        # v3.5.13: the history refresh button + date filters
        assert 'id="histRefresh"' in t
        assert 'id="histFrom"' in t and 'id="histTo"' in t


def test_v3523_carried_guide_fast_print():
    docs = advprint.DOCS_HTML
    assert "Fast printing built in" in docs
    assert "hold_grace_seconds" in docs
