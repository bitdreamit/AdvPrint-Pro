/* AdvPrint Pro v3.5.30 - Options = BRANDING + THE HUB ADDRESS.
   Every other option lives inside the hub console (THE ONE UI).
   v3.5.28 THE FLEET: the hub ADDRESS is now a real setting here -
   default http://127.0.0.1:9235 (this PC's own hub); a PC with NO
   AdvPrint hub installed types the CENTER hub's address instead and
   the whole extension (popup, print flows, prefs sync) talks to the
   center hub. Everything else on this card opens the console. */

const DEFAULT_HUB = "http://127.0.0.1:9235";

const st = document.getElementById("st");
const tokRow = document.getElementById("tokRow");
const hubInp = document.getElementById("hub");
const hintFleet = document.getElementById("hintFleet");
const hintMain = document.getElementById("hintMain");

function normHub(v) {
  let s = String(v || "").trim().replace(/\/+$/, "");
  if (!s) return "";
  if (!/^https?:\/\//i.test(s)) s = "http://" + s;
  return /^https?:\/\/[A-Za-z0-9._:\[\]-]+(:\d{2,5})?$/.test(s) ? s : "";
}

async function hubBase() {
  const { hubUrl } = await chrome.storage.local.get({ hubUrl: "" });
  return normHub(hubUrl) || DEFAULT_HUB;
}

async function tryOpen() {
  const base = await hubBase();
  const tok = (await chrome.storage.local.get({ token: "" })).token;
  try {
    const r = await fetch(base + "/health", {
      headers: tok ? { "X-AdvPrint-Token": tok } : {},
    });
    if (r.ok) {
      st.className = "st";
      const remote = base !== DEFAULT_HUB;
      if (remote) {
        /* v3.5.30 THE SIMPLE CONNECT: printing through ANOTHER PC's
         * hub - the options page shows the extension's OWN related
         * settings (its printer + its history ON THAT HUB) instead
         * of dragging the user into the full console. */
        st.textContent = "Connected to the center hub " + base +
          " \u2014 this extension's own settings:";
        hintFleet.style.display = "none";
        hintMain.style.display = "none";
        await showOwnPanel(base, tok);
        return true;
      }
      st.textContent = "Hub is running (" + base + ") \u2014 opening THE ONE UI console \u2026";
      hintMain.style.display = "block";
      const url = base + "/?token=" + encodeURIComponent(tok || "");
      setTimeout(() => (location.href = url), 300);
      return true;
    }
    if (r.status === 401) {
      st.className = "st bad";
      st.textContent = "Hub needs the token once \u2014 paste it below to continue.";
      tokRow.style.display = "flex";
      return true;
    }
  } catch (_) { /* hub offline */ }
  return false;
}

function offline() {
  st.className = "st bad";
  st.textContent =
    "No answer from " + (hubInp.value.trim() || DEFAULT_HUB) +
    " \u2014 check the hub address above and click \u201cUse this hub\u201d;"
    + " start AdvPrint Pro on that PC (system tray icon).";
}

/* v3.5.30 THE SIMPLE CONNECT: the extension's OWN panel - its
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
    if (pr && pr.ok && Array.isArray(pr.printers)) printers = pr.printers;
  } catch (_) { /* empty list keeps the hub-default option */ }
  const st = await chrome.storage.local.get({ advPrinterMem: {} });
  const act = await chrome.runtime.sendMessage({ type: "activeHub" });
  const key = (act && act.key) || base;
  const mine = (st.advPrinterMem || {})[key] || "";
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
    location.href = base + "/?token=" + encodeURIComponent(tok || "");
  };
  document.getElementById("ownLocal").onclick = async () => {
    await chrome.runtime.sendMessage({ type: "hubConnect",
                                       mode: "local" });
    location.reload();
  };
}

(async () => {
  hubInp.value = (await chrome.storage.local.get({ hubUrl: "" })).hubUrl || "";
  if (!(await tryOpen())) offline();
})();

document.getElementById("saveHub").addEventListener("click", async () => {
  const v = normHub(hubInp.value);
  if (!v) {
    st.className = "st bad";
    st.textContent = "That does not look like a hub address \u2014 use http://192.168.1.102:9235 (the center PC's ip:port).";
    return;
  }
  await chrome.storage.local.set({ hubUrl: v });
  st.className = "st";
  st.textContent = "Hub address saved (" + v + ") \u2014 connecting \u2026";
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
  await chrome.storage.local.set({ token: t });
  st.className = "st";
  st.textContent = "Token saved \u2014 opening the console \u2026";
  tokRow.style.display = "none";
  if (!(await tryOpen())) offline();
});
