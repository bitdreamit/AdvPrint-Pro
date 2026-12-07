#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro - patch 3.5.30 THE EXTENSION (steady status engine)
# THE MAIN FIX of 3.5.30 - the popup said "Hub offline" after ONE
# failed request while the hub printed fine. This patch:
#   1. background.js gains THE STEADY STATUS ENGINE: the background
#      owns the hub state (FAILS_BEFORE_OFFLINE = 3 failed /health
#      probes IN A ROW before "offline"; a 30 s state alarm re-probes
#      with every popup closed; a wrong token reports "auth" and is
#      NEVER offline; one successful print flips straight back to
#      online; the hub is named "Name (ip:port)"),
#   2. popup.js renders the named hub,
#   3. every extension version stamp moves 3.5.29 -> 3.5.30.
# The popup + options keep RENDERING through the hubStatus message -
# they never fetch on their own.
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = os.path.join(ROOT, "extension")

BG = os.path.join(EXT, "background.js")
POPUP = os.path.join(EXT, "popup.js")

ENGINE_BLOCK = '''/* ================= v3.5.30 THE STEADY STATUS ENGINE ==================
 * THE MAIN FIX of 3.5.30: the popup said "Hub offline" after ONE bad
 * request while the hub was printing fine. Now the BACKGROUND owns the
 * hub state (the popup + options only RENDER it through hubStatus):
 *   - only FAILS_BEFORE_OFFLINE failed /health probes IN A ROW report
 *     offline; a short fail streak answers with the LAST GOOD snapshot
 *     (flapping=true) instead of the scary offline pill,
 *   - a 30 s state alarm re-probes even with every popup closed,
 *   - a wrong token (401 anywhere) reports "auth" - Wrong token - and
 *     is NEVER reported as offline,
 *   - one successful print flips the state straight back to online,
 *   - the hub is named with its address: Name (ip:port).
 */
const FAILS_BEFORE_OFFLINE = 3;         // failed probes in a row -> offline
const STATE_ALARM = "advprint-state";   // the 30 s re-probe alarm
let HUBLASTGOOD = null;                 // last fully-good /health snapshot
let HUBSTATE = {
  ok: null,          // last probe result (null = never probed)
  fails: 0,          // consecutive failed probes
  auth: false,       // a 401 happened since the last success
  t: 0,              // last probe time (ms)
  reason: "",        // "" | "offline" | "slow" | "auth" | "flap"
  error: "",
  version: "", name: "", host: "", os: "", paused: null, pending: 0,
  share_lan: null, default_token_warning: false, lan_bind_addrs: [],
  active_url: "", active_is_center: false, hub_mode: "auto",
  hub_label: "", lan_used: false, self_ok: null, self_share_lan: null,
  flapping: false,
};

function stateAlarmOn() {
  try {
    chrome.alarms.get(STATE_ALARM, (a) => {
      if (!a) chrome.alarms.create(STATE_ALARM, { periodInMinutes: 0.5 });
    });
  } catch (_) { /* the alarm API never blocks printing */ }
}

/* fold a raw probe result into the steady state */
function markHubResult(st) {
  const now = Date.now();
  if (st && st.ok) {
    HUBLASTGOOD = Object.assign({}, st);
    HUBSTATE = Object.assign({}, HUBSTATE, st, {
      ok: true, fails: 0, auth: false, t: now,
      reason: "", error: "", flapping: false });
    return HUBSTATE;
  }
  const fails = (HUBSTATE.fails || 0) + 1;
  const offline = fails >= FAILS_BEFORE_OFFLINE;
  HUBSTATE = Object.assign({}, HUBSTATE, {
    ok: false, fails, t: now,
    reason: (st && st.reason === "slow") ? "slow"
          : (st && st.reason === "auth") ? "auth"
          : offline ? "offline" : "flap",
    error: (st && st.error) || "",
    flapping: !offline });
  return HUBSTATE;
}

/* one successful print = the hub talks = back online instantly */
function markHubOk() {
  HUBSTATE = Object.assign({}, HUBSTATE, {
    ok: true, fails: 0, auth: false, t: Date.now(),
    reason: "", error: "", flapping: false });
}

/* a 401 anywhere means WRONG TOKEN - the hub is RUNNING, never offline */
function markHubAuth() {
  HUBSTATE = Object.assign({}, HUBSTATE, { auth: true, reason: "auth" });
}

/* the composed status answer for every viewer */
function stateReply(st) {
  const out = Object.assign({}, st);
  if (HUBSTATE.auth && !out.ok) {
    out.reason = "auth";
    out.error = out.error || "wrong token - the hub is running";
  }
  return out;
}

/* the hub's name for the pill: Name (ip:port) */
function hubLabel(st) {
  let host = "";
  try {
    host = new URL(st.active_url || "").host || "";
  } catch (_) {
    host = String(st.active_url || "").replace(/^https?:\\/\\//, "");
  }
  const nm = st.host || st.name || "";
  return nm ? (host ? nm + " (" + host + ")" : nm) : host;
}

/* one /health probe (the old hubStatus probe, now shared) */
async function probeHubBase(base) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 8000);
  try {
    const r = await fetch(base.replace(/\\/+$/, "") + "/health",
                          { cache: "no-store", signal: ctl.signal });
    const d = await r.json();
    return d && d.ok ? d
      : { ok: false, reason: "offline", error: "HTTP " + r.status };
  } catch (e) {
    const slow = e && e.name === "AbortError";
    return { ok: false,
             reason: slow ? "slow"
               : e && e.locked ? "locked"
               : e && e.auth ? "auth"
               : "offline",
             error: slow ? "hub is listening but /health did not "
                           + "answer within 8 s - still starting"
                         : (e && e.message) || String(e) };
  } finally {
    clearTimeout(timer);
  }
}

/* THE one probe path: the 30 s alarm + every hubStatus ask share it,
 * so the state never flaps between viewers. A fresh cached answer
 * (younger than 10 s) is reused unless force=true. */
async function refreshHubState(force) {
  const cfgS = await loadCfg();
  const now = Date.now();
  if (!force && HUBSTATE.t && now - HUBSTATE.t < 10000) {
    return stateReply(HUBSTATE);
  }
  const lanUsed = cfgS.lanSend === true && !!cfgS.hubUrlLan;
  const selfSt = await probeHubBase(cfgS.hubUrl || DEFAULTS.hubUrl);
  let st;
  if (lanUsed) {
    const lanSt = await probeHubBase(cfgS.hubUrlLan);
    st = Object.assign({}, lanSt, {
      lan_used: true,
      lan_url: cfgS.hubUrlLan,
      lan_ok: lanSt.ok,
      lan_reason: lanSt.reason || "",
      self_ok: selfSt.ok,
      self_version: selfSt.version || "",
      self_share_lan: selfSt.share_lan,
      self_paused: selfSt.paused,
      ok: lanSt.ok });
    if (!lanSt.ok && selfSt.ok) {
      st.error = "the LAN PC is not reachable (" +
        (lanSt.error || lanSt.reason || "offline") + ") - " +
        "the Self PC hub is fine; turn Share Send OFF to " +
        "print on this PC";
    }
  } else {
    st = Object.assign({}, selfSt, {
      lan_used: false,
      self_ok: selfSt.ok,
      self_share_lan: selfSt.share_lan });
  }
  const folded = markHubResult(st);
  /* steady status: while the fail streak is short, answer with the
   * LAST GOOD snapshot (flapping=true) instead of "offline" */
  const answer = (!folded.ok && folded.reason === "flap" && HUBLASTGOOD)
    ? Object.assign({}, HUBLASTGOOD, {
        flapping: true, fails: folded.fails, ok: true,
        lan_used: folded.lan_used, lan_ok: st.lan_ok,
        lan_reason: st.lan_reason || "",
        self_ok: st.self_ok, self_share_lan: st.self_share_lan,
        error: "" })
    : folded;
  const actS = await activeHub(cfgS);
  answer.active_url = actS.url;
  answer.active_is_center = !!actS.isCenter;
  answer.hub_mode = actS.mode;
  answer.hub_label = hubLabel(answer);
  HUBSTATE = Object.assign({}, HUBSTATE, answer);
  return stateReply(answer);
}

'''

HUBSTATUS_NEW = '''        case "hubStatus": {
          // v2.6.2: structured failure (offline vs 401 vs slow) - kept.
          // v3.5.30 THE STEADY STATUS ENGINE: the probe moved into
          // refreshHubState() (top of this file) so the 30 s state
          // alarm and every viewer share ONE state. The popup and the
          // options page only RENDER this answer - they never fetch on
          // their own, and ONE failed probe never flips the pill:
          // offline is declared only after FAILS_BEFORE_OFFLINE failed
          // probes IN A ROW, a wrong token answers "auth" (never
          // offline) and one good probe/print resets everything.
          try {
            const out = await refreshHubState(msg && msg.force === true);
            reply(out);
          } catch (e) {
            reply({ ok: false, reason: "offline",
                    error: (e && e.message) || String(e) });
          }
          break;
        }
'''

POPUP_OLD = '''    $("stat").textContent = (st.lan_used
      ? `Printing on LAN PC - hub v${st.version}`
      : `Connected - hub v${st.version} on ${st.os}`) +
      (_activeIsCenter ? AdvPrintI18n.t("popStatusCenter") : "");'''

POPUP_NEW = '''    // v3.5.30: the hub is NAMED with its address - "AI-Lab (192.168.1.100:9235)"
    $("stat").textContent = (st.hub_label
      ? (st.lan_used ? `Printing via ${st.hub_label}`
                     : `Connected - ${st.hub_label}`)
      : (st.lan_used ? `Printing on LAN PC - hub v${st.version}`
                     : `Connected - hub v${st.version} on ${st.os}`)) +
      (_activeIsCenter ? AdvPrintI18n.t("popStatusCenter") : "");'''


def span_replace(t, start_anchor, end_anchor, new_block, what):
    i = t.find(start_anchor)
    j = t.find(end_anchor, i + len(start_anchor))
    assert i >= 0 and j > i, "anchors not found for %s" % what
    return t[:i] + new_block + t[j:]


def rep(path, old, new, count=1):
    t = io.open(path, encoding="utf-8").read()
    n = t.count(old)
    assert n >= count, "%s: %d x %r" % (path, n, old[:70])
    t = t.replace(old, new, count)
    io.open(path, "w", encoding="utf-8", newline="").write(t)
    print("  %-44s ok" % os.path.basename(path) + ": " + old.strip().splitlines()[0][:34])
    return t


def main():
    print("== patch 3.5.30 THE EXTENSION ==")

    # ---- background.js ----
    t = io.open(BG, encoding="utf-8").read()

    # 1. the engine block before the offline retry queue section
    anchor = "/* ---------------- offline retry queue (v2.0) ------------------------ */"
    assert t.count(anchor) == 1
    t = t.replace(anchor, ENGINE_BLOCK + anchor, 1)
    print("  background.js: steady status engine        ok")

    # 2. the alarm listener handles the state alarm
    old = "  if (alarm && alarm.name === VERIFY_ALARM) {"
    assert t.count(old) == 1
    t = t.replace(old,
                  "  if (alarm && alarm.name === STATE_ALARM) {\n"
                  "    refreshHubState().catch(() => {});\n"
                  "  }\n" + old, 1)
    print("  background.js: state alarm listener        ok")

    # 3. a 401 anywhere feeds the engine (auth, never offline)
    old = ("    err.auth = res.status === 401;\n"
           "    err.locked = res.status === 429;\n")
    assert t.count(old) == 1
    t = t.replace(old,
                  "    err.auth = res.status === 401;\n"
                  "    err.locked = res.status === 429;\n"
                  "    // v3.5.30 THE STEADY STATUS: a 401 anywhere means WRONG\n"
                  "    // TOKEN - the hub is RUNNING, never offline. The engine\n"
                  "    // reports \"auth\" until the next success.\n"
                  "    if (err.auth) markHubAuth();\n", 1)
    print("  background.js: 401 -> markHubAuth          ok")

    # 4. one successful print = back online instantly
    old = ('    return hubFetch("/print", sendOpts, target)\n'
           '      .catch(async (e) => {')
    assert t.count(old) == 1
    t = t.replace(old,
                  '    return hubFetch("/print", sendOpts, target)\n'
                  '      .then((out) => {\n'
                  '        // v3.5.30 THE STEADY STATUS: one successful print =\n'
                  '        // the hub talks = straight back to online (no waiting\n'
                  '        // for the next three probes).\n'
                  '        markHubOk();\n'
                  '        return out;\n'
                  '      })\n'
                  '      .catch(async (e) => {', 1)
    print("  background.js: print success -> markHubOk  ok")

    # 5. the hubStatus case routes through the engine
    t = span_replace(t, '        case "hubStatus": {',
                     '        case "retryInfo": {',
                     HUBSTATUS_NEW + "\n", "hubStatus case")
    print("  background.js: hubStatus -> engine         ok")

    # 6. onStartup (sync listener) arms the state alarm
    old = ("chrome.runtime.onStartup.addListener(() => {\n"
           "  try { chrome.alarms.create(HUB_SYNC_ALARM, { periodInMinutes: 5 }); }\n"
           "  catch (_) {}\n")
    assert t.count(old) == 1
    t = t.replace(old,
                  "chrome.runtime.onStartup.addListener(() => {\n"
                  "  try { chrome.alarms.create(HUB_SYNC_ALARM, { periodInMinutes: 5 }); }\n"
                  "  catch (_) {}\n"
                  "  // v3.5.30 THE STEADY STATUS: the 30 s re-probe alarm\n"
                  "  try { chrome.alarms.create(STATE_ALARM, { periodInMinutes: 0.5 }); }\n"
                  "  catch (_) {}\n", 1)
    print("  background.js: onStartup arms the alarm    ok")

    # 7. onInstalled + onStartup(async) + worker wake probe once
    old = '  await flushRetries("installed");\n'
    assert t.count(old) == 1
    t = t.replace(old,
                  '  await flushRetries("installed");\n'
                  '  try { await refreshHubState(true); } catch (_) {}   // v3.5.30 state engine\n', 1)
    old = '  await flushRetries("startup");\n'
    assert t.count(old) == 1
    t = t.replace(old,
                  '  await flushRetries("startup");\n'
                  '  try { await refreshHubState(true); } catch (_) {}   // v3.5.30 state engine\n', 1)
    old = 'checkForExtensionUpdate("worker-wake");   // v3.5.12: auto-check by default'
    assert t.count(old) == 1
    t = t.replace(old,
                  'stateAlarmOn();                           // v3.5.30: keep the state alarm alive\n'
                  'refreshHubState().catch(() => {});        // v3.5.30: probe when the worker wakes\n'
                  + old, 1)
    print("  background.js: boot hooks                  ok")

    io.open(BG, "w", encoding="utf-8", newline="").write(t)

    # ---- popup.js ----
    t = io.open(POPUP, encoding="utf-8").read()
    assert t.count(POPUP_OLD) == 1
    t = t.replace(POPUP_OLD, POPUP_NEW, 1)
    io.open(POPUP, "w", encoding="utf-8", newline="").write(t)
    print("  popup.js: named hub status line            ok")

    # ---- version stamps 3.5.29 -> 3.5.30 ----
    for name in ("manifest.json", "background.js", "popup.html", "popup.js",
                 "options.html", "options.js", "i18n.js", "content/api.js"):
        p = os.path.join(EXT, name)
        t = io.open(p, encoding="utf-8").read()
        n = t.count("3.5.29")
        if n:
            t = t.replace("3.5.29", "3.5.30")
            io.open(p, "w", encoding="utf-8", newline="").write(t)
        print("  %-44s %d stamp(s)" % (name, n))

    print("== extension patch done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
