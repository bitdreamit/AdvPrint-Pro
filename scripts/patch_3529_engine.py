#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.29 THE SIMPLE CONNECT - engine patch.
# Applies the SAME asserted replaces to BOTH advprint.py twins
# (unix hub + windows portable - kept byte-identical):
#   1. "/connect/status" joins MGMT_OPEN_GET_EXACT
#   2. "/connect/pair"   joins MGMT_OPEN_POST_EXACT
#   3. the POST /connect/pair dispatch (ONE pairing call: the
#      extension's ip:port + token handshake - token IS the
#      approval, the extension lands in the node registry so
#      the console Connections card lists it on EVERY role)
#   4. the GET /connect/status dispatch (status probe for the
#      popup's fast refresh)
#   5. GET /fleet/nodes answers on EVERY role (the Connections
#      card lives on a standalone hub too)
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

TWINS = [
    os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
    os.path.join(ROOT, "tool", "windows", "portable", "hub", "advprint.py"),
]

PAIR_BLOCK = '''        # ---- v3.5.29 THE SIMPLE CONNECT ---------------------------------
        # ONE pairing call for the extension: the popup's Connect sends
        # {ext_id, name, version} + the hub token; the hub answers with
        # its name / version / default printer AND lists the extension
        # in its registry - the console Connections card shows it on
        # EVERY role (standalone or central). The token IS the approval:
        # no role juggling, no join link, no PENDING friction on the
        # simple path (fleet_approve keeps governing PC nodes' history
        # merge + the premium fleet controls stay exactly as they are).
        if route == "/connect/pair":
            given = self.headers.get("X-AdvPrint-Token") or \\
                str((body or {}).get("token") or "")
            if not given or not hmac.compare_digest(
                    str(given), str(CFG["token"])):
                db_audit("connect.pair_denied", ip=self._client_ip(),
                         details="wrong pairing token (SIMPLE CONNECT)")
                return self._send(401, {
                    "ok": False,
                    "error": "wrong pairing token - open the hub console"
                             " on THAT PC and copy the hub token"
                             " (top-right Token chip)"})
            b = body or {}
            nid = str(b.get("ext_id") or "").strip()
            if not re.fullmatch(r"[0-9a-f]{8,32}", nid):
                nid = hashlib.sha1(
                    ("%s|%s" % (self._client_ip(),
                                str(b.get("name") or ""))).encode(
                                    "utf-8")).hexdigest()[:16]
            nm = re.sub(r"[<>\\x00-\\x1f]", "",
                        str(b.get("name") or "").strip())
            nm = ("Extension \\u00b7 " + (nm[:48] or "printer client"))
            try:
                _dp = str(default_printer_cached() or "")
            except Exception:
                _dp = ""
            try:
                _cnt = len(list_printers_cached() or [])
            except Exception:
                _cnt = 0
            try:
                db_fleet_upsert_node(nid, nm, self._client_ip(), 0,
                                     str(b.get("version") or "")[:24],
                                     approved=1)
            except Exception:
                pass
            db_audit("connect.pair", actor="lan", ip=self._client_ip(),
                     details="extension '%s' paired with this hub"
                             % nm[:60])
            db_fleet_audit("connect.pair", node_id=nid, node_name=nm,
                           ip=self._client_ip(),
                           details="extension paired (SIMPLE CONNECT)")
            return self._send(200, {
                "ok": True, "approved": True,
                "hub_name": fleet_node_name(),
                "hub_version": VERSION,
                "hub_url": "http://%s:%d" % (printer_ip(),
                                             int(CFG.get("port", 9235)
                                                 or 0)),
                "role": fleet_role(),
                "default_printer": _dp,
                "printers_count": _cnt,
                "central": fleet_central_info()})

'''

STATUS_BLOCK = '''        # ---- v3.5.29 THE SIMPLE CONNECT: the status probe ---------------
        # the same one token, a read-only answer: the popup's fast
        # refresh and the options page check the hub WITHOUT a print
        # surface call. (GET, so plain browser navigation works too.)
        if route == "/connect/status":
            given = self.headers.get("X-AdvPrint-Token") or qt
            if not given or not hmac.compare_digest(
                    str(given), str(CFG["token"])):
                return self._send(401, {
                    "ok": False,
                    "error": "wrong pairing token - copy the hub token"
                             " from that PC's console (Token chip)"})
            try:
                _dp = str(default_printer_cached() or "")
            except Exception:
                _dp = ""
            try:
                _cnt = len(list_printers_cached() or [])
            except Exception:
                _cnt = 0
            return self._send(200, {
                "ok": True,
                "hub_name": fleet_node_name(),
                "hub_version": VERSION,
                "hub_url": "http://%s:%d" % (printer_ip(),
                                             int(CFG.get("port", 9235)
                                                 or 0)),
                "role": fleet_role(),
                "default_printer": _dp,
                "printers_count": _cnt,
                "central": fleet_central_info()})

'''

ANCHOR_POST = '''        err = self._origin_error()
        if err:
            return self._send(err[0], {"ok": False, "error": err[1]})
        # v2.9.0 PHONE AUTH FIX: the /send portal is a plain BROWSER page'''

ANCHOR_GET = '''            return self._send(200, health_snapshot())

        # ---- v3.0.7 SELF-HOST extension server (OPEN endpoints:'''

ANCHOR_GETSET = '''    "/health",      # extension + child PCs poll it'''

ANCHOR_POSTSET = '''    "/print",           # THE print API'''

ANCHOR_NODES_OLD = '''        if route == "/fleet/nodes":
            if fleet_role() != "central":
                return self._send(400, {
                    "ok": False,
                    "error": "this hub is not the central hub"
                             " (Console > Fleet > make this the"
                             " central hub)"})
            nodes = db_fleet_nodes()'''

ANCHOR_NODES_NEW = '''        if route == "/fleet/nodes":
            # v3.5.29 THE SIMPLE CONNECT: the Connections card lives on
            # EVERY hub now (a standalone hub still lists the extensions
            # + PCs paired with IT) - the central-only gate is gone and
            # the join link stays available for the fleet upgrade path.
            nodes = db_fleet_nodes()'''


def rep(path, old, new):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(old)
    assert n == 1, "%s: %d x %r" % (os.path.basename(path), n, old[:70])
    t = t.replace(old, new, 1)
    io.open(path, "w", encoding="utf-8").write(t)


def rep_get(path):
    """The /connect/status route lands AFTER the /health block's return
    (never inside its body - the v1 patch put it under the health `if`
    and py_compile caught the empty-body IndentationError)."""
    t = io.open(path, encoding="utf-8").read()
    old = ANCHOR_GET
    assert t.count(old) == 1, "GET anchor x%d" % t.count(old)
    head = "            return self._send(200, health_snapshot())\n\n"
    tail = "        # ---- v3.0.7 SELF-HOST extension server (OPEN endpoints:"
    new = head + STATUS_BLOCK + tail
    t = t.replace(old, new, 1)
    io.open(path, "w", encoding="utf-8").write(t)


def main():
    print("== patch 3.5.29 THE SIMPLE CONNECT (engine twins) ==")
    for p in TWINS:
        rep(p, ANCHOR_GETSET,
            ANCHOR_GETSET + '''
    "/connect/status",  # v3.5.29 THE SIMPLE CONNECT: the extension's
                        # one-token status probe (the token IS the auth)''')
        rep(p, ANCHOR_POSTSET,
            ANCHOR_POSTSET + '''
    "/connect/pair",    # v3.5.29 THE SIMPLE CONNECT: ONE pairing call -
                        # the extension's ip:port + token handshake
                        # (token-checked; feeds ONLY the node registry)''')
        rep(p, ANCHOR_POST, PAIR_BLOCK + ANCHOR_POST)
        rep_get(p)
        rep(p, ANCHOR_NODES_OLD, ANCHOR_NODES_NEW)
        print("  %-46s ok" % os.path.relpath(p, ROOT))
    # the twins must stay byte-identical
    a = io.open(TWINS[0], "rb").read()
    b = io.open(TWINS[1], "rb").read()
    assert a == b, "twins diverged!"
    print("  twins byte-identical: OK (%d bytes)" % len(a))
    import py_compile
    for p in TWINS:
        py_compile.compile(p, doraise=True)
    print("  py_compile: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
