#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - patch 3.5.30 THE CONSOLE (LAN peers card)
# Edits tool/unix/hub/console.html (the ONE UI source):
#   - the Peer PCs card becomes a REAL manager: #peer= hand-off bar,
#     manual add (URL + optional token), live list with versions +
#     one-click Remove - through the new tokened REST
#     (GET/POST /api/peers + POST /api/peers/remove),
#   - a #peer=<url> hash opens the LAN tab with the one-click bar.
# run scripts/embed_console.py AFTER the extension patch to re-embed
# this console into both hub twins (it also refreshes EXT_ZIP_B64).
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "tool", "unix", "hub", "console.html")

CARD_OLD = '''              <b>Advanced:</b> add fixed peer PCs (<span class="mono">"peer_hubs"</span>) in <span class="mono">config.json</span> — see Docs.
              <div class="note" style="margin-top:10px;margin-bottom:0">No fixed peers yet — every connection so far came from invite links. Fixed peers survive hub restarts without re-inviting.</div>'''

CARD_NEW = '''              <div class="note" id="peerHandoff" style="display:none;margin-top:10px;margin-bottom:0">
                Add <b class="mono" id="peerHandoffUrl"></b> as a LAN print peer? It is saved in <span class="mono">"peer_hubs"</span> and survives hub restarts.
                <div style="margin-top:8px"><button class="btn small blue" id="peerHandoffAdd">&#128279; Add LAN print peer</button> <button class="btn small" id="peerHandoffHide">Not now</button></div>
              </div>
              <div style="display:flex;gap:6px;margin-top:10px;flex-wrap:wrap">
                <input class="inp mono" id="peerAddUrl" style="flex:1;min-width:220px" placeholder="http://192.168.1.50:9235" spellcheck="false">
                <input class="inp mono" id="peerAddToken" style="flex:1;min-width:160px" placeholder="that hub's token (optional)" spellcheck="false" autocomplete="off">
                <button class="btn small blue" id="peerAddBtn">Add peer</button>
              </div>
              <div id="peerList" style="margin-top:10px"></div>
              <div class="note" style="margin-top:10px;margin-bottom:0">Fixed peers (<span class="mono">"peer_hubs"</span> in config.json) survive hub restarts without re-inviting; the invite link above still connects a PC in one click.</div>'''

TAIL_ANCHOR = '''})();
</script>
</body>
</html>'''

PEER_SCRIPT = '''})();
</script>
<script>
/* ========= v3.5.30 THE LAN PEERS CARD + #peer= hand-off ==========
 * The Peer PCs card is now a REAL manager: add a fixed peer by URL
 * (+ optional token), see the live list with versions, remove with
 * one click - through the new tokened REST: GET/POST /api/peers +
 * POST /api/peers/remove. A #peer=<url> hash (from the /connect
 * page's "Add as a LAN print peer" button opened on the OTHER PC)
 * lands in the LAN tab with the one-click Add bar. */
(function apPeerCard(){
  function showHandoff(url){
    var bar = $("peerHandoff"); if (!bar) return;
    $("peerHandoffUrl").textContent = url;
    bar.style.display = "block";
    bar.dataset.url = url;
  }
  async function addPeer(url, token){
    var body = { url: url };
    if (token) body.token = token;
    await api("/api/peers", { method: "POST", body: body });
    toast("Peer added: " + url, "ok");
    loadPeerList();
  }
  async function loadPeerList(){
    var box = $("peerList"); if (!box) return;
    try {
      var d = await api("/api/peers");
      var peers = (d && d.peers) || [];
      if (!peers.length) {
        box.innerHTML = '<div class="note" style="margin:0">No fixed peers yet — every connection so far came from invite links. Fixed peers survive hub restarts without re-inviting.</div>';
        return;
      }
      box.innerHTML = peers.map(function(p, i){
        return '<div class="lrow"><span class="lk"><b>' + esc(p.name || p.url) +
          '</b> <span class="mono">' + esc(p.url || "") + '</span>' +
          (p.version ? ' <span class="chip ok">v' + esc(p.version) + '</span>' : '') +
          '</span><span class="sp"></span><span class="ops">' +
          '<button class="btn small" data-peer-remove="' + i + '">Remove</button></span></div>';
      }).join("");
    } catch (e) {
      box.innerHTML = '<div class="note" style="margin:0">/api/peers: ' +
        esc(String(e.message || e)) + '</div>';
    }
  }
  document.addEventListener("click", async function(e){
    var b = e.target.closest && e.target.closest("[data-peer-remove]");
    if (!b) return;
    var i = parseInt(b.getAttribute("data-peer-remove"), 10);
    try {
      var d = await api("/api/peers");
      var p = (d && d.peers || [])[i];
      if (p && p.url) {
        await api("/api/peers/remove", { method: "POST", body: { url: p.url } });
        toast("Peer removed", "ok");
        loadPeerList();
      }
    } catch (err) { toast("Remove failed: " + String(err.message || err), "err"); }
  });
  var ab = $("peerAddBtn");
  if (ab) ab.addEventListener("click", async function(){
    var u = ($("peerAddUrl").value || "").trim();
    if (!u) { toast("Type the peer hub's address first (http://ip:9235)", "err"); return; }
    try { await addPeer(u, ($("peerAddToken").value || "").trim()); }
    catch (err) { toast("Add failed: " + String(err.message || err), "err"); }
  });
  var ha = $("peerHandoffAdd");
  if (ha) ha.addEventListener("click", async function(){
    var url = (($("peerHandoff") || {}).dataset || {}).url || "";
    url = url.trim();
    if (!url) return;
    try { await addPeer(url, ""); $("peerHandoff").style.display = "none"; }
    catch (err) { toast("Add failed: " + String(err.message || err), "err"); }
  });
  var hn = $("peerHandoffHide");
  if (hn) hn.addEventListener("click", function(){
    var bar = $("peerHandoff"); if (bar) bar.style.display = "none";
  });
  function checkHash(){
    try {
      var m = location.hash.match(/peer=([^&]+)/);
      if (!m) return false;
      var url = decodeURIComponent(m[1]);
      if (!/^https?:\\/\\//i.test(url)) return false;
      showHandoff(url);
      return true;
    } catch (_) { return false; }
  }
  window.addEventListener("hashchange", function(){
    if (checkHash()) showTab("lan");
  });
  if (checkHash() && !location.hash.match(/tab=/)) showTab("lan");
  loadPeerList();
})();
</script>
</body>
</html>'''


def main():
    print("== patch 3.5.30 THE CONSOLE ==")
    t = io.open(SRC, encoding="utf-8").read()
    n = t.count(CARD_OLD)
    assert n == 1, "Peer PCs card anchor: %d hits" % n
    t = t.replace(CARD_OLD, CARD_NEW, 1)
    print("  Peer PCs card (hand-off + add + list)  ok")
    n = t.count(TAIL_ANCHOR)
    assert n == 1, "console tail anchor: %d hits" % n
    t = t.replace(TAIL_ANCHOR, PEER_SCRIPT, 1)
    print("  LAN peers script block                 ok")
    io.open(SRC, "w", encoding="utf-8", newline="").write(t)
    print("== console patch done (%s) ==" % SRC)
    return 0


if __name__ == "__main__":
    sys.exit(main())
