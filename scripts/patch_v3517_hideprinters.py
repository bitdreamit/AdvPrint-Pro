#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.17 - HIDE PRINTERS (the printer-section
# disable option the owner ordered: "update 3.5.16 to 3.5.17
# continue update base on 3.5.16 printer section disable
# option AdvPrint Pro - HIDE PRINTERS").
#
# Confirmed choices (from the owner): lists only - card +
# hidden row - one-click preset - full release.
#
# WHAT THIS PATCH INSTALLS (on the clean 3.5.16 base, version
# bump is a SEPARATE script - bump_3517.py):
#
#   backend (tool/unix/hub/advprint.py, mirrored to the
#   windows twin):
#     1. config.json gains "printers_hidden" (CONFIG_KEYS +
#        CONFIG_TYPES + default [] + POST /config hygiene,
#        order-preserving dedupe, HARD cap 64 names).
#     2. hidden_printers() / printer_is_hidden() /
#        printer_hide() / printer_show() / printer_hide_preset()
#        core + the queue-resolve memo clearer.
#     3. GET /printers: hidden printers LEAVE the list (the one
#        endpoint that feeds the console destination picker,
#        the extension popup and the child-PC picker);
#        ?all=1 returns everything with hidden:true/false +
#        hidden_printers + hidden_max (the console PRINTERS
#        tab renders the grey Hidden printers card from it).
#     4. POST /printers/hide + /printers/show +
#        /printers/hide-preset (audited printers.hidden /
#        printers.shown / printers.hide_preset).
#     5. _ipp_queue_match: a hidden printer's queue name STOPS
#        RESOLVING (landing page, IPP print path, 631 mirror)
#        and the resolve memo is cleared on hide/show so it
#        acts NOW, not after the 30 s cache.
#     6. _mdns_services: hidden printers get NO Bonjour
#        announcement.
#     7. _try_peer_forward asks the peer for ?all=1 so a peer
#        forward naming a hidden printer STILL PRINTS; old
#        -version peers ignore the query parameter and answer
#        with their plain list - graceful fallback.
#     8. print-by-name paths are NOT touched: a rule, an API
#        job or a peer forward naming a hidden printer prints
#        exactly as before (the hide is LIST-ONLY by design).
#     9. CLI: printer-hide NAME / printer-show NAME; the
#        printers command marks hidden ones with [hidden];
#        cmd_help documents both.
#
#   console (tool/unix/hub/console.html + embedded copy):
#    10. Printers tab: Hide button on every printer card; the
#        grey "Hidden printers" card slides hidden printers in
#        with Unhide buttons; the one-click "Hide common
#        virtuals (PDF / XPS / OneNote / Fax)" preset button.
#
# Idempotent: every patch replaces its anchor once and skips
# cleanly when the new text is already present; a MISSING
# anchor is fatal (die) so a drifted tree never silently
# half-patches.
# ============================================================
import io
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADV_UNIX = os.path.join(ROOT, "tool", "unix", "hub", "advprint.py")
ADV_WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                       "advprint.py")
CON_UNIX = os.path.join(ROOT, "tool", "unix", "hub", "console.html")
CON_WIN = os.path.join(ROOT, "tool", "windows", "portable", "hub",
                       "console.html")


def die(msg):
    sys.exit("patch_v3517_hideprinters: " + msg)


def patch(relpath, pairs):
    p = os.path.join(ROOT, *relpath.split("/"))
    text = io.open(p, encoding="utf-8").read()
    dirty = False
    for old, new in pairs:
        if new in text:
            continue                      # already patched - re-run safe
        n = text.count(old)
        if n != 1:
            die("%s: anchor must appear exactly once (%d found): %r..."
                % (relpath, n, old[:90]))
        text = text.replace(old, new, 1)
        dirty = True
    if dirty:
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-44s OK" % relpath)
    else:
        print("  %-44s already OK" % relpath)


# ============================================================
# 1. the HUB BACKEND
# ============================================================
ADV_PATCHES = [
    # ---- 1a. config default ----
    ('    "printer_groups": {},             # {"Front Desk": ["A", "B"]} fallback order',
     '''    "printer_groups": {},             # {"Front Desk": ["A", "B"]} fallback order
    "printers_hidden": [],            # v3.5.17 HIDE PRINTERS: names hidden
                                      #  from every list/share surface
                                      #  (pickers, popup, child PCs, IPP
                                      #  queues, Bonjour) - HARD cap 64;
                                      #  still printable by exact name'''),

    # ---- 1b. CONFIG_KEYS ----
    ('               "printer_groups", "profiles",',
     '               "printer_groups", "profiles",\n'
     '               "printers_hidden",        # v3.5.17 HIDE PRINTERS'),

    # ---- 1c. CONFIG_TYPES ----
    ('                "printer_groups": dict,',
     '                "printer_groups": dict,\n'
     '                "printers_hidden": list,  # v3.5.17 HIDE PRINTERS'),

    # ---- 1d. POST /config hygiene (after the admin_ips block) ----
    ('''                if key == "admin_ips":
                    # v3.5.6 EXTRA CONSOLE ADMINS - same hygiene as
                    # allowed_ips: short strings, dedupe, cap at 32.
                    # An EMPTY list is fine (same-network admins and
                    # the hub PC itself keep working without it).
                    cleaned = []
                    for x in (val if isinstance(val, list) else []):
                        s = str(x).strip()[:64]
                        if s and s not in cleaned:
                            cleaned.append(s)
                    val = cleaned[:32]''',
     '''                if key == "admin_ips":
                    # v3.5.6 EXTRA CONSOLE ADMINS - same hygiene as
                    # allowed_ips: short strings, dedupe, cap at 32.
                    # An EMPTY list is fine (same-network admins and
                    # the hub PC itself keep working without it).
                    cleaned = []
                    for x in (val if isinstance(val, list) else []):
                        s = str(x).strip()[:64]
                        if s and s not in cleaned:
                            cleaned.append(s)
                    val = cleaned[:32]
                if key == "printers_hidden":
                    # v3.5.17 HIDE PRINTERS - same hygiene as admin_ips:
                    # short strings, order-preserving dedupe, HARD cap
                    # at 64. A bulk config POST can never smuggle in
                    # more names than the hide endpoint allows one by
                    # one; the names are printer names, never patterns.
                    cleaned = []
                    for x in (val if isinstance(val, list) else []):
                        s = str(x).strip()[:120]
                        if s and s not in cleaned:
                            cleaned.append(s)
                    val = cleaned[:PRINTERS_HIDDEN_MAX]'''),

    # ---- 1e. the core block (after _ipp_queue_match_cached) ----
    ('''    with _QMATCH_LOCK:
        _QMATCH_CACHE[key] = (now, got)
        if len(_QMATCH_CACHE) > 256:
            for k in sorted(_QMATCH_CACHE, key=lambda k: _QMATCH_CACHE[k][0])[:-128]:
                _QMATCH_CACHE.pop(k, None)
    return got


def _active_queue_hint(limit=6):''',
     '''    with _QMATCH_LOCK:
        _QMATCH_CACHE[key] = (now, got)
        if len(_QMATCH_CACHE) > 256:
            for k in sorted(_QMATCH_CACHE, key=lambda k: _QMATCH_CACHE[k][0])[:-128]:
                _QMATCH_CACHE.pop(k, None)
    return got


# ------------------------------------------------------------
# v3.5.17 HIDE PRINTERS - the printer-section disable option.
# A hidden printer LEAVES every list/share surface:
#   * GET /printers - the ONE list endpoint that feeds the
#     console destination picker, the extension popup and the
#     child-PC picker (noise disappears everywhere at once),
#   * its per-printer IPP queue - no queue URL in any list,
#     the queue name stops resolving (landing page, IPP print
#     path, 631 standard-port mirror) - it is no longer shared,
#   * the mDNS/Bonjour announce.
# It is STILL printable by exact name (the owner's "lists
# only" choice): a rule, an API job or a peer forward naming a
# hidden printer prints - nothing breaks, and old-version
# peers fall back gracefully. The names live in config.json
# ("printers_hidden", order-preserving, deduped, HARD cap 64)
# and every change is audited: printers.hidden /
# printers.hide_preset / printers.shown.
# ------------------------------------------------------------
PRINTERS_HIDDEN_MAX = 64


def _clear_queue_match_cache():
    """v3.5.17: a hide/show must act NOW - drop the per-queue
    resolve memo so a hidden printer's queue stops resolving
    immediately (the 30 s OK-memo would otherwise keep
    answering for up to half a minute)."""
    try:
        with _QMATCH_LOCK:
            _QMATCH_CACHE.clear()
    except Exception:
        pass


def hidden_printers():
    """The CURRENT hidden printer names: clean, order-preserving,
    deduped, capped. One source of truth for the list endpoints,
    the share surfaces, the CLI and the audit rows."""
    out = []
    for x in (CFG.get("printers_hidden") or []):
        s = str(x).strip()[:120]
        if s and s not in out:
            out.append(s)
    return out[:PRINTERS_HIDDEN_MAX]


def printer_is_hidden(name):
    """True when `name` is on the hidden list (exact match)."""
    name = str(name or "").strip()
    return bool(name) and name in hidden_printers()


def _persist_config_disk():
    """Write the running CFG back to config.json (0600, atomic
    os.replace) - exactly what POST /config does."""
    try:
        disk = {k: CFG[k] for k in CONFIG_KEYS}
        write_config_file(disk)
    except Exception as e:
        log("[HIDE] config write failed: %s" % e)


def printer_hide(name, actor="api", ip=None):
    """Hide ONE printer by name (idempotent; refuses the 65th).
    Returns (ok, readable message)."""
    name = str(name or "").strip()[:120]
    if not name:
        return False, "printer name is empty - send {\\"name\\": \\"...\\"}"
    cur = hidden_printers()
    if name in cur:
        return True, ("'%s' is already hidden - gone from every picker,"
                      " IPP queue and Bonjour announce" % name)
    if len(cur) >= PRINTERS_HIDDEN_MAX:
        return False, ("hidden-printer list is full (%d names) - unhide"
                       " one first (printer-show NAME / the Unhide"
                       " button)" % PRINTERS_HIDDEN_MAX)
    cur.append(name)
    CFG["printers_hidden"] = cur
    _persist_config_disk()
    _clear_queue_match_cache()
    db_audit("printers.hidden", printer=name, actor=actor, ip=ip,
             details="hidden by %s - removed from every picker, IPP"
                     " queue and Bonjour; still printable by exact"
                     " name" % actor)
    log("[HIDE] '%s' hidden by %s (list %d/%d)"
        % (name, actor, len(cur), PRINTERS_HIDDEN_MAX))
    return True, ("'%s' hidden - gone from every picker, its IPP queue"
                  " and Bonjour; still printable by exact name" % name)


def printer_show(name, actor="api", ip=None):
    """Unhide ONE printer by name (idempotent).
    Returns (ok, readable message)."""
    name = str(name or "").strip()[:120]
    if not name:
        return False, "printer name is empty - send {\\"name\\": \\"...\\"}"
    cur = hidden_printers()
    if name not in cur:
        return True, "'%s' was not hidden - nothing to change" % name
    cur.remove(name)
    CFG["printers_hidden"] = cur
    _persist_config_disk()
    _clear_queue_match_cache()
    db_audit("printers.shown", printer=name, actor=actor, ip=ip,
             details="unhidden by %s - back in every picker, IPP queue"
                     " and Bonjour announce" % actor)
    log("[HIDE] '%s' unhidden by %s (list %d/%d)"
        % (name, actor, len(cur), PRINTERS_HIDDEN_MAX))
    return True, "'%s' unhidden - back in every picker and share" % name


def printer_hide_preset(actor="api", ip=None):
    """The ONE-CLICK preset: hide the common VIRTUAL printers
    (PDF / XPS / OneNote / Fax) that are installed RIGHT NOW.
    Names that are already hidden are reported separately.
    Returns (hidden_now, already_hidden) - hidden_now reports
    EXACTLY what this call hid (the HARD cap 64 wins over the
    report, never the other way round)."""
    hits, skipped = [], []
    try:
        names = list_printers()
    except Exception:
        names = []
    already = set(hidden_printers())
    for n in names:
        if re.search(r"pdf|xps|onenote|fax", str(n), re.I):
            if n in already:
                skipped.append(n)
                continue
            cur = hidden_printers()
            if len(cur) >= PRINTERS_HIDDEN_MAX:
                break             # the HARD cap wins - report honestly
            cur.append(n)
            CFG["printers_hidden"] = cur
            hits.append(n)
    if hits:
        _persist_config_disk()
        _clear_queue_match_cache()
        db_audit("printers.hide_preset", printer=", ".join(hits)[:200],
                 actor=actor, ip=ip,
                 details="one-click preset hid %d virtual printer(s): %s"
                         % (len(hits), ", ".join(hits)))
        log("[HIDE] preset hid %d virtual printer(s): %s"
            % (len(hits), ", ".join(hits)))
    return hits, skipped


def _active_queue_hint(limit=6):'''),

    # ---- 1f. the queue name stops resolving ----
    ('''    for n in list_printers_cached(max_age=30.0):
        if _ipp_queue_key(n) == want:
            return n''',
     '''    for n in list_printers_cached(max_age=30.0):
        if _ipp_queue_key(n) == want:
            # v3.5.17 HIDE PRINTERS: a HIDDEN printer's queue name
            # STOPS RESOLVING - the slug behaves exactly like an
            # unknown queue (generic landing page, no IPP print,
            # no 631 mirror). The printer itself still prints by
            # exact name through /print, rules and peer forwards.
            if printer_is_hidden(n):
                return ""
            return n'''),

    # ---- 1g. no mDNS/Bonjour announce for hidden printers ----
    ('''        for n in list_printers_cached(max_age=30.0)[:24]:
            if not n:
                continue''',
     '''        for n in list_printers_cached(max_age=30.0)[:24]:
            if not n:
                continue
            if printer_is_hidden(n):
                continue          # v3.5.17: hidden = NOT announced'''),

    # ---- 1h. GET /printers: hidden leave the list ----
    ('''        if route == "/printers":
            dp = default_printer_cached()
            st = printers_status_cached()
            groups = CFG.get("printer_groups") or {}''',
     '''        if route == "/printers":
            dp = default_printer_cached()
            st = printers_status_cached()
            groups = CFG.get("printer_groups") or {}
            # v3.5.17 HIDE PRINTERS: hidden printers LEAVE this list -
            # it feeds the console destination picker, the extension
            # popup and the child-PC picker, so the noise disappears
            # everywhere at once. The console PRINTERS tab asks with
            # ?all=1 (it renders the grey "Hidden printers" card and
            # the Unhide buttons from the same endpoint); every other
            # consumer keeps the filtered default. ?all=1 on an
            # OLD-version hub simply returns the plain list (unknown
            # query parameters are ignored), so mixed fleets are safe.
            _hid = hidden_printers()
            _hidset = set(_hid)
            want_all = "all" in (parse_qs(urlparse(self.path).query)
                                 or {})'''),
    ('''            items = []
            for n in list_printers_cached():
                item = {"name": n, "is_default": n == dp,
                        "status": st.get(n, "unknown"),
                        "is_group": False}''',
     '''            items = []
            for n in list_printers_cached():
                if n in _hidset and not want_all:
                    continue          # v3.5.17: hidden leaves the list
                item = {"name": n, "is_default": n == dp,
                        "status": st.get(n, "unknown"),
                        "is_group": False}
                if want_all:
                    item["hidden"] = n in _hidset'''),
    ('''            return self._send(200, {
                "ok": True, "printers": items, "default": dp,
                "groups": groups,
                "ipp_per_printer": per_printer,
                "ipp_central_url": lan_share_url("ipp")
                                   if per_printer else ""})''',
     '''            return self._send(200, {
                "ok": True, "printers": items, "default": dp,
                "groups": groups,
                "ipp_per_printer": per_printer,
                "ipp_central_url": lan_share_url("ipp")
                                   if per_printer else "",
                # v3.5.17 HIDE PRINTERS (?all=1): the PRINTERS tab
                # renders the grey "Hidden printers" card from these
                # two fields; plain consumers get empty/0.
                "hidden_printers": _hid if want_all else [],
                "hidden_max": PRINTERS_HIDDEN_MAX if want_all else 0})'''),

    # ---- 1i. the three POST endpoints (before set-default) ----
    ('''        # POST /printers/set-default - v3.2.5 BUG FIX 1: ACTUALLY set the''',
     '''        # POST /printers/hide - v3.5.17 HIDE PRINTERS. body:
        # {"name": "<printer name>"}. LIST-ONLY hide: the printer
        # leaves GET /printers (every picker), loses its IPP queue
        # URL / Bonjour announce and its queue name stops resolving,
        # but still prints by exact name. Audited printers.hidden.
        if route == "/printers/hide":
            nm = str((body or {}).get("name") or "").strip()
            ok, msg = printer_hide(nm, actor="console", ip=ip)
            return self._send(200 if ok else 400, {
                "ok": ok, "message": msg,
                "hidden_printers": hidden_printers(),
                "hidden_max": PRINTERS_HIDDEN_MAX})
        # POST /printers/show - v3.5.17 HIDE PRINTERS: the Unhide
        # button / CLI twin. Audited printers.shown.
        if route == "/printers/show":
            nm = str((body or {}).get("name") or "").strip()
            ok, msg = printer_show(nm, actor="console", ip=ip)
            return self._send(200 if ok else 400, {
                "ok": ok, "message": msg,
                "hidden_printers": hidden_printers(),
                "hidden_max": PRINTERS_HIDDEN_MAX})
        # POST /printers/hide-preset - v3.5.17 HIDE PRINTERS: the
        # ONE-CLICK preset ("Hide common virtuals (PDF / XPS /
        # OneNote / Fax)"). Hides only the virtuals installed RIGHT
        # NOW; audited printers.hide_preset.
        if route == "/printers/hide-preset":
            hits, skipped = printer_hide_preset(actor="console", ip=ip)
            return self._send(200, {
                "ok": True,
                "hidden_now": hits,
                "already_hidden": skipped,
                "message": ("hid %d virtual printer(s): %s"
                            % (len(hits), ", ".join(hits))) if hits
                else "no common virtual printer (PDF / XPS / OneNote"
                     " / Fax) found to hide",
                "hidden_printers": hidden_printers(),
                "hidden_max": PRINTERS_HIDDEN_MAX})
        # POST /printers/set-default - v3.2.5 BUG FIX 1: ACTUALLY set the'''),

    # ---- 1j. peer forward: ask for the peer's FULL list ----
    ('''            if want:
                req = urllib.request.Request(url + "/printers", headers=headers)''',
     '''            if want:
                # v3.5.17 HIDE PRINTERS: ask for the peer's FULL list
                # (?all=1) so a forward naming a printer the peer
                # HIDES (still printable by exact name there) still
                # goes through - the owner's "peer forward naming a
                # hidden printer still prints" choice. OLD-version
                # peers ignore the unknown query parameter and answer
                # with their plain full list, so nothing changes for
                # them (graceful fallback); a printer that genuinely
                # does not exist on the peer is still skipped here.
                req = urllib.request.Request(url + "/printers?all=1",
                                             headers=headers)'''),

    # ---- 1k. CLI: printers marks hidden + printer-hide/show ----
    ('''        elif cmd == "printers":
            st = printers_status()
            ps = list_printers()
            if not ps:
                print("No printers found.")
            for p in ps:
                print("%-38s %s" % (p, st.get(p, "unknown")))''',
     '''        elif cmd == "printers":
            st = printers_status()
            ps = list_printers()
            if not ps:
                print("No printers found.")
            for p in ps:
                # v3.5.17 HIDE PRINTERS: hidden ones carry a [hidden]
                # marker (they are still printable by exact name).
                print("%-38s %s%s"
                      % (p, st.get(p, "unknown"),
                         "  [hidden]" if printer_is_hidden(p) else ""))
        elif cmd == "printer-hide":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/hide.
            # db_init() + init_config() FIRST (the cmd_port pattern) -
            # a bare CLI run starts with the DEFAULT config, and
            # writing it back would clobber the existing config.json
            # (the token, printer_groups and the already-hidden
            # printers would be silently reset).
            db_init()
            init_config()
            if len(args) < 2:
                print('usage: python advprint.py printer-hide NAME')
                print('       e.g. python advprint.py printer-hide'
                      ' "Microsoft Print to PDF"')
                sys.exit(1)
            ok, msg = printer_hide(args[1], actor="cli")
            print(("[OK] " if ok else "[!!] ") + msg)
            if not ok:
                sys.exit(1)
        elif cmd == "printer-show":
            # v3.5.17 HIDE PRINTERS: same core as POST /printers/show
            db_init()
            init_config()          # load the EXISTING config.json first
            if len(args) < 2:
                print("usage: python advprint.py printer-show NAME")
                sys.exit(1)
            ok, msg = printer_show(args[1], actor="cli")
            print(("[OK] " if ok else "[!!] ") + msg)
            if not ok:
                sys.exit(1)'''),

    # ---- 1l. cmd_help documents the new commands ----
    ('''  printers                  List installed printers (+ status)''',
     '''  printers                  List installed printers (+ status;
                            [hidden] marks hidden ones - v3.5.17)
  printer-hide NAME         v3.5.17 HIDE PRINTERS: hide a printer -
                            it leaves every picker (console, popup,
                            child PCs), its IPP queue and Bonjour;
                            still printable by exact name (max 64)
  printer-show NAME         v3.5.17 HIDE PRINTERS: unhide a hidden
                            printer'''),
]


# ============================================================
# 2. the CONSOLE (ONE UI)
# ============================================================
CON_PATCHES = [
    # ---- 2a. CSS (grey hidden card + slide-in rows) ----
    ('.pgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}',
     '''/* v3.5.17 HIDE PRINTERS - grey Hidden printers card + slide-in rows */
#hidePrintersCard{background:#f1f5f9;border:1px solid #cbd5e1}
#hidePrintersCard .card-h{color:#475569}
#hiddenPrintersBox{overflow:hidden}
.hrow{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:8px 12px;margin:6px 0;animation:apslidein .25s ease-out}
.hrow .hnm{flex:1;font-size:13.5px;font-weight:600;color:#334155;word-break:break-all}
.hrow .htag{font-size:11px;color:#64748b;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:999px;padding:2px 8px;white-space:nowrap}
.hrow .btn{flex-shrink:0}
@keyframes apslidein{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:translateY(0)}}
.pgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}'''),

    # ---- 2b. the grey Hidden printers card (after the pgrid) ----
    ('''          <div class="card">
            <div class="card-h">&#128196; PDF engine — SumatraPDF override <span class="r">fallback renderer when a driver fails</span></div>''',
     '''          <div class="card" id="hidePrintersCard">
            <div class="card-h">&#128683; Hidden printers <span class="r">gone from every picker &middot; not shared &middot; still printable by exact name</span></div>
            <div class="card-b">
              <div id="hiddenPrintersBox" style="display:none"></div>
              <div class="frow" style="margin:8px 0 0">
                <button class="btn small" data-hpreset="1">&#128683; Hide common virtuals (PDF / XPS / OneNote / Fax)</button>
                <span class="note" style="margin-left:8px">one click hides the usual virtual printers everywhere &mdash; console pickers, extension popup, child PCs, IPP queues and Bonjour &mdash; they still print by exact name</span>
              </div>
            </div>
          </div>

          <div class="card">
            <div class="card-h">&#128196; PDF engine — SumatraPDF override <span class="r">fallback renderer when a driver fails</span></div>'''),

    # ---- 2c. renderPrinters: Hide button on every card ----
    ('''      var ops = c.querySelector(".ops");
      ops.innerHTML = '<button class="btn blue" data-ptest="' + esc(p.name) + '">Test Page</button>' +
        '<button class="btn" data-setdef="' + esc(p.name) + '"' + (p.is_default ? " disabled" : "") +
        '>Set Default</button><button class="btn" data-open="' +
        esc(p.ipp_path || "") + '">Details</button>';
      grid.appendChild(c);''',
     '''      var ops = c.querySelector(".ops");
      ops.innerHTML = '<button class="btn blue" data-ptest="' + esc(p.name) + '">Test Page</button>' +
        '<button class="btn" data-setdef="' + esc(p.name) + '"' + (p.is_default ? " disabled" : "") +
        '>Set Default</button><button class="btn" data-open="' +
        esc(p.ipp_path || "") + '">Details</button>' +
        /* v3.5.17 HIDE PRINTERS: Hide on every printer card - the
           printer slides into the grey Hidden printers card below. */
        '<button class="btn" data-hide="' + esc(p.name) +
        '" title="Hide from every picker, IPP queue and Bonjour - still printable by exact name">Hide</button>';
      grid.appendChild(c);'''),

    # ---- 2d. renderPrinters: keep the hidden card fresh + new funcs ----
    ('''  } else if (chipOff) chipOff.style.display = "none";
}

/* ---- v3.3.2 REMOTE DEVICES in the printers list ----''',
     '''  } else if (chipOff) chipOff.style.display = "none";
  /* v3.5.17 HIDE PRINTERS: the grey card re-renders from the cached
     hidden names on every poll so it never goes stale between the
     ?all=1 refreshes. */
  renderHiddenBox();
}

/* ---- v3.5.17 HIDE PRINTERS ----
   The grey "Hidden printers" card: hidden printers slide in here
   with Unhide buttons, next to the ONE-CLICK "Hide common virtuals
   (PDF / XPS / OneNote / Fax)" preset. The hidden NAMES come from
   GET /printers?all=1 (hidden_printers field) - the plain list the
   poll renders stays filtered, exactly like the extension popup
   and the child-PC picker. */
var hiddenPrintersCache = [];
async function loadPrintersAll(){
  try {
    var r = await api("/printers?all=1");
    hiddenPrintersCache = r.hidden_printers || [];
  } catch (e) { /* keep the last known names */ }
  renderHiddenBox();
}
function renderHiddenBox(){
  renderHiddenPrinters(hiddenPrintersCache);
}
function renderHiddenPrinters(list){
  var box = document.getElementById("hiddenPrintersBox");
  if (!box) return;
  list = (list || []).map(function(x){
    return (typeof x === "string") ? { name: x } : x;
  }).filter(function(p){ return p && p.name; });
  if (!list.length) { box.style.display = "none"; box.innerHTML = ""; return; }
  box.innerHTML = list.map(function(p){
    return '<div class="hrow"><span class="hnm">' + esc(p.name) + '</span>' +
      '<span class="htag">still printable by name</span>' +
      '<button class="btn small" data-unhide="' + esc(p.name) +
      '">Unhide</button></div>';
  }).join("");
  box.style.display = "";
}

/* ---- v3.3.2 REMOTE DEVICES in the printers list ----'''),

    # ---- 2e. the delegated button handlers ----
    ('''    var pt = t.getAttribute && t.getAttribute("data-ptest");
    if (pt) { try { await api("/testprint", { method: "POST", body: { printer: pt } });
        toast("Test page queued on " + pt, "ok"); poll(); } catch (e) { toast(e.message, "err"); } }''',
     '''    var pt = t.getAttribute && t.getAttribute("data-ptest");
    if (pt) { try { await api("/testprint", { method: "POST", body: { printer: pt } });
        toast("Test page queued on " + pt, "ok"); poll(); } catch (e) { toast(e.message, "err"); } }
    /* v3.5.17 HIDE PRINTERS: Hide / Unhide / one-click preset */
    var hp = t.getAttribute && t.getAttribute("data-hide");
    if (hp) { try { var rh = await api("/printers/hide",
        { method: "POST", body: { name: hp } });
        hiddenPrintersCache = rh.hidden_printers || hiddenPrintersCache;
        toast(rh.message || ("Hidden: " + hp), "ok");
      } catch (e) { toast(e.message, "err"); }
      loadPrintersAll(); poll(); }
    var uh = t.getAttribute && t.getAttribute("data-unhide");
    if (uh) { try { var ru = await api("/printers/show",
        { method: "POST", body: { name: uh } });
        hiddenPrintersCache = ru.hidden_printers || hiddenPrintersCache;
        toast(ru.message || ("Back in the list: " + uh), "ok");
      } catch (e) { toast(e.message, "err"); }
      loadPrintersAll(); poll(); }
    var hpr = t.getAttribute && t.getAttribute("data-hpreset");
    if (hpr) { try { var rz = await api("/printers/hide-preset",
        { method: "POST", body: {} });
        hiddenPrintersCache = rz.hidden_printers || hiddenPrintersCache;
        toast(rz.message || "Common virtuals hidden", "ok");
      } catch (e) { toast(e.message, "err"); }
      loadPrintersAll(); poll(); }'''),

    # ---- 2f. showTab hook ----
    ('''  if (name === "lan") loadLanHits();   /* v3.4.7 strict-LAN hit list */
  if (name === "hub") refreshHubPanel();''',
     '''  if (name === "lan") loadLanHits();   /* v3.4.7 strict-LAN hit list */
  if (name === "printers") loadPrintersAll();   /* v3.5.17 HIDE PRINTERS */
  if (name === "hub") refreshHubPanel();'''),

    # ---- 2g. boot: initial fill of the hidden card ----
    ('''async function boot(){
  clearInterval(pollTimer);
  injectTools();
  bindButtons();''',
     '''async function boot(){
  clearInterval(pollTimer);
  injectTools();
  bindButtons();
  loadPrintersAll();   /* v3.5.17 HIDE PRINTERS: fill the grey card */'''),
]


# ============================================================
# 3. small support fixes
# ============================================================
def fix_embed_console():
    """embed_console.py - sanity-check the closing-delimiter slice
    line (the released copy is correct: 'text[max(i, j - 200):j]')."""
    p = os.path.join(ROOT, "scripts", "embed_console.py")
    text = io.open(p, encoding="utf-8").read()
    bad = 'if "</html>" not in textax(i, j - 200):j]:'
    good1 = 'if "</html>" not in text[max(i, j - 200):j]:'
    good2 = 'if "</html>" not in text[max(0, j - 200):j]:'
    if bad in text:
        text = text.replace(bad, good1)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-44s OK (fixed corrupted slice check)"
              % "scripts/embed_console.py")
    elif good1 in text or good2 in text:
        print("  %-44s already OK" % "scripts/embed_console.py")
    else:
        die("embed_console.py: closing-delimiter check not found"
            " - inspect manually")


def fix_conftest_snapshot():
    """tests/conftest.py cfg_reset snapshot gains printers_hidden so
    hide-state tests restore the hub config exactly."""
    p = os.path.join(ROOT, "tests", "conftest.py")
    text = io.open(p, encoding="utf-8").read()
    old = '''            ("allowed_origins", "max_retries", "dedupe_minutes",
             "hold_offline", "reprint_reason_required", "reprint_watermark",
             "printer_groups", "profiles", "peer_forwarding",
             "lockout_exempt_loopback", "max_auth_failures",
             "lockout_minutes", "peer_hubs", "share_lan")}'''
    new = '''            ("allowed_origins", "max_retries", "dedupe_minutes",
             "hold_offline", "reprint_reason_required", "reprint_watermark",
             "printer_groups", "profiles", "peer_forwarding",
             "lockout_exempt_loopback", "max_auth_failures",
             "lockout_minutes", "peer_hubs", "share_lan",
             "printers_hidden")}'''
    if old in text:
        text = text.replace(old, new)
        io.open(p, "w", encoding="utf-8", newline="").write(text)
        print("  %-44s OK (+printers_hidden snapshot)"
              % "tests/conftest.py")
    elif new in text:
        print("  %-44s already OK" % "tests/conftest.py")
    else:
        die("tests/conftest.py: cfg_reset snapshot anchor missing")


def main():
    print("== AdvPrint Pro v3.5.17 - HIDE PRINTERS patch ==")
    patch("tool/unix/hub/advprint.py", ADV_PATCHES)
    patch("tool/unix/hub/console.html", CON_PATCHES)
    fix_embed_console()
    fix_conftest_snapshot()

    # ---- mirror the twins, then re-embed the console ----
    shutil.copyfile(ADV_UNIX, ADV_WIN)
    shutil.copyfile(CON_UNIX, CON_WIN)
    print("  twins mirrored (advprint.py + console.html)")
    r = subprocess.run([sys.executable,
                        os.path.join(ROOT, "scripts", "embed_console.py")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stdout.write(r.stderr)
        die("embed_console.py failed")

    # ---- verify ----
    import ast
    import filecmp
    for f in (ADV_UNIX, ADV_WIN):
        ast.parse(io.open(f, encoding="utf-8").read())
    if not filecmp.cmp(ADV_UNIX, ADV_WIN, shallow=False):
        die("advprint.py twins drifted")
    if not filecmp.cmp(CON_UNIX, CON_WIN, shallow=False):
        die("console.html twins drifted")
    sys.path.insert(0, os.path.join(ROOT, "tool", "windows",
                                    "portable", "hub"))
    import advprint  # noqa: E402
    for tok in ("printers_hidden", "PRINTERS_HIDDEN_MAX",
                "hidden_printers", "printer_is_hidden",
                "printer_hide", "printer_show",
                "printer_hide_preset", "_clear_queue_match_cache",
                "/printers/hide", "/printers/show",
                "/printers/hide-preset", "printers.hidden",
                "printers.hide_preset", "printers.shown",
                '"/printers?all=1"', "[hidden]", "printer-hide",
                "printer-show"):
        if tok not in io.open(ADV_UNIX, encoding="utf-8").read():
            die("hub source lost token %r" % tok)
    for tok in ("hidePrintersCard", "hiddenPrintersBox",
                "hidePresetBtn" if False else "data-hpreset",
                "data-hide", "data-unhide",
                "Hide common virtuals (PDF / XPS / OneNote / Fax)",
                "Hidden printers", "loadPrintersAll",
                "renderHiddenBox", "renderHiddenPrinters",
                'api("/printers?all=1")'):
        if tok not in io.open(CON_UNIX, encoding="utf-8").read():
            die("console source lost token %r" % tok)
    if advprint.CFG.get("printers_hidden") != []:
        die("CFG default printers_hidden != []")
    print("== patch_v3517_hideprinters OK ==")


if __name__ == "__main__":
    main()
