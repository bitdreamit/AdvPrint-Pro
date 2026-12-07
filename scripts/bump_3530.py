#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - bump 3.5.29 -> 3.5.30
# (THE STEADY STATUS + THE LAN PEERS + THE DATA FOLDER MOVE + THE
#  PRINTTO BACKEND - the feature edits already landed on the 3.5.29
#  tree via patch_3530_engine.py / patch_3530_console.py /
#  patch_3530_ext.py; this bump moves every version surface.)
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

V_OLD, V_NEW = "3.5.29", "3.5.30"

# the ONE SOURCE LINE written into both hub twins (kept byte-identical
# with the line the bump writes: inner double quotes escaped as \" and
# NO closing paren - the historic CARRIED-FROM continuation lines below
# it finish the implicit string concatenation).
VERSION_NAME_LINE = 'VERSION_NAME = ("v3.5.30 (THE STEADY STATUS + THE LAN PEERS + THE DATA FOLDER MOVE + THE PRINTTO BACKEND - based on the 3.5.29 THE SIMPLE CONNECT release, the owner: \\"the extention show offline when the hub is printing fine, wrong token must say wrong token not offline, give the peers a simple rest and move the data folder out of the tool folder\\" - WHAT SHIPPED IN v3.5.30 - (1) THE STEADY STATUS ENGINE (the extension): the BACKGROUND owns the hub state and the popup + options only RENDER it - offline is declared only after 3 failed /health probes IN A ROW (a 30 s state alarm keeps probing with every popup closed), a short fail streak answers with the LAST GOOD snapshot (flapping) instead of the scary offline pill, a wrong token answers Wrong token and is NEVER offline, one successful print flips straight back to online, and the pill names the hub with its address (AI-Lab (192.168.1.100:9235)). (2) THE LAN PEERS REST (the hub): GET/POST /api/peers + POST /api/peers/remove - the fixed peer registry under the stable /api/* name, deduped by URL, the live /health probe fills name + version; the console Peer PCs card becomes a REAL manager (manual add + live list + one-click Remove) and a #peer=<url> hash opens the LAN tab with the one-click Add bar. (3) THE DATA FOLDER MOVE (the hub): the canonical data folder is %LOCALAPPDATA%\\\\AdvPrintPro on Windows and ~/.advprint-pro on Unix (ADVPRINT_DATA / PRINTHUB_DATA still win); _migrate_legacy() copies the old ~/.advprint folder once (marker-gated, the old folder stays as a backup) so tokens, pairings, printers and history survive the upgrade. (4) THE PRINTTO BACKEND (the hub): a PC without SumatraPDF still prints - ShellExecuteW printto hands the document to the OS PDF handler silently before the install hint returns. (5) CARRIED: the whole 3.5.29 THE SIMPLE CONNECT (POST /connect/pair + GET /connect/status, THE CONNECTIONS CARD, the popup\'s own mode pick + real handshake, the extension\'s OWN options view), the 3.5.28 SETUP PANEL + FLEET PREMIUM & SECURE, the 3.5.27 THE FLEET, the 3.5.26 ONE PRINTER IP and every older feature, untouched."'

CHANGELOG_ENTRY = '''## v3.5.30 - THE STEADY STATUS + THE LAN PEERS + THE DATA FOLDER
MOVE + THE PRINTTO BACKEND (2026-12-07)

The owner: "the extention show offline when the hub is printing fine,
wrong token must say wrong token not offline, give the peers a simple
rest and move the data folder out of the tool folder".

- THE STEADY STATUS (the main fix): the popup said "Hub offline" after
  ONE failed request while the hub printed fine. 3.5.30 moves all hub
  state into the BACKGROUND (the popup + options only render it):
  offline only after 3 failed /health probes IN A ROW (a 30 s state
  alarm keeps probing), a wrong token shows Wrong token and is NEVER
  offline, one successful print flips straight back to online, and the
  pill names the hub with its address.
- THE LAN PEERS REST: GET/POST `/api/peers` + POST `/api/peers/remove`
  manage the fixed peer registry (deduped by URL, the live /health
  probe fills name + version); the console Peer PCs card becomes a
  real manager (add + live list + Remove) and a `#peer=` hash opens
  the LAN tab with the one-click Add bar.
- THE DATA FOLDER MOVE: state lives in %LOCALAPPDATA%\\AdvPrintPro
  (Windows) / ~/.advprint-pro (Unix); `_migrate_legacy()` copies the
  old ~/.advprint folder once so tokens, pairings, printers and
  history survive the upgrade (old folder kept as backup).
- THE PRINTTO BACKEND: without SumatraPDF the hub silent-prints via
  the Windows shell "printto" verb instead of dying.
- Carried unchanged: the whole 3.5.29 THE SIMPLE CONNECT, the 3.5.28
  THE SETUP PANEL + FLEET PREMIUM & SECURE, the 3.5.27 THE FLEET and
  every older feature.

'''

README_ENTRY = '''## What's new in v3.5.30 (THE STEADY STATUS - the honest pill, THE LAN PEERS, the moved data folder)

- **No more false "Hub offline".** The extension's BACKGROUND owns the
  hub state: offline only after 3 failed probes in a row, a wrong
  token shows Wrong token (never offline), one successful print flips
  straight back to online, and the pill names the hub
  (AI-Lab (192.168.1.100:9235)).
- **The LAN PEERS REST.** GET/POST `/api/peers` + POST
  `/api/peers/remove` manage the fixed peer registry; the console
  Peer PCs card adds/removes peers for real and a `#peer=` link opens
  the one-click Add bar.
- **The data folder moved out of the tool folder.**
  %LOCALAPPDATA%\\AdvPrintPro (Windows) / ~/.advprint-pro (Unix); the
  old folder is copied once automatically - tokens and history kept.
- **Printing without SumatraPDF.** The hub falls back to the Windows
  shell "printto" verb (silent, to the chosen printer).
- Details: RELEASE-NOTES-v3.5.30.md.

'''

STARTHERE_NOTE = '''QUICK NOTE ON v3.5.30 - THE STEADY STATUS
The popup no longer flips to "Hub offline" after one bad request: the
BACKGROUND owns the hub state now (offline only after 3 failed probes
in a row, Wrong token never says offline, one successful print flips
straight back to online, the pill names the hub with its address).
New: GET/POST /api/peers + /api/peers/remove (the console Peer PCs
card manages peers for real), the data folder moved to
%LOCALAPPDATA%\\AdvPrintPro / ~/.advprint-pro (the old folder is
copied once automatically) and printing works without SumatraPDF via
the Windows "printto" shell verb.

'''

API_ENTRY = '''**v3.5.30 - THE STEADY STATUS + THE LAN PEERS REST:** new
GET `/api/peers` (the same live peer probe as `/peers` under the
stable `/api/*` name - `{ok, peers:[{url, name, version, ok}...]}`),
POST `/api/peers` (`{"url": "http://ip:9235", "token": "optional",
"name": "optional"}` - adds a FIXED peer deduped by URL, the live
/health probe fills name + version, never blocks the save) and POST
`/api/peers/remove` (`{"url": "http://ip:9235"}` - the URL is compared
normalized). All three require the `X-AdvPrint-Token` header like
every management route. The EXTENSION gains THE STEADY STATUS ENGINE:
the background owns the hub state (offline only after 3 failed /health
probes in a row, 30 s re-probe alarm, wrong token = `auth` and never
offline, one successful print = instantly online, `hub_label` names
the hub `Name (ip:port)`). The DATA FOLDER moved to
%LOCALAPPDATA%\\AdvPrintPro / ~/.advprint-pro (`_migrate_legacy()`
copies the old folder once) and Windows printing falls back to
ShellExecuteW "printto" when SumatraPDF is not installed.

'''

RELEASE_NOTES = '''# AdvPrint Pro v3.5.30 - THE STEADY STATUS

**THE HONEST PILL + THE LAN PEERS REST + THE DATA FOLDER MOVE + THE
PRINTTO BACKEND**

Base: v3.5.29 (THE SIMPLE CONNECT). The owner: "the extention show
offline when the hub is printing fine, wrong token must say wrong
token not offline, give the peers a simple rest and move the data
folder out of the tool folder".

## Why 3.5.29 lied about "offline" - and what v3.5.30 does

In 3.5.29 the POPUP owned the status: one failed request while the
popup was open flipped the pill to "Hub offline - jobs are saved and
will retry" even while the hub was printing fine, and a wrong token
could look like an offline hub. v3.5.30 moves ALL hub state into the
background (the popup + options only RENDER it) and makes every state
honest:

### 1. THE STEADY STATUS ENGINE (the extension - the main fix)

- `FAILS_BEFORE_OFFLINE = 3` - offline is declared only after **3
  failed /health probes IN A ROW**; a 30 s state alarm keeps probing
  even with every popup closed.
- A short fail streak answers with the **LAST GOOD snapshot**
  (`flapping: true`) instead of the scary offline pill.
- A wrong token (401 anywhere) reports **`auth` - Wrong token - and is
  NEVER reported as offline** (the hub is clearly RUNNING).
- **One successful print flips the status straight back to online** -
  no waiting for the next probes.
- The hub is named with its address: **AI-Lab (192.168.1.100:9235)**.
- An unapproved/unreachable LAN PC still says exactly which side is
  wrong ("the LAN PC is not reachable (...) - the Self PC hub is
  fine; turn Share Send OFF to print on this PC").

### 2. THE LAN PEERS REST (the hub + the console)

- `GET /api/peers` - the same live peer probe as `/peers` under the
  stable `/api/*` name.
- `POST /api/peers` - `{"url": "http://ip:9235", "token": "optional",
  "name": "optional"}` adds a FIXED peer (deduped by URL; the live
  /health probe fills name + version; never blocks the save).
- `POST /api/peers/remove` - `{"url": "http://ip:9235"}` removes it
  (URL compared normalized).
- The console **Peer PCs card** is a REAL manager now: manual add
  (URL + optional token), live list with versions, one-click Remove.
- A **`#peer=<url>` hash** (from the /connect page's "Add as a LAN
  print peer" button opened on the other PC) lands in the LAN tab
  with a one-click **Add LAN print peer** bar.
- Every management route still requires `X-AdvPrint-Token`; `/health`
  stays an open probe so reachability checks always get JSON.

### 3. THE DATA FOLDER MOVE (the hub)

- The canonical data folder is now **%LOCALAPPDATA%\\AdvPrintPro**
  (Windows) / **~/.advprint-pro** (Linux/macOS) - via
  `_data_dir_default()`, override with `ADVPRINT_DATA` (the service
  installer and the portable tool keep their env override).
- `_migrate_legacy()` copies the old `~/.advprint` folder ONCE
  (marker-gated; only when the new folder does not exist yet; a
  folder set by hand via the env is never touched) - tokens,
  pairings, printers, history.db and logs survive the upgrade and the
  old folder stays as a backup.

### 4. THE PRINTTO BACKEND (the hub)

- A PC **without SumatraPDF** still prints: `_win_printto()` calls
  `ShellExecuteW(0, "printto", file, '"printer"', None, SW_HIDE)` -
  the Windows shell routes the document to the registered PDF handler
  silently, to the CHOSEN printer. The old friendly install hint
  returns only when the shell cannot do it either.
- SumatraPDF stays the first-choice backend (pages / duplex / paper
  flags); CUPS `lp` unchanged on Linux/macOS.

### 5. Kept from 3.5.29 (unchanged)

THE SIMPLE CONNECT (POST `/connect/pair` + GET `/connect/status`, the
CONNECTIONS CARD first on Fleet on every role, the popup's mode pick +
real handshake, the extension's own options view), THE SETUP PANEL +
FLEET PREMIUM & SECURE (3.5.28), THE FLEET (3.5.27), THE ONE PRINTER
IP (3.5.26), the ZIP delivery and every older feature.

## Upgrade

Run `AdvPrint-Pro-Setup-3.5.30.exe` over 3.5.29 (config / printers /
history / peers kept - the data folder is copied automatically),
chrome://extensions -> Reload (extension ID unchanged, same signing
key). The popup now shows the honest status at once; the console LAN
tab manages fixed peers without config.json.
'''

# ------------------------------------------------------------


def rep(path, old, new, count=1):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(old)
    assert n >= count, "%s: %d x %r" % (path, n, old[:60])
    t = t.replace(old, new, count)
    io.open(path, "w", encoding="utf-8", newline="\n").write(t)
    print("  %-52s ok" % os.path.relpath(path, ROOT))


def blanket(path):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(V_OLD)
    assert n > 0, "%s: no %s stamps" % (path, V_OLD)
    t = t.replace(V_OLD, V_NEW)
    io.open(path, "w", encoding="utf-8", newline="\n").write(t)
    print("  %-52s ok (%d stamps)" % (os.path.relpath(path, ROOT), n))


def bump_hub(path):
    """VERSION + VERSION_NAME in one hub twin."""
    t = io.open(path, encoding="utf-8").read()
    assert 'VERSION = "%s"' % V_OLD in t, path
    t = t.replace('VERSION = "%s"' % V_OLD, 'VERSION = "%s"' % V_NEW, 1)
    lines = t.split("\n")
    hit = 0
    for i, ln in enumerate(lines):
        if ln.startswith('VERSION_NAME = ("v%s' % V_OLD):
            lines[i] = VERSION_NAME_LINE
            hit += 1
            break
    assert hit == 1, "VERSION_NAME line not found in %s" % path
    io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("  %-52s ok" % os.path.relpath(path, ROOT))


def main():
    print("== bump %s -> %s ==" % (V_OLD, V_NEW))

    print("[1] installers")
    blanket(os.path.join(ROOT, "installer", "setup.nsi"))
    blanket(os.path.join(ROOT, "installer", "deb", "DEBIAN", "control"))

    print("[2] the version carrier files")
    vt = os.path.join(ROOT, "VERSION.txt")
    io.open(vt, "w", encoding="utf-8", newline="\n").write(
        "AdvPrint Pro (Advanced Printer) %s - built 2026-12-07\n"
        "by Bit Dream IT - Innovative Healthcare Solutions\n" % V_NEW)
    print("  %-52s ok" % "VERSION.txt")

    print("[3] the hub twins (VERSION + VERSION_NAME)")
    for rel in (os.path.join("tool", "unix", "hub", "advprint.py"),
                os.path.join("tool", "windows", "portable", "hub",
                             "advprint.py")):
        bump_hub(os.path.join(ROOT, rel))

    print("[4] CHANGELOG / README / START-HERE / API")
    ch = os.path.join(ROOT, "CHANGELOG.md")
    rep(ch, "## v%s - THE SIMPLE CONNECT - ONE ADDRESS + ONE TOKEN +"
            " ONE CONNECT (2026-12-07)" % V_OLD,
        CHANGELOG_ENTRY + "## v%s - THE SIMPLE CONNECT - ONE ADDRESS +"
        " ONE TOKEN + ONE CONNECT (2026-12-07)" % V_OLD)
    rd = os.path.join(ROOT, "README.md")
    rep(rd, "## What's new in v%s (THE SIMPLE CONNECT - one address +"
            " one token + one Connect)" % V_OLD,
        README_ENTRY + "## What's new in v%s (THE SIMPLE CONNECT - one"
        " address + one token + one Connect)" % V_OLD)
    st = os.path.join(ROOT, "START-HERE.txt")
    rep(st, "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_OLD,
        "AdvPrint Pro (Advanced Printer) v%s - START HERE" % V_NEW)
    rep(st, "QUICK NOTE ON v%s - THE SIMPLE CONNECT" % V_OLD,
        STARTHERE_NOTE + "QUICK NOTE ON v%s - THE SIMPLE CONNECT" % V_OLD)
    ap = os.path.join(ROOT, "docs", "API.md")
    rep(ap, "**v%s - THE SIMPLE CONNECT:**" % V_OLD,
        API_ENTRY + "**v%s - THE SIMPLE CONNECT:**" % V_OLD)

    print("[5] RELEASE-NOTES-v%s.md" % V_NEW)
    io.open(os.path.join(ROOT, "docs", "RELEASE-NOTES-v%s.md" % V_NEW),
            "w", encoding="utf-8", newline="\n").write(RELEASE_NOTES)
    print("  %-52s ok" % ("docs/RELEASE-NOTES-v%s.md" % V_NEW))

    print("[6] build-all.py step-27 comment block")
    ba = os.path.join(ROOT, "scripts", "build-all.py")
    step27 = '''#  27. v3.5.30 THE STEADY STATUS (the owner: "the extention
#      show offline when the hub is printing fine, wrong token
#      must say wrong token not offline, give the peers a simple
#      rest and move the data folder out of the tool folder").
#      (1) THE STEADY STATUS ENGINE (the extension): the background
#      owns the hub state - offline only after 3 failed /health
#      probes in a row (30 s state alarm), a short fail streak
#      answers the LAST GOOD snapshot, a wrong token answers
#      Wrong token and is NEVER offline, one successful print
#      flips straight back to online, the pill names the hub.
#      (2) THE LAN PEERS REST: GET/POST /api/peers +
#      /api/peers/remove + the console Peer PCs card manager +
#      the #peer= one-click hand-off bar. (3) THE DATA FOLDER
#      MOVE: %LOCALAPPDATA%\\AdvPrintPro / ~/.advprint-pro with
#      _migrate_legacy() (the old ~/.advprint folder copied once).
#      (4) THE PRINTTO BACKEND: ShellExecuteW printto when
#      SumatraPDF is missing.
'''
    t = io.open(ba, encoding="utf-8").read()
    assert "27. v3.5.30 THE STEADY STATUS" not in t
    anchor = "import argparse"
    assert anchor in t
    t = t.replace(anchor, step27 + anchor, 1)
    io.open(ba, "w", encoding="utf-8", newline="\n").write(t)
    print("  %-52s ok" % "scripts/build-all.py")

    print("[7] verify the extension stamps (bumped with the feature)")
    ext_checks = (
        ("extension/manifest.json", '"version": "%s"' % V_NEW),
        ("extension/popup.html", 'id="ver">v%s<' % V_NEW),
        ("extension/content/api.js", '_apVerFallback = "%s"' % V_NEW),
        ("extension/i18n.js", "v%s - UI language" % V_NEW),
    )
    for rel, needle in ext_checks:
        p = os.path.join(ROOT, rel)
        t = io.open(p, encoding="utf-8").read()
        assert needle in t, "%s misses %r" % (rel, needle)
        assert '"version": "%s"' % V_OLD not in t, (
            "%s still carries the old version" % rel)
        print("  %-52s ok" % rel)
    for rel in (os.path.join("extension", "options.html"),
                os.path.join("extension", "options.js"),
                os.path.join("extension", "background.js")):
        t = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        assert V_NEW in t and V_OLD not in t, rel
        print("  %-52s ok" % os.path.relpath(
            os.path.join(ROOT, rel), ROOT))

    print("[8] verify the hub twins stay byte-identical")
    a = io.open(os.path.join(ROOT, "tool", "unix", "hub", "advprint.py"),
                "rb").read()
    b = io.open(os.path.join(ROOT, "tool", "windows", "portable", "hub",
                             "advprint.py"), "rb").read()
    assert a == b, "the hub twins differ after the bump"
    print("  twins byte-identical                       ok")

    print("== bump done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
