#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - patch 3.5.30 THE ENGINE (hub side)
# Applies the v3.5.30 feature edits to BOTH hub twins
# (tool/unix/hub/advprint.py + tool/windows/portable/hub/advprint.py,
#  byte-identical after this patch):
#   1. THE DATA FOLDER MOVE - _data_dir_default() (Windows:
#      %LOCALAPPDATA%\AdvPrintPro, Unix: ~/.advprint-pro, the
#      ADVPRINT_DATA / PRINTHUB_DATA env override still wins) +
#      _migrate_legacy() - the one-time marker-gated copy of the old
#      ~/.advprint folder so tokens, pairings, printers and history
#      survive the upgrade (old folder stays as a backup),
#   2. THE PRINTTO BACKEND - _win_printto(): when SumatraPDF is not
#      found on Windows the hub silent-prints through the shell
#      "printto" verb (ShellExecuteW) instead of dying,
#   3. THE LAN PEERS REST - GET/POST /api/peers + POST
#      /api/peers/remove (tokened like every management route; dedupe
#      by normalized URL; live /health probe fills name/version),
#   4. the "/" endpoint index lists the new routes.
# The version surfaces are moved by bump_3530.py - this file only
# touches behavior, exactly like patch_3529_engine.py did.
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

# ------------------------------------------------------------
def rep(path, old, new, count=1):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(old)
    if n < count:
        print("FAIL %s: %d x anchor %r" % (path, n, old[:70]))
        return False
    t = t.replace(old, new, count)
    io.open(path, "w", encoding="utf-8", newline="").write(t)
    print("  %-52s ok" % os.path.relpath(path, ROOT))
    return True


DATA_DIR_FN = '''def _data_dir_default():
    """v3.5.30 THE DATA FOLDER MOVE: the canonical data folder stays in
    the user profile but OUTSIDE the old tool folder -
      Windows:   %LOCALAPPDATA%\\AdvPrintPro   (a service account
                 without LOCALAPPDATA falls back to the old
                 ~\\.advprint so nothing is invented)
      Unix:      ~/.advprint-pro
    ADVPRINT_DATA / PRINTHUB_DATA still win (set by the service
    installer, the portable tool or the owner by hand). The old
    folder is copied once by _migrate_legacy() - see below."""
    if os.name == "nt":
        la = os.environ.get("LOCALAPPDATA")
        if la:
            return os.path.join(la, "AdvPrintPro")
        return os.path.join(os.path.expanduser("~"), ".advprint")
    return os.path.join(os.path.expanduser("~"), ".advprint-pro")

'''

MIGRATE_FN = '''def _migrate_legacy():
    """v3.5.30 THE DATA FOLDER MOVE (one-time): copies the OLD default
    folder ~/.advprint (Windows: ~\\.advprint) into the new canonical
    folder (%LOCALAPPDATA%\\AdvPrintPro / ~/.advprint-pro) so tokens,
    pairings, printers, history.db and logs survive the upgrade.
    Runs only when the NEW folder does not exist yet and no explicit
    ADVPRINT_DATA / PRINTHUB_DATA is set (a folder the owner picked by
    hand is never touched). The old folder stays as a backup; the
    .migrated-3530 marker keeps the copy one-time even if the new
    folder is deleted later by mistake."""
    try:
        new_dir = CFG["data_dir"]
        old_dir = os.path.join(os.path.expanduser("~"), ".advprint")
        if os.environ.get("ADVPRINT_DATA") or \\
                os.environ.get("PRINTHUB_DATA"):
            return                      # explicit env folder - respect it
        if os.path.normpath(new_dir) == os.path.normpath(old_dir):
            return                      # still on the old default
        if os.path.isdir(new_dir):
            return
        if not os.path.isdir(old_dir):
            return                      # fresh install - nothing to move
        marker = os.path.join(os.path.expanduser("~"),
                              ".advprint-migrated-3530")
        if os.path.isfile(marker):
            return
        import shutil
        shutil.copytree(old_dir, new_dir)
        ensure_dirs()
        with open(marker, "w", encoding="utf-8") as f:
            f.write("v3.5.30 data folder copied %s -> %s\\n"
                    % (old_dir, new_dir))
        log("[MIGRATE] data folder %s -> %s (v3.5.30 - old folder kept "
            "as backup)" % (old_dir, new_dir))
    except Exception as e:          # never block startup on migration
        log("[MIGRATE] 3530 skipped: %r" % (e,))


'''

PRINTTO_FN = '''def _win_printto(path, printer):
    """v3.5.30 THE PRINTTO BACKEND - Windows silent printing WITHOUT
    SumatraPDF: ShellExecuteW(0, "printto", <file>, '"<printer>"',
    None, SW_HIDE). The shell routes the document to the app that
    registered the printto verb for the file type (Adobe Reader /
    Edge / any installed PDF handler) - the call returns immediately
    and the document prints in the background, silently. Used as the
    FALLBACK when find_sumatra() comes up empty, so a PC without
    SumatraPDF still prints instead of dying with the install hint.
    Returns True when the shell accepted the call (rc > 32)."""
    try:
        import ctypes
        params = ('"%s"' % printer) if printer else None
        rc = ctypes.windll.shell32.ShellExecuteW(
            0, "printto", path, params, None, 0)
        if rc and rc > 32:
            log("[PRINT] ShellExecuteW printto -> %s (%s)"
                % (printer or "OS default", os.path.basename(path)))
            return True
        log("[PRINT] printto refused (rc=%s) - no printto handler "
            "registered for this file type" % rc)
    except Exception as e:
        log("[PRINT] printto failed: %r" % (e,))
    return False


'''

PEERS_ROUTES = '''        if route == "/api/peers":
            # v3.5.30 THE LAN PEERS REST: the peer registry under the
            # stable /api/* name - GET answers the same live probe as
            # /peers, POST {"url": "http://ip:9235", "token": "optional",
            # "name": "optional"} adds a FIXED peer (deduped by URL, a
            # live /health probe fills name + version, never blocks the
            # save). The generic POST auth above already checked the
            # token - peer_hubs is management state.
            try:
                u_peers = urlparse(str((body or {}).get("url") or ""))
            except (ValueError, AttributeError):
                u_peers = None
            if not u_peers or u_peers.scheme not in ("http", "https") \\
                    or not u_peers.netloc:
                return self._send(400, {
                    "ok": False,
                    "error": "POST /api/peers needs {\\"url\\": "
                             "\\"http://ip:9235\\"} (scheme + host required)"})
            norm = "%s://%s" % (u_peers.scheme, u_peers.netloc)
            peers = [p for p in (CFG.get("peer_hubs") or [])
                     if _peer_url_norm(p.get("url"))
                     != _peer_url_norm(norm)]
            entry = {"url": norm}
            if (body or {}).get("token"):
                entry["token"] = str(body["token"])[:200]
            entry["name"] = str((body or {}).get("name")
                                or u_peers.hostname or norm)[:60]
            try:
                req = urllib.request.Request(
                    norm + "/health",
                    headers={"User-Agent": "AdvPrintPro/%s" % VERSION})
                with urllib.request.urlopen(req, timeout=3) as r:
                    d = json.loads(r.read().decode("utf-8", "replace"))
                if d.get("version"):
                    entry["version"] = str(d["version"])[:20]
                if d.get("host") and not (body or {}).get("name"):
                    entry["name"] = str(d["host"])[:60]
            except Exception:
                pass                  # offline peer - saved anyway
            peers.append(entry)
            CFG["peer_hubs"] = peers
            write_config_file({k: CFG[k] for k in CONFIG_KEYS})
            _PEER_CACHE["t"] = 0.0    # force a fresh probe
            db_audit("peer.added", actor="api", ip=self._client_ip(),
                     details="peer added via /api/peers: %s" % norm)
            log("[PEER] added via /api/peers: %s" % norm)
            return self._send(200, {"ok": True, "peers": probe_peers()})

        if route == "/api/peers/remove":
            # v3.5.30 ditto: POST {"url": "http://ip:9235"} removes the
            # fixed peer (the URL is compared NORMALIZED - trailing
            # slashes and host case do not matter).
            try:
                u_peers = urlparse(str((body or {}).get("url") or ""))
            except (ValueError, AttributeError):
                u_peers = None
            if not u_peers or not u_peers.netloc:
                return self._send(400, {
                    "ok": False,
                    "error": "POST /api/peers/remove needs {\\"url\\": "
                             "\\"http://ip:9235\\"}"})
            norm = "%s://%s" % (u_peers.scheme, u_peers.netloc)
            peers = [p for p in (CFG.get("peer_hubs") or [])
                     if _peer_url_norm(p.get("url"))
                     != _peer_url_norm(norm)]
            removed = len(CFG.get("peer_hubs") or []) - len(peers)
            CFG["peer_hubs"] = peers
            write_config_file({k: CFG[k] for k in CONFIG_KEYS})
            _PEER_CACHE["t"] = 0.0
            db_audit("peer.removed", actor="api", ip=self._client_ip(),
                     details="peer removed via /api/peers/remove: %s"
                             % norm)
            return self._send(200, {"ok": True, "removed": removed,
                                    "peers": probe_peers()})

'''

INDEX_LINE_OLD = '''                              " /ipp/print (v2.9 IPP network printer),"
                              " /restart (POST) - v2.8/v2.8.1/v2.9"],'''
INDEX_LINE_NEW = '''                              " /ipp/print (v2.9 IPP network printer),"
                              " /api/peers (GET/POST) + /api/peers/remove"
                              " (POST - v3.5.30 THE LAN PEERS REST),"
                              " /restart (POST) - v2.8/v2.8.1/v2.9"],'''


def main():
    print("== patch 3.5.30 THE ENGINE (hub) ==")
    for p in TWINS:
        if not os.path.isfile(p):
            print("FAIL missing hub twin: %s" % p)
            return 1
        print("-- %s" % os.path.relpath(p, ROOT))
        # 1. the data folder: _data_dir_default() before the CFG block
        if not rep(p,
                   "    return v\n\n"
                   "# ------------------------------------------------------------\n"
                   "# Configuration:  defaults <- config.json <- environment variables\n",
                   "    return v\n\n"
                   + DATA_DIR_FN +
                   "# ------------------------------------------------------------\n"
                   "# Configuration:  defaults <- config.json <- environment variables\n"):
            return 1
        # 2. CFG uses it (env still wins inside _env("DATA", ...))
        if not rep(p,
                   '    "data_dir": _env(\n'
                   '        "DATA",\n'
                   '        os.path.join(os.path.expanduser("~"), ".advprint")),\n',
                   '    "data_dir": _env("DATA", _data_dir_default()),\n'):
            return 1
        # 3. _migrate_legacy() sits right after migrate_legacy_data_dir()
        if not rep(p,
                   '    except Exception as e:          # never block startup on migration\n'
                   '        log("[MIGRATE] skipped: %r" % (e,))\n'
                   '\n'
                   '\n'
                   'def fastprint_migrate():\n',
                   '    except Exception as e:          # never block startup on migration\n'
                   '        log("[MIGRATE] skipped: %r" % (e,))\n'
                   '\n'
                   '\n'
                   + MIGRATE_FN +
                   'def fastprint_migrate():\n'):
            return 1
        # 4. init_config wires the one-time copy
        if not rep(p,
                   '    global DEFAULT_TOKEN_WARNING\n'
                   '    migrate_legacy_data_dir()\n'
                   '    ensure_dirs()\n',
                   '    global DEFAULT_TOKEN_WARNING\n'
                   '    migrate_legacy_data_dir()\n'
                   '    _migrate_legacy()\n'
                   '    ensure_dirs()\n'):
            return 1
        # 5. the printto backend helper before print_file
        if not rep(p,
                   'def print_file(path, kind="a4", printer="", copies=1, job_id=None,\n',
                   PRINTTO_FN +
                   'def print_file(path, kind="a4", printer="", copies=1, job_id=None,\n'):
            return 1
        # 6. print_file: SumatraPDF missing -> printto fallback
        if not rep(p,
                   '        if IS_WIN:\n'
                   '            sumatra = find_sumatra()\n'
                   '            if not sumatra:\n'
                   '                raise RuntimeError(\n'
                   '                    "SumatraPDF not found. Install it first: %s" % SUMATRA_HINT)\n',
                   '        if IS_WIN:\n'
                   '            sumatra = find_sumatra()\n'
                   '            if not sumatra:\n'
                   '                # v3.5.30 THE PRINTTO BACKEND: no SumatraPDF? Let the\n'
                   '                # Windows shell do the silent printing - the "printto"\n'
                   '                # verb routes the file to the OS PDF handler with the\n'
                   '                # printer as the parameter (Adobe / Edge / any app that\n'
                   '                # registers printto). The old install hint returns only\n'
                   '                # when the shell cannot do it either.\n'
                   '                if _win_printto(path, target):\n'
                   '                    return target or "OS default (printto)"\n'
                   '                raise RuntimeError(\n'
                   '                    "SumatraPDF not found. Install it first: %s" % SUMATRA_HINT)\n'):
            return 1
        # 7. GET /api/peers next to /peers (inside the authed GET zone)
        if not rep(p,
                   '        if route == "/peers":\n'
                   '            return self._send(200, {"ok": True, "peers": probe_peers()})\n',
                   '        if route == "/peers":\n'
                   '            return self._send(200, {"ok": True, "peers": probe_peers()})\n'
                   '        if route == "/api/peers":\n'
                   '            # v3.5.30 THE LAN PEERS REST: the same live answer as\n'
                   '            # /peers under the stable /api/* name (the console\'s\n'
                   '            # Peer PCs card + the connect page + scripts use it).\n'
                   '            return self._send(200, {"ok": True, "peers": probe_peers()})\n'):
            return 1
        # 8. POST /api/peers + /api/peers/remove before /config
        if not rep(p,
                   '        if route == "/config":\n'
                   '            changed = []\n',
                   PEERS_ROUTES +
                   '        if route == "/config":\n'
                   '            changed = []\n'):
            return 1
        # 9. the "/" endpoint index names the new routes
        if not rep(p, INDEX_LINE_OLD, INDEX_LINE_NEW):
            return 1
    # byte-identical twins after the patch
    a = io.open(TWINS[0], "rb").read()
    b = io.open(TWINS[1], "rb").read()
    if a != b:
        print("FAIL the hub twins differ after the patch")
        return 1
    print("== hub patch done (twins byte-identical) ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
