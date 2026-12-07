#!/usr/bin/env python3
# ============================================================
# AdvPrint Pro v3.5.29 THE SIMPLE CONNECT - extension patch.
#   manifest.json : version 3.5.29
#   popup.html    : SIMPLE CONNECT hint + #msg.ok style + stamps
#   popup.js      : the mode picks itself from the typed address;
#                   Connect does the REAL handshake and names the
#                   hub / the exact failure reason
#   background.js : hubConnect performs POST /connect/pair (one
#                   call - connected + hub name, or firewall vs
#                   token error); local mode pairs best-effort
#   options.html  : the extension's OWN panel (printer + history)
#                   for when it prints through ANOTHER PC's hub
#   options.js    : center mode shows the OWN panel instead of
#                   jumping to the console
#   i18n.js       : popSetupHint (en + bn) + version stamp
# ============================================================
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = os.path.join(ROOT, "extension")

V_OLD, V_NEW = "3.5.28", "3.5.29"


def rp(fname, old, new, count=1):
    p = os.path.join(EXT, fname)
    t = io.open(p, encoding="utf-8").read()
    n = t.count(old)
    assert n == count, "%s: %d x %r" % (fname, n, old[:70])
    t = t.replace(old, new, count)
    io.open(p, "w", encoding="utf-8").write(t)
    print("  %-16s ok" % fname)


def main():
    print("== patch 3.5.29 THE SIMPLE CONNECT (extension) ==")

    # ---- manifest.json: the version + the note ------------------
    rp("manifest.json",
       '"version": "%s"' % V_OLD,
       '"version": "%s"' % V_NEW)
    rp("manifest.json",
       '"description": "AdvPrint Pro (Advanced Printer): print any web page, PDF, selection or screenshot to ANY printer via your local hub. Silent, no print dialog, 100% local. By Bit Dream IT - Innovative Healthcare Solutions.",',
       '"description": "AdvPrint Pro (Advanced Printer): print any web page, PDF, selection or screenshot to ANY printer via your hub - this PC\'s or the CENTER PC\'s (one address + one token, SIMPLE CONNECT). Silent, no print dialog, 100% local. By Bit Dream IT - Innovative Healthcare Solutions.",')

    # ---- popup.html: the simple-connect hint + ok style ----------
    rp("popup.html",
       '''  <!-- v3.5.28 THE SETUP PANEL - connect THIS PC's hub or the center /
       other PC's hub with one click (the extra setup option: a PC with
       NO hub here, or a different hub, points its extension there) -->''',
       '''  <!-- v3.5.29 THE SIMPLE CONNECT - ONE address, ONE token, ONE
       Connect button. The mode picks itself from the address
       (loopback = this PC's hub, anything else = the center / other
       PC's hub) and the Connect press does the REAL handshake: the
       hub answers with its name and lists this extension in its
       Connections card - or the popup names the exact reason it did
       not (wrong token / firewall / hub down). -->''')
    rp("popup.html",
       '''    <p class="hint" id="setupHint" data-i18n="popSetupHint">This PC hub = the AdvPrint hub installed here (falls back to the center when it is down). Center / other PC = print through ANOTHER PC's hub - paste its address (get it from that PC's console, Fleet tab).</p>''',
       '''    <p class="hint" id="setupHint" data-i18n="popSetupHint">SIMPLE CONNECT: type the hub's address - this PC http://127.0.0.1:9235, center PC http://192.168.1.102:9235 - add the hub token, press Connect. The mode picks itself and the hub lists this extension in its Connections card.</p>''')
    rp("popup.html",
       '''  #msg.err { display:block; background:#fee2e2; color:#991b1b; }
  #msg.info { display:block; background:var(--sky); color:#1e40af; }''',
       '''  #msg.err { display:block; background:#fee2e2; color:#991b1b; }
  #msg.info { display:block; background:var(--sky); color:#1e40af; }
  #msg.ok { display:block; background:#dcfce7; color:#166534; }''')
    rp("popup.html", '<span class="ver" id="ver">v%s</span>' % V_OLD,
       '<span class="ver" id="ver">v%s</span>' % V_NEW)

    # ---- popup.js: auto-pick + real result messages --------------
    rp("popup.js",
       '''/* ---------- v3.5.28 THE SETUP PANEL ----------''',
       '''/* ---------- v3.5.29 THE SIMPLE CONNECT ----------''')
    rp("popup.js",
       '''    const inp = $("hubUrlInp");
    inp.value = center ? String(c.centerUrl || "") : "";
    inp.disabled = !center;
    inp.placeholder = center ? "http://192.168.1.102:9235"
                             : "this PC's hub (auto)";
  }).catch(() => {});''',
       '''    const inp = $("hubUrlInp");
    /* v3.5.29 THE SIMPLE CONNECT: the address field is ALWAYS
     * editable - the mode is picked FOR the user from what is
     * typed, nobody has to understand the two modes first. */
    inp.value = center ? String(c.centerUrl || "") : "";
    inp.placeholder = "http://127.0.0.1:9235 (this PC) or"
                    + " http://192.168.1.102:9235 (center PC)";
  }).catch(() => {});''')
    rp("popup.js",
       '''  r.addEventListener("change", () => {
    const center = setupSrc() === "center";
    const inp = $("hubUrlInp");
    inp.disabled = !center;
    inp.placeholder = center ? "http://192.168.1.102:9235"
                             : "this PC's hub (auto)";
    if (center) inp.focus();
  });''',
       '''  r.addEventListener("change", () => {
    const inp = $("hubUrlInp");
    inp.placeholder = setupSrc() === "center"
      ? "http://192.168.1.102:9235"
      : "http://127.0.0.1:9235";
  });''')
    rp("popup.js",
       '''    if (r && r.ok) {
      _activeIsCenter = !!r.active_is_center;
      _activeHubKey = hubKeyOf(r.active_url || v);
      msg(AdvPrintI18n.t("popSetupOkCenter") + " - " +
          v.replace(/^https?:\\/\\//, ""), "info");
      setSetupOpen(false);            // auto-hide on success (the demo way)
      refresh();
      loadPrinters();
    } else {
      inp.classList.add("bad");
      msg(AdvPrintI18n.t("popSetupFail"), "err");
    }
    return;''',
       '''    if (r && r.ok) {
      _activeIsCenter = !!r.active_is_center;
      _activeHubKey = hubKeyOf(r.active_url || v);
      /* v3.5.29 THE SIMPLE CONNECT: the hub's OWN answer names it -
       * the user sees WHICH hub answered and that printing is live */
      msg("Connected" + (r.hub_name ? " - " + r.hub_name : "")
          + (r.hub_version ? " (hub v" + r.hub_version + ")" : "")
          + " - printing through " + v.replace(/^https?:\\/\\//, ""),
          "ok");
      setSetupOpen(false);            // auto-hide on success (the demo way)
      refresh();
      loadPrinters();
    } else {
      inp.classList.add("bad");
      /* v3.5.29: the EXACT reason - wrong token vs firewall vs down */
      msg((r && r.error) ? r.error
                         : AdvPrintI18n.t("popSetupFail"), "err");
    }
    return;''')
    rp("popup.js",
       '''$("hubUrlInp").addEventListener("input", () => $("hubUrlInp").classList.remove("bad"));''',
       '''$("hubUrlInp").addEventListener("input", () => {
  $("hubUrlInp").classList.remove("bad");
  /* v3.5.29 THE SIMPLE CONNECT: the radio picks ITSELF from the
   * typed address - loopback = this PC's hub, anything else =
   * another PC's hub (the center). No mode knowledge needed. */
  const v = $("hubUrlInp").value.trim();
  if (!v) return;
  let host = "";
  try {
    const u = new URL(/^https?:\\/\\//i.test(v) ? v : "http://" + v);
    host = u.hostname;
  } catch (_) { host = ""; }
  const isLoopback = /^(localhost|127\\.|0\\.0\\.0\\.0|::1|\\[::1\\]|\\[::\\])$/i
    .test(host);
  const pick = document.querySelector('input[name="hubSrc"][value="'
    + (isLoopback ? "local" : "center") + '"]');
  if (pick) pick.checked = true;
});''')

    # ---- background.js: the REAL pair handshake ------------------
    rp("background.js",
       '''            await saveCfg(patch);
            _localProbe = { t: 0, up: null };   // re-probe immediately
            const c2 = await loadCfg();
            const act2 = await activeHub(c2);
            reply({ ok: true, mode: act2.mode,
                    active_url: act2.url,
                    active_is_center: act2.isCenter });''',
       '''            await saveCfg(patch);
            _localProbe = { t: 0, up: null };   // re-probe immediately
            const c2 = await loadCfg();
            const act2 = await activeHub(c2);
            /* v3.5.29 THE SIMPLE CONNECT: the REAL handshake - ONE
             * call tells the user exactly what happened (connected +
             * the hub's own name) or the precise reason it did not
             * (wrong token vs firewall vs hub down). The hub lists
             * this extension in its Connections card the moment the
             * pair lands. Local mode pairs best-effort: a not-yet-
             * started local hub never blocks the switch. */
            let hubName = "", hubVer = "", defP = "";
            try {
              const pr = await fetch(act2.url + "/connect/pair", {
                method: "POST",
                headers: { "Content-Type": "application/json",
                           "X-AdvPrint-Token":
                             String(act2.token || "") },
                body: JSON.stringify({
                  ext_id: chrome.runtime.id,
                  name: "Chrome extension",
                  version: "3.5.29" })
              });
              const d = await pr.json().catch(() => ({}));
              if (pr.ok && d && d.ok) {
                hubName = String(d.hub_name || "");
                hubVer = String(d.hub_version || "");
                defP = String(d.default_printer || "");
              } else if (mode === "center") {
                reply({ ok: false, error: (d && d.error) ||
                  (pr.status === 401
                    ? "wrong pairing token - copy the hub token"
                      + " from that PC's console (the Token chip"
                      + " in the top bar)"
                    : "HTTP " + pr.status) });
                break;
              }
            } catch (e) {
              if (mode === "center") {
                reply({ ok: false, error: "cannot reach " + act2.url
                  + " - check the IP:port and the Windows firewall"
                  + " on that PC (allow inbound TCP 9235)" });
                break;
              }
            }
            reply({ ok: true, mode: act2.mode,
                    active_url: act2.url,
                    active_is_center: act2.isCenter,
                    hub_name: hubName, hub_version: hubVer,
                    default_printer: defP });''')

    # ---- options.html: the extension's OWN panel -----------------
    rp("options.html",
       'by Bit Dream IT — Innovative Healthcare Solutions · v%s' % V_OLD,
       'by Bit Dream IT — Innovative Healthcare Solutions · v%s' % V_NEW)
    rp("options.html",
       '''  <div class="hint" id="hintFleet" style="display:none;color:#1e40af">v3.5.28 THE FLEET: no AdvPrint hub on THIS PC? Type the <b>center PC's</b> hub address above and click <b>Use this hub</b> — the extension prints through the center hub (get its address from the center's console, Fleet tab).</div>''',
       '''  <div class="hint" id="hintFleet" style="display:none;color:#1e40af">v3.5.29 SIMPLE CONNECT: no AdvPrint hub on THIS PC? Type the <b>center PC's</b> address above (<b>http://192.168.1.102:9235</b>) + the hub token and this extension prints through the center hub — it appears in the center's Connections list the moment it pairs.</div>''')
    rp("options.html",
       '''  <footer>
    <span>100% local &#183; no cloud. AdvPrint by Bit Dream IT - Innovative Healthcare Solutions.</span>
  </footer>''',
       '''  <!-- v3.5.29 THE SIMPLE CONNECT: when the extension prints through
       ANOTHER PC's hub (the center), the options page shows ONLY the
       extension's OWN related settings - its printer choice and its
       own history ON THAT HUB - instead of jumping into the console. -->
  <div id="ownPanel" style="display:none">
    <div class="st" id="ownHubLine" style="margin:10px 20px 0"></div>
    <div style="font-size:11.5px;color:var(--muted);margin:10px 20px 0;font-weight:700">MY PRINTER ON THIS HUB <small style="font-weight:400">(the extension's own choice - remembered per hub)</small></div>
    <div class="row" style="display:flex">
      <select id="ownPrinter" style="flex:1;font:12px Consolas,monospace;padding:8px 10px;border:1px solid var(--line);border-radius:8px;color:var(--ink);background:#fff"><option value="">hub default printer</option></select>
      <button id="ownPrinterSave">Use</button>
    </div>
    <div style="font-size:11.5px;color:var(--muted);margin:10px 20px 0;font-weight:700">MY PRINT HISTORY ON THIS HUB <a href="#" id="ownHistClear" style="font-weight:400;margin-left:6px">clear</a></div>
    <div id="ownHist" style="max-height:140px;overflow:auto;font-size:11.5px;color:var(--muted);margin:6px 20px 0"></div>
    <div class="row" style="display:flex">
      <button id="ownConsole" style="flex:1">Open this hub's console</button>
      <button id="ownLocal" style="flex:1;background:#64748b;border-color:#64748b">Use this PC's hub</button>
    </div>
  </div>
  <footer>
    <span>100% local &#183; no cloud. AdvPrint by Bit Dream IT - Innovative Healthcare Solutions.</span>
  </footer>''')

    # ---- options.js: center mode = the OWN panel ------------------
    rp("options.js",
       '/* AdvPrint Pro v%s - Options = BRANDING + THE HUB ADDRESS.' % V_OLD,
       '/* AdvPrint Pro v%s - Options = BRANDING + THE HUB ADDRESS.' % V_NEW)
    rp("options.js",
       '''    if (r.ok) {
      st.className = "st";
      const remote = base !== DEFAULT_HUB;
      st.textContent = "Hub is running (" + base + ") \\u2014 opening THE ONE UI console \\u2026";
      hintFleet.style.display = remote ? "block" : "none";
      hintMain.style.display = remote ? "none" : "block";
      const url = base + "/?token=" + encodeURIComponent(tok || "");
      setTimeout(() => (location.href = url), 300);
      return true;
    }''',
       '''    if (r.ok) {
      st.className = "st";
      const remote = base !== DEFAULT_HUB;
      if (remote) {
        /* v3.5.29 THE SIMPLE CONNECT: printing through ANOTHER PC's
         * hub - the options page shows the extension's OWN related
         * settings (its printer + its history ON THAT HUB) instead
         * of dragging the user into the full console. */
        st.textContent = "Connected to the center hub " + base +
          " \\u2014 this extension's own settings:";
        hintFleet.style.display = "none";
        hintMain.style.display = "none";
        await showOwnPanel(base, tok);
        return true;
      }
      st.textContent = "Hub is running (" + base + ") \\u2014 opening THE ONE UI console \\u2026";
      hintMain.style.display = "block";
      const url = base + "/?token=" + encodeURIComponent(tok || "");
      setTimeout(() => (location.href = url), 300);
      return true;
    }''')
    rp("options.js",
       '''(async () => {
  hubInp.value = (await chrome.storage.local.get({ hubUrl: "" })).hubUrl || "";
  if (!(await tryOpen())) offline();
})();''',
       '''/* v3.5.29 THE SIMPLE CONNECT: the extension's OWN panel - its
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
        + (d.hub_version ? " \\u00b7 hub v" + d.hub_version : "")
        + (d.default_printer
           ? " \\u00b7 hub default printer: " + d.default_printer : "");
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
            ? new Date(j.ts).toLocaleString() + " \\u00b7 " : "")
            + (j.title || j.name || "(job)") + " \\u00b7 "
            + (j.printer || "") + " \\u00b7 " + (j.status || "")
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
})();''')

    # ---- i18n.js: the hint (en + bn) + the version stamp ---------
    rp("i18n.js",
       'popSetupHint: "This PC hub = the AdvPrint hub installed here (falls back to the center when it is down). Center / other PC = print through ANOTHER PC\'s hub - paste its address (get it from that PC\'s console, Fleet tab).",',
       'popSetupHint: "SIMPLE CONNECT: type the hub\'s address - this PC http://127.0.0.1:9235, center PC http://192.168.1.102:9235 - add the hub token, press Connect. The mode picks itself and the hub lists this extension in its Connections card.",')
    rp("i18n.js",
       'popSetupHint: "এই পিসির হাব = এই পিসিতে ইনস্টল করা AdvPrint হাব (বন্ধ থাকলে সেন্টারে যায়)। সেন্টার / অন্য পিসি = অন্য পিসির হাব দিয়ে প্রিন্ট - সেই পিসির ঠিকানা দিন (সেই পিসির কনসোলের Fleet ট্যাবে পাবেন)।",',
       'popSetupHint: "সিম্পল কানেক্ট: হাবের ঠিকানা লিখুন - এই পিসি http://127.0.0.1:9235, সেন্টার পিসি http://192.168.1.102:9235 - হাব টোকেন দিন, Connect চাপুন। মোড নিজে থেকেই ঠিক হয় এবং হাবের Connections তালিকায় এক্সটেনশনটি চলে আসবে।",')
    t = io.open(os.path.join(EXT, "i18n.js"), encoding="utf-8").read()
    assert ("v%s - UI language" % V_OLD) in t
    t = t.replace("v%s - UI language" % V_OLD, "v%s - UI language" % V_NEW)
    io.open(os.path.join(EXT, "i18n.js"), "w", encoding="utf-8").write(t)
    print("  %-16s ok (version stamp)" % "i18n.js")

    # ---- content/api.js: the version fallback --------------------
    ap = os.path.join(EXT, "content", "api.js")
    t = io.open(ap, encoding="utf-8").read()
    needle = '_apVerFallback = "%s"' % V_OLD
    assert needle in t, "api.js version stamp missing"
    t = t.replace(needle, '_apVerFallback = "%s"' % V_NEW, 1)
    io.open(ap, "w", encoding="utf-8").write(t)
    print("  %-16s ok (version stamp)" % "content/api.js")

    print("== extension patch done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
