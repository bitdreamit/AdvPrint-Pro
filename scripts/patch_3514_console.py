#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.14 - CONSOLE PATCH (tool/unix/hub/console.html)
#
# The owner asked for the extra feature + UI: "update extra feture
# and ui add this share ip lock ...". This patch adds the LAN tab
# card "Share IP lock" (current/last/history IPs + LOCKED/AUTO/
# CHANGED chips + the mDNS name + Lock/Clear/Try-last-IP/Copy-URLs
# controls + the static-IP how-to note) and its live renderer
# renderShareIp() fed from /health share_ip (v3.5.14 hub payload).
# After patching, run scripts/embed_console.py to refresh the
# CONSOLE_HTML r-string in BOTH advprint.py twins.
# ============================================================
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tool", "unix", "hub", "console.html")


def replace1(text, old, new):
    c = text.count(old)
    if c != 1:
        sys.exit("CONSOLE PATCH FAIL: anchor %d times (want 1): %.90s"
                 % (c, old))
    return text.replace(old, new, 1)


CARD_HTML = r'''          <div class="card" id="shareIpCard">
            <div class="card-h">&#128271; Share IP lock &#8212; survive IP changes <span class="r">v3.5.14 &#183; DHCP can hand this PC a new IP after every reboot &#8212; this card diagnoses it, remembers the last IP and locks a static one</span></div>
            <div class="card-b">
              <div class="lrow"><span class="lk">Share IP now <small>every share URL (LAN, Send, invite, IPP, QRs) advertises this IP</small></span><span class="chip info" id="sipMode">AUTO</span><span class="lv plain" id="sipCurrent"></span><span class="sp"></span><span class="ops"><button class="btn small blue" id="sipCopy">Copy current URLs</button></span></div>
              <div class="lrow"><span class="lk">Last run served <small>persisted in config.json &#8212; compared at every boot ("try last IP")</small></span><span class="chip gray" id="sipLastChip">FIRST RUN</span><span class="lv plain" id="sipLast"></span><span class="sp"></span><span class="ops"></span></div>
              <div class="lrow"><span class="lk">IP-change-proof address <small>add the printer with THIS name once &#8212; it follows IP changes by itself</small></span><span class="chip ok">mDNS</span><span class="lv plain mono" id="sipMdns"></span><span class="sp"></span><span class="ops"><button class="btn small" id="sipMdnsCopy">Copy</button></span></div>
              <div class="lrow"><span class="lk">Served-IP history <small>last 8 &#8212; "back on a previous address" is recognised and old links work again</small></span><span class="chip info">HISTORY</span><span class="lv plain" id="sipHist"></span><span class="sp"></span><span class="ops"></span></div>
              <div class="frow" style="margin-top:8px;margin-bottom:6px;align-items:center;gap:10px;flex-wrap:wrap">
                <span class="chip" id="sipDiagChip">DIAGNOSIS</span>
                <span style="font-size:11.5px;color:var(--ink-2);flex:1;min-width:240px" id="sipVerdict">loading&#8230;</span>
              </div>
              <div class="frow" style="margin-bottom:6px;align-items:center;gap:10px;flex-wrap:wrap">
                <label style="font-size:12px"><b>Lock IP</b> (the static IP of this PC):</label>
                <input class="inp mono" id="sipLockInput" placeholder="e.g. 192.168.1.200 &#8212; empty = auto" style="width:220px">
                <button class="btn small blue" id="sipLockSave">Lock this IP</button>
                <button class="btn small" id="sipLockClear">Clear lock</button>
                <button class="btn small" id="sipRetry">Try last IP</button>
              </div>
              <div class="note"><b>Why shares break after a reboot (v3.5.14):</b> DHCP can give this PC a <b>new IP at every boot</b> &#8212; the Send links, invites and <span class="mono">ipp://IP/ipp/print</span> printers saved on other PCs still point at the OLD address and stop working. Three fixes, best first: (1) <b>static IP / DHCP reservation</b> &#8212; set it once, then lock it here (Windows: Settings &#8594; Network &#8594; Ethernet/Wi-Fi &#8594; IP assignment &#8594; Manual; or reserve the IP in the router). While the locked IP is not on this PC right now, the hub says so and keeps serving on the auto IP instead of advertising a dead address; (2) add the printer by the <b>mDNS name</b> above &#8212; it follows IP changes by itself (phones discover the hub via AirPrint/Mopria anyway); (3) a <b>laptop that moved to another network</b> can never reach a LAN IP from there &#8212; reconnect on the hub's network, or open the console through an extra admin IP (the Console admin access card below). <b>Try last IP</b> re-runs the boot diagnosis NOW and re-announces discovery.</div>
            </div>
          </div>

'''

RENDER_JS = r'''
/* ---- v3.5.14 SHARE IP LOCK - live render of the share-IP card ----
   Fed from /health share_ip (hub v3.5.14): the current advertised IP,
   the persisted last-run IP + verdict (first run / unchanged /
   changed / back on a previous address), the served-IP ring, the
   mDNS name, and the lock state. The "Try last IP" button posts
   /share/ip/retry; the lock input POSTs config share_ip_lock. */
function renderShareIp(){
  var h = (window._lastHealth && window._lastHealth.share_ip) || null;
  var cur = h ? h.current : (BOOT.lan_ip || "127.0.0.1");
  var port = hubPort() || 9235;
  var chip = function(id, txt, cls){
    var e = $(id); if (e){ e.textContent = txt; e.className = "chip " + cls; } };
  var setText = function(id, t){
    var e = $(id); if (e) e.textContent = t; };
  setText("sipCurrent", "http://" + cur + ":" + port +
    "   \u00b7   ipp://" + cur + ":" + port + "/ipp/print");
  if (h && h.lock) {
    chip("sipMode", h.lock_active ? "LOCKED" : "LOCK FALLBACK",
         h.lock_active ? "ok" : "warn");
  } else chip("sipMode", "AUTO", "info");
  var lockInp = $("sipLockInput");
  if (lockInp && document.activeElement !== lockInp && lockInp.dataset.touched !== "1")
    lockInp.value = (h && h.lock) || "";
  /* last-run row: FIRST RUN / SAME / CHANGED */
  var lastIp = h ? (h.last_ip || "") : "";
  if (!lastIp) chip("sipLastChip", "FIRST RUN", "gray");
  else chip("sipLastChip", h.last_run_same ? "SAME" : "CHANGED",
            h.last_run_same ? "ok" : "warn");
  setText("sipLast", lastIp || "no previous run remembered yet");
  setText("sipMdns", (h && h.mdns_name) || "");
  setText("sipHist", (h && h.history && h.history.length)
    ? h.history.join("   \u00b7   ") : "no history yet");
  /* diagnosis row: the readable verdict from the hub */
  if (h && h.changed) chip("sipDiagChip", "IP CHANGED", "warn");
  else chip("sipDiagChip", "OK", "ok");
  setText("sipVerdict", (h && h.verdict) || "loading\u2026");
  /* the four controls - bound once (idempotent onclick assignment) */
  var copyBtn = $("sipCopy");
  if (copyBtn && !copyBtn.dataset.bound) {
    copyBtn.dataset.bound = "1";
    copyBtn.onclick = function(){
      copyText("http://" + cur + ":" + port, copyBtn);
      toast("Copied the CURRENT share URLs - paste them on the other PC"
        + (h && h.changed ? " (their old link pointed at " + h.changed_from
        + ")" : ""), "ok");
    };
  }
  var mdnsBtn = $("sipMdnsCopy");
  if (mdnsBtn && !mdnsBtn.dataset.bound) {
    mdnsBtn.dataset.bound = "1";
    mdnsBtn.onclick = function(){
      copyText(h ? h.mdns_name : "", mdnsBtn);
      toast("mDNS name copied - add the printer with it and it follows"
            + " IP changes by itself", "ok");
    };
  }
  var saveBtn = $("sipLockSave");
  if (saveBtn && !saveBtn.dataset.bound) {
    saveBtn.dataset.bound = "1";
    saveBtn.onclick = function(){
      var inp = $("sipLockInput");
      var v = (inp ? inp.value : "").trim();
      api("/config", { method: "POST", body: { share_ip_lock: v } })
        .then(function(){
          if (inp) inp.dataset.touched = "";
          toast(v ? ("Share IP LOCKED to " + v + " - every share URL now"
                     + " advertises it (keep the static IP set on this"
                     + " PC or a DHCP reservation in the router)")
                  : "Lock cleared - the hub advertises the auto IP again",
                "ok");
          poll(); })
        .catch(function(e){ toast(e.message, "err"); });
    };
  }
  var clearBtn = $("sipLockClear");
  if (clearBtn && !clearBtn.dataset.bound) {
    clearBtn.dataset.bound = "1";
    clearBtn.onclick = function(){
      var inp = $("sipLockInput");
      api("/config", { method: "POST", body: { share_ip_lock: "" } })
        .then(function(){
          if (inp){ inp.value = ""; inp.dataset.touched = ""; }
          toast("Lock cleared - the hub follows the network IP again",
                "warn");
          poll(); })
        .catch(function(e){ toast(e.message, "err"); });
    };
  }
  var retryBtn = $("sipRetry");
  if (retryBtn && !retryBtn.dataset.bound) {
    retryBtn.dataset.bound = "1";
    retryBtn.onclick = function(){
      api("/share/ip/retry", { method: "POST", body: {} })
        .then(function(r){
          var s = (r && r.share_ip) || {};
          toast("Try last IP done - " + (s.verdict || "diagnosis refreshed"),
                s.changed ? "warn" : "ok");
          poll(); })
        .catch(function(e){ toast(e.message, "err"); });
    };
  }
  var inp2 = $("sipLockInput");
  if (inp2 && !inp2.dataset.bound) {
    inp2.dataset.bound = "1";
    inp2.addEventListener("input", function(){ inp2.dataset.touched = "1"; });
  }
}
'''


def patch(text):
    # 1. the card: before the Allowed IPs card
    anchor = ('          <div class="card">\n'
              '            <div class="card-h">&#128274; Allowed IPs '
              '&#8212; who may reach this hub')
    text = replace1(text, anchor, CARD_HTML + anchor)

    # 2. the renderer function: before renderAcl
    text = replace1(
        text,
        "function renderAcl(){",
        RENDER_JS + "\nfunction renderAcl(){")

    # 3. the call: at the end of renderLanRows
    text = replace1(
        text,
        "  renderAcl();\n"
        "  renderUiAdmin();   /* v3.5.6: the Console admin access card */\n"
        "}",
        "  renderShareIp();   /* v3.5.14: the Share IP lock card */\n"
        "  renderAcl();\n"
        "  renderUiAdmin();   /* v3.5.6: the Console admin access card */\n"
        "}")
    return text


def main():
    src = open(SRC, encoding="utf-8").read()
    out = patch(src)
    for probe in ('id="shareIpCard"', 'id="sipMode"', 'id="sipCurrent"',
                  'id="sipLastChip"', 'id="sipMdns"', 'id="sipHist"',
                  'id="sipDiagChip"', 'id="sipVerdict"', 'id="sipLockInput"',
                  'id="sipLockSave"', 'id="sipLockClear"', 'id="sipRetry"',
                  'function renderShareIp(', 'renderShareIp();',
                  "/share/ip/retry"):
        c = out.count(probe)
        print("  probe %-28s x%d" % (probe, c))
        if c == 0:
            sys.exit("CONSOLE PATCH FAIL: probe missing: %s" % probe)
    with open(SRC, "w", encoding="utf-8") as fh:
        fh.write(out)
    print("patch_3514_console: OK - console.html %d bytes" % len(out))


if __name__ == "__main__":
    main()
