/* AdvPrint Pro v3.5.34 - Options = BRANDING + THE HUB ADDRESS.
   Every other option lives inside the hub console (THE ONE UI).
   v3.5.28 THE FLEET: the hub ADDRESS is now a real setting here -
   default http://127.0.0.1:9235 (this PC's own hub); a PC with NO
   AdvPrint hub installed types the CENTER hub's address instead and
   the whole extension (popup, print flows, prefs sync) talks to the
   center hub. Everything else on this card opens the console.
   v3.5.34 THE CENTER STATUS FIX ("option not goes center pc view"):
   - this page now follows the ACTIVE hub (the same self/center ladder
     the printing uses, resolved by the background's hubState) - it
     used to probe ONLY hubUrl (127.0.0.1), so a child PC connected to
     the center hub saw "No answer" here and could never reach the
     center PC view;
   - the hub address row is ALWAYS visible (it was display:none forever
     - the offline text even said "check the hub address above" while
     no address input existed on screen);
   - "Use this hub" runs the SAME pairing handshake as the popup Setup
     panel (hubConnect): a loopback address switches to This PC hub, a
     LAN address pairs with the center hub (token -> centerToken);
   - when the center hub answers, its console opens in a new tab (once)
     - the same "Options opens the console" behaviour the local hub
     always had - and the card keeps the extension's own settings. */

const DEFAULT_HUB = "http://127.0.0.1:9235";

const st = document.getElementById("st");
const tokRow = document.getElementById("tokRow");
const hubRow = document.getElementById("hubRow");
const hubInp = document.getElementById("hub");
const hintFleet = document.getElementById("hintFleet");
const hintMain = document.getElementById("hintMain");

let HUB_STATE = null;          // the background's hubState answer
let consoleAutoOpened = false; // the center console opens ONCE per load

function msg(text, bad) {
  st.className = bad ? "st bad" : "st";
  st.textContent = text;
}

function normHub(v) {
  let s = String(v || "").trim().replace(/\/+$/, "");
  if (!s) return "";
  if (!/^https?:\/\//i.test(s)) s = "http://" + s;
  return /^https?:\/\/[A-Za-z0-9._:\[\]-]+(:\d{2,5})?$/.test(s) ? s : "";
}

function hostOf(v) {
  try { return new URL(String(v || "")).hostname; } catch (_) { return ""; }
}

function isLoopback(v) {
  return /^(localhost|127\.|0\.0\.0\.0|::1|\[::1\]|\[::\])$/i
    .test(hostOf(v));
}

async function hubBase() {
  const { hubUrl } = await chrome.storage.local.get({ hubUrl: "" });
  return normHub(hubUrl) || DEFAULT_HUB;
}

/* v3.5.34: resolve the ACTIVE hub the same way printing does. */
async function resolveActive() {
  try {
    const s = await chrome.runtime.sendMessage({ type: "hubState" });
    if (s && s.ok && s.activeUrl) {
      HUB_STATE = s;
      return { base: String(s.activeUrl).replace(/\/+$/, ""),
               isCenter: !!s.isCenter };
    }
  } catch (_) { /* background asleep - fall back to storage */ }
  const cfg = await chrome.storage.local.get(
    { hubMode: "auto", centerUrl: "", hubUrl: "" });
  const center = normHub(cfg.centerUrl);
  if (cfg.hubMode === "center" && center) {
    return { base: center, isCenter: true };
  }
  return { base: await hubBase(), isCenter: false };
}

async function tryOpen() {
  const { base, isCenter } = await resolveActive();
  const tok = await activeToken(base, isCenter);
  try {
    const r = await fetch(base + "/health", {
      headers: tok ? { "X-AdvPrint-Token": tok } : {},
    });
    if (r.ok) {
      const remote = isCenter || base !== DEFAULT_HUB;
      if (remote) {
        /* v3.5.31 THE SIMPLE CONNECT: printing through ANOTHER PC's
         * hub - the options page shows the extension's OWN related
         * settings (its printer + its history ON THAT HUB).
         * v3.5.34: AND the center hub's console opens in a new tab
         * (once) - the same "Options opens the console" behaviour the
         * local hub always had; this is the CENTER PC view the user
         * could never reach before. */
        msg("Connected to the center hub " + base +
            " \u2014 this extension's own settings:");
        hintFleet.style.display = "none";
        hintMain.style.display = "none";
        await showOwnPanel(base, tok);
        openCenterConsoleOnce(base, tok);
        return true;
      }
      msg("Hub is running (" + base + ") \u2014 opening THE ONE UI console \u2026");
      hintMain.style.display = "block";
      const url = base + "/?token=" + encodeURIComponent(tok || "");
      setTimeout(() => (location.href = url), 300);
      return true;
    }
    if (r.status === 401) {
      msg("Hub needs the token once \u2014 paste it below to continue.", true);
      tokRow.style.display = "flex";
      return true;
    }
  } catch (_) { /* hub offline */ }
  return false;
}

/* the token of the hub at `base` - centerToken for the center hub,
 * token for the self hub (v3.5.34: the right field, always). */
async function activeToken(base, isCenter) {
  if (isCenter) {
    const { centerToken } = await chrome.storage.local.get(
      { centerToken: "" });
    if (centerToken) return centerToken;
  }
  const { token } = await chrome.storage.local.get({ token: "" });
  return token || "";
}

function openCenterConsoleOnce(base, tok) {
  if (consoleAutoOpened) return;
  consoleAutoOpened = true;
  const url = base + "/?token=" + encodeURIComponent(tok || "");
  setTimeout(() => { try { window.open(url, "_blank"); } catch (_) {} }, 800);
}

function offline() {
  /* v3.5.34: no answer - show the fleet hint so the user SEES the
   * guidance to type the center PC's address (the row above is now
   * always visible; before, both the row and this hint were hidden
   * and the page dead-ended on "No answer from 127.0.0.1"). */
  hintMain.style.display = "none";
  hintFleet.style.display = "block";
  msg("No answer from " + (hubInp.value.trim() || DEFAULT_HUB) +
      " \u2014 check the hub address above and click \u201cUse this hub\u201d;"
      + " start AdvPrint Pro on that PC (system tray icon).", true);
}

/* v3.5.31 THE SIMPLE CONNECT: the extension's OWN panel - its
 * printer choice and its own history ON THE ACTIVE (center) hub.
 * Everything here is keyed by THIS extension + THIS hub; the hub's
 * global settings stay in the hub's own console. */
async function showOwnPanel(base, tok) {
  const panel = document.getElementById("ownPanel");
  const line = document.getElementById("ownHubLine");
  const sel = document.getElementById("ownPrinter");
  const hist = document.getElementById("ownHist");
  panel.style.display = "block";
  let hubName = "";
  try {
    const r = await fetch(base + "/connect/status", {
      headers: tok ? { "X-AdvPrint-Token": tok } : {} });
    const d = await r.json().catch(() => ({}));
    if (d && d.ok) {
      hubName = String(d.hub_name || "");
      line.textContent = "This hub: " + (hubName || base)
        + (d.hub_version ? " \u00b7 hub v" + d.hub_version : "")
        + (d.default_printer
           ? " \u00b7 hub default printer: " + d.default_printer : "");
    }
  } catch (_) { /* status is cosmetic here */ }
  /* the printers of the ACTIVE hub (background resolves center mode) */
  let printers = [];
  try {
    const pr = await chrome.runtime.sendMessage({ type: "hubPrinters" });
    if (pr && pr.ok && Array.isArray(pr.printers)) {
      printers = pr.printers.map((p) =>
        typeof p === "string" ? p : (p && p.name)).filter(Boolean);
    }
  } catch (_) { /* empty list keeps the hub-default option */ }
  const stMem = await chrome.storage.local.get({ advPrinterMem: {} });
  const act = await chrome.runtime.sendMessage({ type: "activeHub" });
  const key = (act && act.key) || base;
  const mine = (stMem.advPrinterMem || {})[key] || "";
  sel.innerHTML = '<option value="">hub default printer</option>'
    + printers.map((p) => '<option' + (p === mine ? " selected" : "")
                   + '>' + p + "</option>").join("");
  document.getElementById("ownPrinterSave").onclick = async () => {
    const v = sel.value;
    const mem = (await chrome.storage.local.get(
      { advPrinterMem: {} })).advPrinterMem || {};
    if (v) mem[key] = v; else delete mem[key];
    await chrome.storage.local.set({ advPrinterMem: mem });
    line.textContent = "Saved - this extension will print to "
      + (v || "the hub default printer") + " on " + (hubName || key);
  };
  /* the extension's OWN history on THIS hub */
  async function renderHist() {
    try {
      const h = await chrome.runtime.sendMessage(
        { type: "extHistory", limit: 30 });
      const jobs = (h && h.jobs) || [];
      hist.innerHTML = jobs.length
        ? jobs.map((j) => "<div>" + (j.ts
            ? new Date(j.ts).toLocaleString() + " \u00b7 " : "")
            + (j.title || j.name || "(job)") + " \u00b7 "
            + (j.printer || "") + " \u00b7 " + (j.status || "")
            + "</div>").join("")
        : "No prints from this extension on this hub yet.";
    } catch (_) { hist.textContent = "History unavailable."; }
  }
  renderHist();
  document.getElementById("ownHistClear").onclick = async (e) => {
    e.preventDefault();
    await chrome.runtime.sendMessage({ type: "historyClear" });
    renderHist();
  };
  document.getElementById("ownConsole").onclick = () => {
    window.open(base + "/?token=" + encodeURIComponent(tok || ""), "_blank");
  };
  document.getElementById("ownLocal").onclick = async () => {
    await chrome.runtime.sendMessage({ type: "hubConnect",
                                       mode: "local" });
    location.reload();
  };
}

(async () => {
  /* v3.5.34: the hub address row is ALWAYS visible - it is the ONE
   * real setting on this card, and the offline hint points at it. */
  hubRow.style.display = "flex";
  const cfg = await chrome.storage.local.get(
    { hubUrl: "", hubMode: "auto", centerUrl: "" });
  hubInp.value = (cfg.hubMode === "center" && cfg.centerUrl)
    ? cfg.centerUrl : (cfg.hubUrl || "");
  if (!(await tryOpen())) offline();
})();

/* v3.5.34: "Use this hub" runs the SAME handshake as the popup Setup
 * panel (background hubConnect) - the mode picks itself from the
 * address (loopback = this PC's hub, anything else = the center), the
 * pairing lands in the RIGHT fields (hubUrl vs centerUrl+centerToken)
 * and the popup + printing follow immediately. */
document.getElementById("saveHub").addEventListener("click", async () => {
  const v = normHub(hubInp.value);
  if (!v) {
    msg("That does not look like a hub address \u2014 use http://192.168.1.102:9235 (the center PC's ip:port).", true);
    return;
  }
  const tok = document.getElementById("tok").value.trim();
  msg("Connecting to " + v + " \u2026");
  let r;
  if (isLoopback(v)) {
    await chrome.storage.local.set({ hubUrl: v });
    r = await chrome.runtime.sendMessage({ type: "hubConnect",
                                           mode: "local" });
  } else {
    r = await chrome.runtime.sendMessage({ type: "hubConnect",
                                           mode: "center", url: v,
                                           token: tok });
  }
  if (r && r.ok) {
    msg("Connected" + (r.hub_name ? " - " + r.hub_name : "")
        + (r.hub_version ? " (hub v" + r.hub_version + ")" : "")
        + " \u2014 the extension now prints through " + v + ".");
    await new Promise((res) => setTimeout(res, 600));
  } else {
    msg((r && r.error)
      ? ("Pairing failed: " + r.error)
      : "Saved \u2014 but no answer from " + v + " yet. Start AdvPrint Pro on that PC (system tray icon).",
      true);
  }
  if (!(await tryOpen())) offline();
});

document.getElementById("brand").addEventListener("click", async (e) => {
  if (e.target && (e.target.id === "save" || e.target.id === "tok"
      || e.target.id === "saveHub" || e.target.id === "hub")) return;
  if (await tryOpen()) return;
  offline();
});

document.getElementById("save").addEventListener("click", async () => {
  const t = document.getElementById("tok").value.trim();
  if (!t) return;
  /* v3.5.34: the token lands in the RIGHT field - centerToken when
   * this extension is paired with the center hub, token for the self
   * hub. Before, a child PC's pasted token never reached the center
   * profile and the hub kept refusing it. */
  const { isCenter } = await resolveActive();
  await chrome.storage.local.set(isCenter
    ? { centerToken: t } : { token: t });
  msg("Token saved \u2014 connecting \u2026");
  tokRow.style.display = "none";
  if (!(await tryOpen())) offline();
});
