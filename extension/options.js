/* AdvPrint Pro v3.5.28 - Options = BRANDING + THE HUB ADDRESS.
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
      st.textContent = "Hub is running (" + base + ") \u2014 opening THE ONE UI console \u2026";
      hintFleet.style.display = remote ? "block" : "none";
      hintMain.style.display = remote ? "none" : "block";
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
