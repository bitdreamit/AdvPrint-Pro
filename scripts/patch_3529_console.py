#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.29 THE SIMPLE CONNECT - console patch.
# tool/unix/hub/console.html (the ONE UI source; embed_console.py
# writes it into both engine twins afterwards):
#   1. NEW Connections card FIRST on the Fleet tab (every role):
#      the extensions + PCs paired with THIS hub, ONLINE chips,
#      Remove buttons - the "hub shows the list" surface.
#   2. the old Connected PCs card stays for the central role as
#      the full-column detail table (renamed).
#   3. loadFleetData() fetches /fleet/nodes on EVERY role.
#   4. renderFleet() fills the Connections table + count chip and
#      the sidebar Fleet chip shows the count on standalone too.
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CON = os.path.join(ROOT, "tool", "unix", "hub", "console.html")

CARD_OLD = '''          <div class="card" id="fleetRoles">'''

CARD_NEW = '''          <!-- v3.5.29 THE SIMPLE CONNECT: the hub shows WHO is
               connected - extensions + PCs paired with THIS hub (the
               token IS the approval, so a pair appears here instantly
               on EVERY role, standalone included) -->
          <div class="card" id="fleetConnectCard">
            <div class="card-h">&#128279; Connections <span class="r" id="connCount">0 connected</span></div>
            <div class="card-b">
              <table class="tbl" style="width:100%">
                <thead><tr><th>Extension / PC</th><th>Address</th><th>Version</th><th>Last seen</th><th>State</th><th></th></tr></thead>
                <tbody id="connTbl"></tbody>
              </table>
              <p style="font-size:12.5px;color:var(--muted);margin:8px 0 0"><b>Simple connect:</b> on the OTHER PC open the AdvPrint extension &rarr; <b>Setup</b> &rarr; paste this hub's address <b>http://&lt;this-pc-ip&gt;:9235</b> + the hub token (the <b>Token</b> chip in the top bar) &rarr; <b>Connect</b>. It appears here the moment it pairs and prints through this hub instantly - no join link, no role switch.</p>
            </div>
          </div>

          <div class="card" id="fleetRoles">'''

NODES_OLD = '''          <div class="card" data-mode="central">
            <div class="card-h">&#128101; Connected PCs <span class="r" id="fleetNodesCount">0 connected</span></div>'''

NODES_NEW = '''          <div class="card" data-mode="central">
            <div class="card-h">&#128101; Fleet detail — full columns + approval <span class="r" id="fleetNodesCount">0 connected</span></div>'''

FETCH_OLD = '''  var p1 = (role === "central")
    ? api("/fleet/nodes")
        .then(function(j){ _fleetNodes = j.nodes || []; })
        .catch(function(){ _fleetNodes = []; })
    : Promise.resolve();'''

FETCH_NEW = '''  /* v3.5.29 THE SIMPLE CONNECT: /fleet/nodes answers on EVERY role
   * now - the Connections card lists the extensions + PCs paired
   * with THIS hub whether it is standalone, central or a node. */
  var p1 = api("/fleet/nodes")
    .then(function(j){ _fleetNodes = j.nodes || []; })
    .catch(function(){ _fleetNodes = []; });'''

COUNT_OLD = '''  var pn = document.getElementById("fleetPendingNote");'''

COUNT_NEW = '''  /* v3.5.29 THE SIMPLE CONNECT: the Connections card (every role) */
  var cc = document.getElementById("connCount");
  if (cc) cc.textContent = ((_fleetNodes || []).length + " connected");
  var ct = document.getElementById("connTbl");
  if (ct) {
    qsa("tr", ct).forEach(function(tr){
      if (tr.querySelector("td")) tr.remove(); });
    (_fleetNodes || []).forEach(function(n){
      var tr = document.createElement("tr");
      var seen = (n.online
        ? '<span class="chip ok">ONLINE</span>'
        : esc(n.age_s >= 3600
              ? Math.round(n.age_s / 3600) + " h ago"
              : Math.max(1, Math.round(n.age_s / 60)) + " min ago"));
      var state = n.approved
        ? '<span class="chip ok">CONNECTED</span>'
        : '<span class="chip warn">PENDING</span>';
      var acts = (n.approved ? "" : '<button class="btn small blue" '
          + 'data-fleetapprove="' + esc(n.node_id) + '">Approve</button> ')
        + '<button class="btn small danger" data-fleetdel="'
        + esc(n.node_id) + '">Remove</button>';
      tr.innerHTML = "<td><b>" + esc(n.name || "?") + "</b></td>"
        + '<td class="mono">' + esc((n.ip || "?") + ":" + (n.port || ""))
        + "</td>"
        + "<td>" + esc(n.version || "?") + "</td>"
        + "<td>" + seen + "</td>"
        + "<td>" + state + "</td>"
        + "<td>" + acts + "</td>";
      ct.appendChild(tr);
    });
    if (!(_fleetNodes || []).length) {
      var tr = document.createElement("tr");
      tr.innerHTML = "<td>no connections yet</td><td>\\u2014</td>"
        + "<td>\\u2014</td>"
        + "<td>on the other PC: extension &rarr; Setup &rarr; this"
        + " hub's address + token &rarr; Connect</td>"
        + "<td>\\u2014</td><td></td>";
      ct.appendChild(tr);
    }
  }
  var pn = document.getElementById("fleetPendingNote");'''

CHIP_OLD = '''    } else { fc.textContent = ""; fc.className = "cnt"; }'''

CHIP_NEW = '''    } else {
      /* v3.5.29: a standalone hub lists its own connections too */
      fc.textContent = ((_fleetNodes || []).length
                        ? String(_fleetNodes.length) : "");
      fc.className = "cnt";
    }'''


def rep(old, new):
    t = io.open(CON, encoding="utf-8").read()
    n = t.count(old)
    assert n == 1, "console: %d x %r" % (n, old[:70])
    t = t.replace(old, new, 1)
    io.open(CON, "w", encoding="utf-8").write(t)


def main():
    print("== patch 3.5.29 THE SIMPLE CONNECT (console) ==")
    rep(CARD_OLD, CARD_NEW)
    rep(NODES_OLD, NODES_NEW)
    rep(FETCH_OLD, FETCH_NEW)
    rep(COUNT_OLD, COUNT_NEW)
    rep(CHIP_OLD, CHIP_NEW)
    print("  console.html: 5 patches OK")
    t = io.open(CON, encoding="utf-8").read()
    for marker in ("fleetConnectCard", 'id="connTbl"', 'id="connCount"',
                   "Simple connect:", "EVERY role"):
        assert marker in t, "missing marker %r" % marker
    print("  markers verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
