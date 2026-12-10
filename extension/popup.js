/* AdvPrint Pro - popup logic (ONE design, v3.4.8)
 * PRINTER SELECTOR (change-only set-default, never on popup
 * open/reload), RELOAD button, NETWORK icon in the header (LAN share
 * state at a glance) and a refresh() in-flight guard so popup reloads
 * can no longer stack duplicate hub calls ("cmd runs multiple times").
 * The LAN switch is labelled SHARING now and carries the network/
 * connection icon (popup.html).
 * v3.4.6 PRINTER MEMORY: the selector used to fall back to the FIRST
 * printer on every popup open/reload because it read "default_printer"
 * - a field the hub never sends (the hub answers "default"). Fixed,
 * and the popup now also REMEMBERS the last printer the user picked
 * (chrome.storage.local advLastPrinter) and auto-selects it on the
 * next open when the hub's default is unknown; the OS default is
 * marked in the list. Selecting a printer still sends the set-default
 * command exactly once per real change.
 * v3.5.28 THE SETUP PANEL + THE ONE CHOICE PER HUB:
 *  - the status pill grows a SETUP toggle that shows/hides the hub
 *    panel (This PC hub vs Center / other PC hub + address + token);
 *    Connect switches hubs in one click, the panel auto-hides on
 *    success and the open/closed state is remembered (advSetupOpen);
 *  - the printer memory becomes PER HUB IP (advPrinterMem keyed by
 *    the ACTIVE hub's host:port) - the center hub keeps its own
 *    remembered printer, this PC's hub another one; the default on
 *    open stays the hub's (center hub's) default printer;
 *  - the extension's OWN print history is kept PER HUB too
 *    (advHistoryMem, updated on every job - see background.js). */
const $ = (id) => document.getElementById(id);
let paused = false;
let _refreshBusy = false;        // v3.3.4: one refresh at a time
let _printerMap = [];            // hub printer names, in hub order
let _printerApplied = "";        // default the hub currently reports
let _settingPrinter = false;     // v3.3.4: one set-default in flight
let _lastListenAddr = "";        // v3.3.4: hub LAN listen addr (icon/label)
let _activeHubKey = "";         // v3.5.28: host:port of the ACTIVE hub
let _activeIsCenter = false;     // v3.5.28: the active hub is the center

function msg(text, cls) {
  const el = $("msg");
  el.textContent = text || "";
  el.className = cls || "";
}

function send(m) {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage(m, (r) => resolve(r || { ok: false, error: "no response" }));
  });
}

/* v3.5.28: the PER-HUB storage key - the ACTIVE hub's host:port.
 * The same extension talks to different hubs (this PC's hub, the
 * center hub, another PC's hub) - every hub keeps its OWN remembered
 * printer + its OWN slice of the extension history, separated by the
 * hub's network ip:port. */
function hubKeyOf(url) {
  try {
    const u = new URL(String(url || ""));
    return u.host || String(url || "").replace(/^https?:\/\//, "");
  } catch (_) {
    return String(url || "").replace(/^https?:\/\//, "").replace(/\/+$/, "");
  }
}

/* ---------- v3.5.31 THE SIMPLE CONNECT ----------
 * The status pill's Setup link shows/hides the hub panel:
 *   - "This PC hub"   -> hubMode=auto (this PC's hub; when it is down
 *     and a center is configured, printing flows to the center);
 *   - "Center / other PC" -> hubMode=center + centerUrl (+ token).
 * Connect switches the hub in ONE click, the panel auto-hides on
 * success (like the owner's demo), and the open/closed state is
 * remembered in chrome.storage.local (advSetupOpen) so a user who
 * lives in the panel keeps seeing it. */
const SETUP_OPEN_KEY = "advSetupOpen";

function setupSrc() {
  const r = document.querySelector('input[name="hubSrc"]:checked');
  return (r && r.value) || "local";
}

function setSetupOpen(open, focusInput) {
  const panel = $("setupPanel"), t = $("setup");
  panel.hidden = !open;
  t.setAttribute("aria-expanded", String(open));
  t.textContent = open ? AdvPrintI18n.t("popSetupHide")
                       : AdvPrintI18n.t("popSetup");
  chrome.storage.local.set({ [SETUP_OPEN_KEY]: open ? "1" : "0" })
    .catch(() => {});
  if (open) prefillSetup();
  if (open && focusInput) $("hubUrlInp").focus();
}

function prefillSetup() {
  send({ type: "getCfg" }).then((r) => {
    const c = (r && r.ok && r.cfg) || {};
    const center = String(c.hubMode || "") === "center" && c.centerUrl;
    document.querySelector('input[name="hubSrc"][value="center"]')
      .checked = !!center;
    document.querySelector('input[name="hubSrc"][value="local"]')
      .checked = !center;
    const inp = $("hubUrlInp");
    /* v3.5.31 THE SIMPLE CONNECT: the address field is ALWAYS
     * editable - the mode is picked FOR the user from what is
     * typed, nobody has to understand the two modes first. */
    inp.value = center ? String(c.centerUrl || "") : "";
    inp.placeholder = "http://127.0.0.1:9235 (this PC) or"
                    + " http://192.168.1.102:9235 (center PC)";
  }).catch(() => {});
}

$("setup").addEventListener("click", (e) => {
  e.preventDefault();
  setSetupOpen($("setupPanel").hidden, true);
});

document.querySelectorAll('input[name="hubSrc"]').forEach((r) => {
  r.addEventListener("change", () => {
    const inp = $("hubUrlInp");
    inp.placeholder = setupSrc() === "center"
      ? "http://192.168.1.102:9235"
      : "http://127.0.0.1:9235";
  });
});

$("bConnectHub").addEventListener("click", async () => {
  const inp = $("hubUrlInp"), tok = $("hubTokInp");
  inp.classList.remove("bad");
  if (setupSrc() === "center") {
    let v = inp.value.trim().replace(/\/+$/, "");
    if (v && !/^https?:\/\//i.test(v)) v = "http://" + v;
    let ok = false;
    try {
      const u = new URL(v);
      ok = (u.protocol === "http:" || u.protocol === "https:")
           && !!u.hostname;
    } catch (_) { ok = false; }
    if (!ok) {
      inp.classList.add("bad");
      inp.focus();
      msg(AdvPrintI18n.t("popSetupBad"), "err");
      return;
    }
    msg(AdvPrintI18n.t("popSetupConnecting"), "info");
    const r = await send({ type: "hubConnect", mode: "center",
                           url: v, token: tok.value.trim() });
    if (r && r.ok) {
      _activeIsCenter = !!r.active_is_center;
      _activeHubKey = hubKeyOf(r.active_url || v);
      /* v3.5.31 THE SIMPLE CONNECT: the hub's OWN answer names it -
       * the user sees WHICH hub answered and that printing is live */
      msg("Connected" + (r.hub_name ? " - " + r.hub_name : "")
          + (r.hub_version ? " (hub v" + r.hub_version + ")" : "")
          + " - printing through " + v.replace(/^https?:\/\//, ""),
          "ok");
      setSetupOpen(false);            // auto-hide on success (the demo way)
      refresh();
      loadPrinters();
    } else {
      inp.classList.add("bad");
      /* v3.5.31: the EXACT reason - wrong token vs firewall vs down */
      msg((r && r.error) ? r.error
                         : AdvPrintI18n.t("popSetupFail"), "err");
    }
    return;
  }
  // This PC hub - back to the local ladder (auto: local when it
  // answers, the center only when this PC's hub is down)
  msg(AdvPrintI18n.t("popSetupConnecting"), "info");
  const r = await send({ type: "hubConnect", mode: "local" });
  if (r && r.ok) {
    _activeIsCenter = !!r.active_is_center;
    _activeHubKey = hubKeyOf(r.active_url || "");
    msg(AdvPrintI18n.t("popSetupOkLocal"), "info");
    setSetupOpen(false);
  } else {
    msg(AdvPrintI18n.t("popSetupSavedLocal"), "err");
  }
  refresh();
  loadPrinters();
});

$("hubUrlInp").addEventListener("keydown", (e) => {
  if (e.key === "Enter") $("bConnectHub").click();
});
$("hubTokInp").addEventListener("keydown", (e) => {
  if (e.key === "Enter") $("bConnectHub").click();
});
$("hubUrlInp").addEventListener("input", () => {
  $("hubUrlInp").classList.remove("bad");
  /* v3.5.31 THE SIMPLE CONNECT: the radio picks ITSELF from the
   * typed address - loopback = this PC's hub, anything else =
   * another PC's hub (the center). No mode knowledge needed. */
  const v = $("hubUrlInp").value.trim();
  if (!v) return;
  let host = "";
  try {
    const u = new URL(/^https?:\/\//i.test(v) ? v : "http://" + v);
    host = u.hostname;
  } catch (_) { host = ""; }
  const isLoopback = /^(localhost|127\.|0\.0\.0\.0|::1|\[::1\]|\[::\])$/i
    .test(host);
  const pick = document.querySelector('input[name="hubSrc"][value="'
    + (isLoopback ? "local" : "center") + '"]');
  if (pick) pick.checked = true;
});

/* v3.5.28: restore the remembered open state (the panel the user
 * left open last time opens again - storage-backed, not localStorage,
 * so it survives popup reloads AND extension updates). */
chrome.storage.local.get({ [SETUP_OPEN_KEY]: "0" }).then((v) => {
  if (v[SETUP_OPEN_KEY] === "1") setSetupOpen(true, false);
}).catch(() => {});

/* ---------- v2.0: offline banner + retry queue ---------- */
function showOffline(on, count) {
  const b = $("offlineBanner");
  b.classList.toggle("show", !!on);
  if (on) {
    const n = count || 0;
    $("offlineText").textContent = AdvPrintI18n.t("popOffline") +
      (n ? " - " + n + " " + AdvPrintI18n.t("popRetryCount") : "");
  }
}

function showTokenWarning(on, mode) {
  $("tokenBanner").classList.toggle("show", !!on);
  if (on) {
    // v2.1.0: mode "token"=401, "locked"=429, "default"=legacy token
    $("tokenText").textContent = mode === "token"
      ? AdvPrintI18n.t("popTokenBad")
      : mode === "locked"
        ? AdvPrintI18n.t("popTokenLocked")
        : AdvPrintI18n.t("popTokenWarn");
  }
}

$("bRetry").addEventListener("click", async () => {
  msg("Retrying parked jobs...", "info");
  const r = await send({ type: "flushRetries" });
  if (r.ok) msg((r.sent || 0) + " job(s) delivered to the hub", "info");
  showOffline(false);
  refresh();
});

$("bTokenHelp").addEventListener("click", () => {
  // v3.2.5: the options page is BRANDING ONLY - it opens the console
  // automatically, and it shows its token field exactly when the hub
  // refuses the saved token (the right place to paste a new one).
  chrome.runtime.openOptionsPage();
});

/* v2.6.2: ONE-CLICK token fix straight from the popup. The hub keeps
 * refusing our stored token (401) - ask it for the current token via
 * /token/current (loopback only) and retry. No Options visit needed. */
$("bFixToken").addEventListener("click", async () => {
  const b = $("bFixToken");
  b.disabled = true;
  msg(AdvPrintI18n.t("popFixTokenWorking"), "info");
  const r = await send({ type: "tokenDetect" });
  b.disabled = false;
  if (r && r.ok) {
    msg(AdvPrintI18n.t("popFixTokenOk"), "info");
    await chrome.storage.local.remove("authProblem");
    refresh();
  } else {
    msg(AdvPrintI18n.t("popFixTokenFail") +
        "  [" + ((r && r.error) || "?") + "]", "err");
  }
});

/* ---------- master switches (Enable / Queue Mode / LAN sharing) ---- */
function renderEnabledState(off) {
  document.body.classList.toggle("off", off);
  $("swEnabledRow").classList.toggle("off", off);
  $("swEnabledSub").textContent = off ? AdvPrintI18n.t("popEnabledOff")
                                      : AdvPrintI18n.t("popEnabledOn");
  ["bPage", "bFile", "bShot", "bTest"].forEach((id) => { $(id).disabled = off; });
  $("bPause").disabled = off;
}

async function loadSwitches() {
  const cfg = await send({ type: "getCfg" });
  if (!cfg.ok) return;
  const off = cfg.cfg.enabled === false;
  $("swEnabled").checked = !off;
  $("swQueue").checked = cfg.cfg.queueMode !== false;
  // v3.0.6: the auto-print rules switch was REMOVED from the popup - it
  // lives in Options only now (Rules tab power switch + General > Power
  // switches, one shared setting). Manual prints from this popup
  // keep working either way; pausing only stops the HIDDEN auto work.
  // v3.0.2: the window.print() hook switch lives ONLY in Options >
  // Power switches now (setting key: hookPrint) - the popup row was
  // removed to keep the popup lean; the hookPrint setting itself and
  // its behaviour are unchanged.
  // v2.8: Share SEND Mode = the print ROUTE (LAN PC vs this PC).
  // Share RECEIVE state comes from the hub in refresh() (self share_lan).
  $("swShareTx").checked = cfg.cfg.lanSend === true;
  await renderShareTxState(cfg.cfg.lanSend === true, cfg.cfg);
  renderEnabledState(off);
}

async function renderShareTxState(on, cfg) {
  let sub;
  if (!on) {
    sub = AdvPrintI18n.t("popShareTxOff");
  } else {
    const c = cfg || (await send({ type: "getCfg" })).cfg || {};
    sub = c.hubUrlLan
      ? (AdvPrintI18n.t("popShareTxOnLan") + " " + c.hubUrlLan)
      : AdvPrintI18n.t("popShareTxNoUrl");
  }
  $("swShareTxSub").textContent = sub;
  $("swShareTxRow").classList.toggle("off", !on);
}

function renderShareRxState(on, reachable, listenAddr) {
  const sw = $("swShareRx");
  sw.checked = !!on;
  sw.disabled = !reachable;
  let sub;
  if (!reachable) {
    sub = AdvPrintI18n.t("popShareRxOffline");
  } else if (on) {
    // v3.3.4: SHOW the LAN address the hub is actually listening on -
    // "Share Receive Mode to LAN" made visible (hub /health lan_bind_ip)
    const ip = listenAddr || "";
    sub = AdvPrintI18n.t("popShareRxOn") +
          (ip ? (" - " + AdvPrintI18n.t("popShareRxListen") + " " + ip) : "");
  } else {
    sub = AdvPrintI18n.t("popShareRxOff");
  }
  $("swShareRxSub").textContent = sub;
  $("swShareRxRow").classList.toggle("off", reachable ? !on : true);
}

/* v3.3.4: the NETWORK icon in the header - gray = hub offline, green =
 * hub on this PC, teal (pulsing) = Share Receive is ON and the hub
 * listens on the LAN, so other PCs and phones can send jobs. The
 * tooltip names the state and the listening address. Click = reload. */
function renderNetIcon(state, detail) {
  const el = $("netIcon");
  if (!el) return;                    // future-proof: header icon optional
  el.classList.remove("on", "lan");
  if (state === "lan") el.classList.add("lan");
  else if (state === "on") el.classList.add("on");
  el.title = detail || "";
}

/* ---------- v3.4.6: PRINTER SELECTOR (change-only set-default +
 * last-used memory) ----------------------------------------------
 * The hub's printer list fills the <select>. Selection priority on
 * open/reload:
 *   1. the hub's CURRENT OS default ("default" - v3.4.6 field fix;
 *      the old code read "default_printer", which the hub never
 *      sends, so the FIRST printer was always shown);
 *   2. the LAST printer the user picked here (chrome.storage
 *      advLastPrinter - survives popup close/reopen);
 *   3. the first printer in the list.
 * The OS default is marked "[default]" in the list. The set-default
 * command is sent ONLY when the user picks a DIFFERENT printer:
 *   - popup open/reload only SELECTS an option programmatically, and a
 *     programmatic value set fires no change event;
 *   - even if something re-enters, the _printerApplied guard blocks a
 *     repeat for the same printer, and _settingPrinter blocks parallel
 *     calls - so the OS setter command runs exactly once per real
 *     change ("cmd run multiple" is impossible from this popup);
 *   - the hub endpoint itself is idempotent since v3.3.4 (already-
 *     default answers instantly with zero commands). */
async function loadPrinters() {
  const sel = $("selPrinter");
  // v3.5.28: WHICH hub is active (this PC's hub or the center / other
  // PC's hub) decides WHICH remembered printer choice applies
  try {
    const ah = await send({ type: "activeHub" });
    if (ah && ah.ok) {
      _activeHubKey = ah.key || _activeHubKey;
      _activeIsCenter = !!ah.isCenter;
    }
  } catch (_) { /* keep the last known key */ }
  const r = await send({ type: "hubPrinters" });
  if (!r || !r.ok || !Array.isArray(r.printers) || !r.printers.length) {
    _printerMap = [];
    _printerApplied = "";
    sel.innerHTML = "";
    const o = document.createElement("option");
    o.value = "";
    o.textContent = AdvPrintI18n.t("popPrinterNone");
    sel.appendChild(o);
    sel.disabled = true;
    sel.title = AdvPrintI18n.t("popPrinterNoneSub");
    return;
  }
  _printerMap = r.printers.map((p) => p.name).filter(Boolean);
  // v3.4.6 FIELD FIX: the hub reports the default as "default"
  // ("default_printer" never existed - the selector ignored it and
  // always showed the first printer). Read both, prefer the real one.
  _printerApplied = r.default || r.default_printer || "";
  // v3.4.6: the remembered choice - what THIS popup last picked
  // v3.5.28 THE ONE CHOICE PER HUB: the memory is keyed by the ACTIVE
  // hub's ip:port (advPrinterMem) - the center hub keeps its own
  // remembered printer, this PC's hub another one. The legacy single
  // advLastPrinter stays the fallback (old installs migrate over).
  // The DEFAULT on open stays the hub's (center hub's) default
  // printer - the remembered choice applies only when the hub's
  // default is unknown/absent from the list.
  const mem = await chrome.storage.local
    .get({ advLastPrinter: "", advPrinterMem: {} })
    .catch(() => ({ advLastPrinter: "", advPrinterMem: {} }));
  const perHub = (mem.advPrinterMem && _activeHubKey
                  ? mem.advPrinterMem[_activeHubKey] : "") || "";
  const remembered = perHub || mem.advLastPrinter || "";
  let wanted = "";
  if (_printerMap.includes(_printerApplied)) wanted = _printerApplied;
  else if (remembered && _printerMap.includes(remembered))
    wanted = remembered;
  else wanted = _printerMap[0] || "";
  const fromMemory = wanted !== _printerApplied && wanted === remembered;
  sel.innerHTML = "";
  for (const p of r.printers) {
    if (!p.name) continue;
    const o = document.createElement("option");
    o.value = p.name;
    o.textContent = p.name +
      (p.is_default
        ? "  [" + AdvPrintI18n.t("popPrinterDefaultTag") + "]"
        : "") +
      (p.status && p.status !== "unknown"
        ? "  (" + p.status + ")" : "");
    sel.appendChild(o);
  }
  // programmatic select - fires NO change event, so nothing is sent
  sel.value = wanted;
  sel.disabled = false;
  // v3.3.4 ONE design: the applied default lives in the tooltip (the
  // design has no sub-label under the selector)
  sel.title = fromMemory
    ? (AdvPrintI18n.t("popPrinterLastUsed") + " " + wanted +
       " - picking another printer makes THAT the OS default")
    : _printerApplied
      ? (AdvPrintI18n.t("popPrinterNow") + " " + _printerApplied +
         " - picking another printer makes THAT the OS default")
      : AdvPrintI18n.t("popPrinterNoDefault");
}

$("selPrinter").addEventListener("change", async () => {
  const sel = $("selPrinter");
  const name = sel.value;
  // change-ONLY guard 1: same printer as the hub already reports ->
  // nothing to do (this is what stops re-runs on reload/re-entry)
  if (!name || _settingPrinter || name === _printerApplied) return;
  _settingPrinter = true;
  sel.disabled = true;
  msg(AdvPrintI18n.t("popPrinterSetting"), "info");
  const r = await send({ type: "hubSetDefault", printer: name });
  _settingPrinter = false;
  sel.disabled = false;
  if (r && r.ok) {
    _printerApplied = r.default || name;
    // v3.4.6: remember the choice - the next popup open auto-selects it
    // v3.5.28: remembered PER HUB (keyed by this hub's ip:port) - the
    // center hub's choice never overwrites this PC's hub choice
    chrome.storage.local.get({ advPrinterMem: {} }).then((m) => {
      const d = (m && m.advPrinterMem) || {};
      if (_activeHubKey) d[_activeHubKey] = name;
      chrome.storage.local.set({ advPrinterMem: d,
                                 advLastPrinter: name }).catch(() => {});
    }).catch(() => {});
    sel.value = _printerMap.includes(_printerApplied)
      ? _printerApplied : sel.value;
    sel.title = AdvPrintI18n.t("popPrinterNow") + " " + _printerApplied;
    msg((r.unchanged ? AdvPrintI18n.t("popPrinterAlready")
                     : AdvPrintI18n.t("popPrinterSetOk")) +
        " " + _printerApplied, "info");
  } else {
    // revert the visible selection to what the hub still reports
    sel.value = _printerMap.includes(_printerApplied)
      ? _printerApplied : sel.value;
    msg(AdvPrintI18n.t("popPrinterSetFail") +
        "  [" + ((r && r.error) || "?") + "]", "err");
  }
});

/* v3.3.4: the Reload button (the arrow next to the printer selector)
 * - re-reads hub state, switches, printers and jobs. It NEVER sends a
 * set-default command (loadPrinters only fills + selects). The
 * spinning arrow shows it is working. The header NETWORK icon
 * reloads too. */
async function reloadAll(btn) {
  const b = btn || $("bRefreshPrinters");
  if (!b || b.classList.contains("spin")) return;   // one at a time
  b.classList.add("spin");
  b.disabled = true;
  try {
    await Promise.all([loadSwitches(), refresh()]);
    await loadPrinters();
  } finally {
    b.classList.remove("spin");
    b.disabled = false;
  }
}
$("bRefreshPrinters").addEventListener("click", () =>
  reloadAll($("bRefreshPrinters")));
const _netIcon = $("netIcon");
if (_netIcon) _netIcon.addEventListener("click", () => reloadAll(_netIcon));

$("swEnabled").addEventListener("change", async () => {
  const on = $("swEnabled").checked;
  /* v3.5.10 ONE POWER SWITCH: this popup switch and the console (ONE UI)
   * switch are THE SAME switch - saveCfg writes the local setting and
   * background.js pushes it into the hub's ext_prefs mirror within a
   * second (retried every minute while the hub is offline), so the
   * Console - and every other paired browser - follows immediately.
   * The old one-way storage write is gone: no more auto-revert after
   * 5 minutes, no more different operations on popup vs console. */
  await send({ type: "saveCfg", patch: { enabled: on } });
  renderEnabledState(!on);
  msg(on ? "AdvPrint enabled - same switch as the Console, synced"
         : "AdvPrint disabled - nothing will print (synced to the Console)",
      "info");
});

$("swQueue").addEventListener("change", async () => {
  const on = $("swQueue").checked;
  /* v3.5.10 ONE POWER SWITCH: same operation as the console switch -
   * the change lands in the hub ext_prefs mirror and the console Queue
   * tab card shows the new mode live (see renderQueueMode there). */
  await send({ type: "saveCfg", patch: { queueMode: on } });
  $("swQueueSub").textContent = on
    ? AdvPrintI18n.t("popQueueOn")
    : AdvPrintI18n.t("popQueueOff");
  msg(on ? AdvPrintI18n.t("popQueueOnMsg")
         : AdvPrintI18n.t("popQueueOffMsg"), "info");
});

/* v3.5.10 ONE POWER SWITCH: live mirror - when the Console (or another
 * paired browser / the Options page) flips a switch, this popup follows
 * within a second instead of showing the stale value until reopening. */
chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.enabled || changes.queueMode) {
    loadSwitches().catch(() => {});
  }
});

/* v3.0.6: the popup rules switch was removed - the power switch for all
 * auto-print rules lives in Options (Rules tab + General > Power
 * switches). Pausing stops only the HIDDEN auto work; every manual
 * print (this popup's buttons, right-click menu) keeps working. */

/* v2.7.0: Share Receive Mode - hub-side share_lan (accept jobs from
 * other PCs on the LAN). Saved straight into the hub config; a hub
 * restart applies the new listener binding. */
$("swShareRx").addEventListener("change", async () => {
  const on = $("swShareRx").checked;
  const r = await send({ type: "hubConfigSet", patch: { share_lan: on } });
  if (r && r.ok) {
    renderShareRxState(on, true);
    msg(AdvPrintI18n.t(on ? "popShareRxMsgOn" : "popShareRxMsgOff"), "info");
  } else {
    $("swShareRx").checked = !on;
    msg("Failed: " + ((r && r.error) || "hub offline") +
        "  (start AdvPrint Pro first)", "err");
  }
});

/* v3.0.2: the popup window.print() hook toggle was removed - the switch
 * lives in Options > Power switches > Intercept window.print(). */

/* v2.8: Share Send Mode = the print ROUTE. ON sends every print job to
 * the LAN PC hub (Options > LAN PC profile), OFF prints on this PC.
 * When no LAN PC is configured, Options opens at the LAN section. */
$("swShareTx").addEventListener("change", async () => {
  const on = $("swShareTx").checked;
  if (on) {
    const cfg = await send({ type: "getCfg" });
    if (!cfg.ok || !cfg.cfg.hubUrlLan) {
      $("swShareTx").checked = false;
      msg(AdvPrintI18n.t("popShareTxNoUrl"), "err");
      chrome.runtime.openOptionsPage();   // v3.2.5: LAN profile lives in the console
      return;
    }
  }
  await send({ type: "saveCfg", patch: { lanSend: on } });
  await renderShareTxState(on);
  msg(on ? AdvPrintI18n.t("popShareTxMsgOn")
         : AdvPrintI18n.t("popShareTxMsgOff"), "info");
  refresh();
});

async function refresh() {
  // v3.3.4: in-flight guard - popup open fires refresh() AND reloadAll
  // AND the language re-render; stacked refreshes duplicated hub calls
  // (the "commands run multiple times" report). One at a time now.
  if (_refreshBusy) return;
  _refreshBusy = true;
  try {
    await _refreshBody();
  } finally {
    _refreshBusy = false;
  }
}

async function _refreshBody() {
  const st = await send({ type: "hubStatus" });
  if (st.ok) {
    // v3.3.4: network icon - teal+pulsing while Share Receive listens
    // on the LAN, green when the hub serves only this PC
    const lanOn = !!st.self_share_lan || (st.lan_used === false &&
                    Array.isArray(st.lan_bind_addrs) &&
                    st.lan_bind_addrs.length > 0);
    renderNetIcon(lanOn ? "lan" : "on",
      lanOn ? (AdvPrintI18n.t("popNetLan") +
               (st.lan_bind_addrs && st.lan_bind_addrs.length
                 ? " (" + st.lan_bind_addrs.join(", ") + ")" : ""))
            : AdvPrintI18n.t("popNetOn"));
    // v2.8: the status line names the ACTIVE print target
    // v3.5.28: names the hub KIND too - "(center hub)" when the print
    // target is the center / other PC's hub (Setup panel choice)
    _activeIsCenter = !!st.active_is_center;
    _activeHubKey = hubKeyOf(st.active_url || "");
    $("dot").classList.add("on");
    $("stat").textContent = (st.lan_used
      ? `Printing on LAN PC - hub v${st.version}`
      : `Connected - hub v${st.version} on ${st.os}`) +
      (_activeIsCenter ? AdvPrintI18n.t("popStatusCenter") : "");
    paused = !!st.paused;
    const qs = $("qstate");
    qs.textContent = paused ? AdvPrintI18n.t("popPaused")
                            : AdvPrintI18n.t("popRunning");
    // v2.2.1: PAUSED must be unmissable - red text (a paused queue is
    // the #1 reason jobs "stay queued" and nothing prints)
    qs.classList.toggle("paused", paused);
    $("bPause").textContent = paused ? AdvPrintI18n.t("popResume")
                                     : AdvPrintI18n.t("popPause");
    $("qpend").textContent = st.pending ? st.pending + " pending" : "";
    // v2.8: Share RECEIVE state lives on the SELF hub (/health share_lan)
    _lastListenAddr = (st.lan_bind_addrs && st.lan_bind_addrs[0]) ||
                      st.lan_bind_ip || "";
    renderShareRxState(!!st.self_share_lan, st.self_ok !== false,
                       _lastListenAddr);
    showOffline(false);
    // v2.1.0: token rejected earlier (KEY state) -> red banner; once an
    // authed call succeeds below, the flag is cleared again
    const ap = await chrome.storage.local.get({ authProblem: null });
    if (ap.authProblem) {
      showTokenWarning(true, ap.authProblem.why);
    } else if (st.lan_used && st.lan_reason === "auth") {
      showTokenWarning(true, "token");   // LAN PC rejected its token
    } else {
      showTokenWarning(!!st.default_token_warning, "default");
    }
    // v2.0: hub is back - deliver anything parked while it was down
    const ri = await send({ type: "retryInfo" });
    if (ri.ok && ri.count) {
      const fl = await send({ type: "flushRetries" });
      if (fl.ok && fl.sent) msg(fl.sent + " parked job(s) delivered", "info");
    }
  } else if (st.reason === "auth") {
    /* v2.6.2: the hub ANSWERED but rejected the stored token - it is
     * RUNNING (the desktop tool shows the same hub as running). Never
     * say "offline" here; show the token banner with the one-click
     * fix instead. Background auto-heal has already tried once; this
     * state only appears when that could not succeed (LAN hub etc.). */
    $("dot").classList.remove("on");
    $("stat").textContent = AdvPrintI18n.t("popStatAuth");
    $("qstate").textContent = "-";
    $("qpend").textContent = "";
    renderShareRxState(false, false, "");
    showOffline(false);
    showTokenWarning(true, "token");
  } else if (st.reason === "slow") {
    /* v2.6.4: the hub IS listening (TCP accepted) but /health did not
     * answer within 8 s - it is still starting. Never say "offline":
     * the desktop tool already shows it running. */
    $("dot").classList.remove("on");
    $("stat").textContent = AdvPrintI18n.t("popStatSlow");
    $("qstate").textContent = "-";
    $("qpend").textContent = "";
    renderShareRxState(false, false, "");
    showOffline(false);
    msg(AdvPrintI18n.t("popStatSlowHint"), "info");
  } else {
    $("dot").classList.remove("on");
    /* v3.5.34 THE CENTER STATUS FIX: name WHICH hub is offline. When
     * printing goes through the CENTER hub (Setup > Center, or auto
     * mode with the center answering), the old text said just "Hub
     * offline" and the hint "start it: python advprint.py serve"
     * pointed at THIS PC - while the hub that is actually down lives
     * on the OTHER PC. The banner and the hint now name the center
     * hub and the fix on THAT PC. */
    const centerDown = !!st.active_is_center;
    $("stat").textContent = centerDown
      ? AdvPrintI18n.t("popStatOfflineCenter") : "Hub offline";
    $("qstate").textContent = "-";
    $("qpend").textContent = "";
    renderShareRxState(false, false, "");
    renderNetIcon("off", AdvPrintI18n.t("popNetOff"));
    const ri = await send({ type: "retryInfo" });
    showOffline(true, ri.ok ? ri.count : 0);
    if (centerDown) {
      $("offlineText").textContent =
        AdvPrintI18n.t("popOfflineCenter") +
        (ri.ok && ri.count ? " - " + ri.count + " " +
          AdvPrintI18n.t("popRetryCount") : "");
      msg(AdvPrintI18n.t("popHubOfflineCenterHint") +
          (st.active_url ? "  [" + st.active_url + "]" : ""), "err");
    } else {
      msg(AdvPrintI18n.t("popHubOfflineHint"), "err");
    }
  }

  const jobs = await send({ type: "hubJobs", limit: 8, target: "print" });
  const box = $("jobs");
  box.innerHTML = "";
  if (jobs.ok) {
    // v2.1.0: an authed call just succeeded -> the token works again;
    // clear the KEY flag so the red banner disappears on next paint
    const ap = await chrome.storage.local.get({ authProblem: null });
    if (ap.authProblem) {
      await chrome.storage.local.remove("authProblem");
      showTokenWarning(!!st.default_token_warning, "default");
    }
  }
  if (jobs.ok && jobs.jobs && jobs.jobs.length) {
    // v2.2.1: held jobs get their own banner with a one-click fix
    let held = [];
    for (const j of jobs.jobs) {
      if (j.status === "held") held.push(j);
      const d = document.createElement("div");
      d.className = "job";
      const why = j.held_reason || j.error || "";
      if (why) d.title = why;
      const t = document.createElement("span");
      t.className = "t";
      t.textContent = j.title || ("job #" + j.id);
      t.title = j.title || "";
      const s = document.createElement("span");
      s.className = "st " + j.status;
      s.textContent = j.status;
      const m = document.createElement("span");
      m.className = "m";
      m.textContent = (j.printer || "default");
      d.append(t, s, m);
      // v2.2.1: one-click "Print now" for anything that is not moving -
      // bypasses the global pause AND the printer-status hold
      if (["queued", "held", "failed", "dead", "scheduled", "saved"]
          .includes(j.status)) {
        const b = document.createElement("button");
        b.className = "pbtn";
        b.textContent = "Print now";
        b.title = "Send this job to the printer immediately " +
                  "(bypasses pause and printer-status hold)";
        b.addEventListener("click", async () => {
          b.disabled = true; b.textContent = "...";
          const r = await send({ type: "jobPrintNow", id: j.id });
          msg(r.ok ? "Job #" + j.id + " - printing now"
                   : "Failed: " + (r.error || "no response"),
             r.ok ? "info" : "err");
          setTimeout(refresh, 1500);
        });
        d.appendChild(b);
      }
      if (why) {
        const e = document.createElement("span");
        e.className = "e";
        e.textContent = why.slice(0, 120);
        d.appendChild(e);
      }
      box.appendChild(d);
    }
    if (held.length) {
      $("heldText").textContent = held.length +
        " job(s) held - the printer reports offline/out of paper.";
      $("heldBanner").classList.add("show");
    } else {
      $("heldBanner").classList.remove("show");
    }
  } else {
    box.innerHTML = '<div class="empty">' + AdvPrintI18n.t("popNoJobs") + '</div>';
    $("heldBanner").classList.remove("show");
  }
}

$("bPage").addEventListener("click", async () => {
  msg("Sending page to printer...", "info");
  const r = await send({ type: "printTab" });
  if (r.ok) { msg("Queued as job #" + r.job_id + " - check the printer", "info"); refresh(); }
  else msg("Failed: " + r.error, "err");
});

$("bFile").addEventListener("click", async () => {
  msg("Saving page as PDF file...", "info");
  const r = await send({ type: "printTab", dest: "file" });
  if (r.ok) {
    msg("Saved: " + (r.file || ("job #" + r.job_id)) +
        "  (open it from the hub history)", "info");
    refresh();
  } else msg("Failed: " + r.error, "err");
});

$("bShot").addEventListener("click", async () => {
  msg("Capturing screenshot...", "info");
  const r = await send({ type: "printScreenshot" });
  if (r.ok) { msg("Screenshot queued as job #" + r.job_id, "info"); refresh(); }
  else msg("Failed: " + r.error, "err");
});

$("bTest").addEventListener("click", async () => {
  // v2.8: the test page prints on the ACTIVE target (LAN PC when
  // Share Send is on), exactly like a normal print job would.
  const cfg = await send({ type: "getCfg" });
  if (!cfg.ok) return msg("Config error", "err");
  const c = cfg.cfg;
  const lan = c.lanSend === true && c.hubUrlLan;
  const base = (lan ? c.hubUrlLan : c.hubUrl).replace(/\/+$/, "");
  const res = await fetch(base + "/testprint?kind=a4", {
    headers: { "X-AdvPrint-Token": lan ? (c.hubTokenLan || c.token) : c.token }
  }).then((r) => r.json()).catch((e) => ({ ok: false, error: String(e) }));
  if (res.ok) { msg("Test page queued as job #" + res.job_id, "info"); refresh(); }
  else msg("Failed: " + (res.error || "hub offline"), "err");
});

$("bPause").addEventListener("click", async () => {
  const r = await send({ type: "queueAction", action: paused ? "resume" : "pause",
                         target: "print" });
  if (r.ok) refresh(); else msg("Failed: " + r.error, "err");
});

/* v2.2.1: print every HELD job right now (printer-status hold bypass) */
$("bPrintHeld").addEventListener("click", async () => {
  msg("Sending held jobs to the printer...", "info");
  const jobs = await send({ type: "hubJobs", limit: 50 });
  if (!jobs.ok) return msg("Failed: " + (jobs.error || "hub offline"), "err");
  const held = (jobs.jobs || []).filter((j) => j.status === "held");
  let okn = 0;
  for (const j of held) {
    const r = await send({ type: "jobPrintNow", id: j.id });
    if (r.ok) okn++;
  }
  msg(okn + " of " + held.length + " held job(s) now printing", okn ? "info" : "err");
  $("heldBanner").classList.remove("show");
  setTimeout(refresh, 1500);
});

$("bOpts").addEventListener("click", () => chrome.runtime.openOptionsPage());
/* v3.2.5: the footer is BRANDING ONLY (100% local - no cloud) - the old
 * Console/Dashboard/Debug/API footer links are gone. Every option and
 * every control lives in THE ONE UI console; the Options button above
 * still opens the options page (which opens the console itself).
 * v3.5.28: the old #connect refresh link is now the SETUP toggle
 * (see the top of this file) - the pill link opens the hub panel. */

/* ---------- v2.0: apply UI language (en / bn / auto) ---------- */
AdvPrintI18n.currentLang().then((lang) => {
  AdvPrintI18n.apply(lang);
  $("swQueueSub").textContent = $("swQueue").checked
    ? AdvPrintI18n.t("popQueueOn") : AdvPrintI18n.t("popQueueOff");
  const off = document.body.classList.contains("off");
  $("swEnabledSub").textContent = off ? AdvPrintI18n.t("popEnabledOff")
                                      : AdvPrintI18n.t("popEnabledOn");
  // re-render the share switch sub-labels in the active language
  renderShareTxState($("swShareTx").checked);
  renderShareRxState($("swShareRx").checked, !$("swShareRx").disabled,
                     _lastListenAddr);
});

/* v2.7.0: the version badge always matches the real manifest version */
try { $("ver").textContent = "v" + chrome.runtime.getManifest().version; }
catch (_) { /* keep the hardcoded one */ }

loadSwitches();
refresh();
loadPrinters();     // v3.3.4: fill the printer selector (sends NOTHING)
