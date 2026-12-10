/* AdvPrint Pro v3.5.34 - UI language: English + Bangla (বাংলা).
 * Used by the popup, the options page and the notifications (the popup
 * is BACK in v3.2.5 with its branding-only footer; the toolbar icon
 * opens the popup, exactly like before v3.2.2).
 * The language comes from:
 *   1. chrome.storage.local.lang ("en" | "bn"), set in Options
 *   2. fallback: the browser UI language (auto-detect)
 * Usage in HTML: <span data-i18n="optLanguage">..</span>
 * In JS:         const s = await t("optLanguage");
 */
(function (global) {
  "use strict";
  const STRINGS = {
    en: {
      appName: "AdvPrint Pro",
      // popup
      popOffline: "Hub offline - jobs are saved and will retry",
      popRetryNow: "Retry now",
      popRetryCount: "job(s) waiting to retry",
      popTokenWarn: "You are using the DEFAULT token - change it in Options",
      popTokenBad: "The hub REJECTED your stored token - click Fix token (or update it in Options)",
      popTokenLocked: "Hub is rate-limiting this IP - retries paused, will resume automatically",
      popStatAuth: "Hub running - token mismatch (one click to fix)",
      popStatSlow: "Hub starting - wait a moment, then reopen",
      popStatSlowHint: "The hub process is up but its health check has not answered yet - the first start can be slow.",
      popFixTokenBtn: "Fix token",
      popFixTokenWorking: "Asking the hub for the current token...",
      popFixTokenOk: "Token fixed automatically - connected to the hub",
      popFixTokenFail: "Automatic fix did not work - paste the token in Options > Settings",
      popSwitchEnabled: "AdvPrint enabled",
      popEnabledOn: "printing is on",
      popEnabledOff: "printing is OFF - nothing prints",
      popSwitchQueue: "Queue mode",
      popQueueOn: "jobs wait in order + pause works",
      popQueueOff: "instant print - auto-queues if no printer is active",
      popPrinting: "Sending to printer...",
      popQueued: "Queued as job #",
      popSaved: "Saved as PDF",
      popCheckPrinter: " - check the printer",
      popFailed: "Failed: ",
      popHubOfflineHint: "Hub not reachable. Start it:  python advprint.py serve",
      // v3.5.34 THE CENTER STATUS FIX: when the ACTIVE hub is the center
      // / another PC's hub, "start it HERE with python advprint.py
      // serve" is the wrong advice - the offline hub lives on THAT PC.
      popStatOfflineCenter: "Center hub offline",
      popOfflineCenter: "Center hub offline - jobs are saved and will retry",
      popHubOfflineCenterHint: "Center hub not reachable - start AdvPrint Pro on THAT PC (python advprint.py serve) and allow inbound TCP 9235 (FIX-FIREWALL.bat), then press Retry now.",
      popPaused: "PAUSED",
      popRunning: "running",
      popResume: "Resume",
      popPause: "Pause",
      popRecentJobs: "Recent jobs",
      popNoJobs: "No jobs yet - print something!",
      popEnabledMsg: "AdvPrint enabled",
      popDisabledMsg: "AdvPrint disabled - nothing will print",
      popQueueOnMsg: "Queue mode ON - jobs are printed in FIFO order",
      popQueueOffMsg: "Instant print ON - jobs print immediately; if no printer is active they are auto-queued for later",
      popLanSection: "LAN sharing",
      popPowerSection: "Power",
      // v3.3.4: "Receive" is now SHARING (the switch carries the
      // network/connection icon; the header icon shows the LAN state)
      popSelectPrinter: "Select printer",
      // THE SETUP PANEL (the status pill's Setup toggle)
      popSetup: "Setup",
      popSetupHide: "Hide",
      popSetupThisPc: "This PC hub",
      popSetupCenter: "Center / other PC",
      popSetupConnect: "Connect",
      popSetupUrlPh: "http://192.168.1.102:9235",
      popSetupTokPh: "token - only for the other PC's hub",
      popSetupHint: "SIMPLE CONNECT: type the hub's address - this PC http://127.0.0.1:9235, center PC http://192.168.1.102:9235 - add the hub token, press Connect. The mode picks itself and the hub lists this extension in its Connections card.",
      popSetupBad: "That does not look like a hub address - use http://192.168.1.102:9235 (the other PC's ip:port)",
      popSetupConnecting: "Connecting...",
      popSetupOkCenter: "Connected - printing through the other PC's hub",
      popSetupOkLocal: "Connected - printing on this PC's hub",
      popSetupFail: "Could not reach that hub - check the address + token (start AdvPrint Pro on that PC)",
      popSetupSavedLocal: "Saved. This PC's hub is not answering - check the tray icon / start AdvPrint Pro here.",
      popStatusCenter: " (center hub)",
      popShareRx: "Sharing",
      popShareRxOn: "this PC accepts jobs from other PCs",
      popShareRxOff: "this PC prints only for itself",
      popShareRxMsgOn: "Sharing (receive mode) ON - RESTART the hub (tray icon → Exit, start again) so other PCs can connect. Check the firewall!",
      popShareRxMsgOff: "Sharing OFF - the hub only listens on this PC (restart it to unbind the LAN)",
      popShareTx: "Share Send Mode",
      popShareTxOn: "printing goes to the LAN PC",
      popShareTxOff: "printing on this PC",
      popShareTxOnLan: "printing goes to",
      popShareTxNoUrl: "Share Send needs a LAN PC first - Options > Connection 2 (LAN PC): URL + token",
      popShareTxMsgOn: "Share Send ON - print jobs go to the LAN PC (Connection 2 in Options)",
      popShareTxMsgOff: "Share Send OFF - print jobs stay on this PC",
      popShareRxOffline: "connect to the hub first",
      popTestQueued: "Test page queued as job #",
      popScreenshotQueued: "Screenshot queued as job #",
      popCapturing: "Capturing screenshot...",
      popSavingPdf: "Saving page as PDF file...",
      popConfigError: "Config error",
      // v3.3.4: printer selector + reload + network icon
      popPrinterSection: "Printer",
      popPrinterNone: "no printer found",
      popPrinterNoneSub: "the hub reports no printer - connect one first",
      popPrinterNow: "OS default:",
      popPrinterNoDefault: "no OS default set - pick one",
      // v3.4.7: the popup remembers the last picked printer + marks the OS default
      popPrinterDefaultTag: "default",
      popPrinterLastUsed: "Last used:",
      popPrinterSetting: "Setting the default printer...",
      popPrinterSetOk: "Default printer set:",
      popPrinterAlready: "Already the OS default:",
      popPrinterSetFail: "Could not set the default printer",
      popReloadBtn: "Reload",
      popNetOn: "Hub connected on this PC",
      popNetLan: "LAN sharing is ON - other PCs and phones can send jobs to this hub",
      popNetOff: "Hub offline",
      popShareRxListen: "listening on",
      // options
      optLanguage: "UI language",
      optLangAuto: "Automatic (browser language)",
      optRetryOffline: "Retry when the hub comes back",
      optRetryOfflineDesc: "If the hub is offline, jobs are kept in the browser and sent automatically as soon as the hub answers again (checked every minute).",
      optDashboard: "Open hub dashboard",
      optAudit: "Open audit log",
      optRulesRegex: "URL pattern (glob or regex)",
      optRulesTitle: "Page title contains",
      optRulesEnabled: "On",
      optRulesType: "Type",
      optTypeGlob: "Glob (* wildcard)",
      optTypeRegex: "Regex",
      // about / branding
      brandLine: "Version 3.5.34 - AdvPrint Pro (Advanced Printer) by Bit Dream IT - Innovative Healthcare Solutions - MIT license - 100% local - no cloud, no tracking."
    },
    bn: {
      appName: "AdvPrint Pro",
      popOffline: "হাব অফলাইন - কাজ সংরক্ষিত আছে, পরে আবার চেষ্টা হবে",
      popRetryNow: "এখন পুনরায় চেষ্টা করুন",
      popRetryCount: "টি কাজ পুনরায় পাঠানোর অপেক্ষায়",
      popTokenWarn: "আপনি ডিফল্ট টোকেন ব্যবহার করছেন - Options থেকে বদলান",
      popTokenBad: "হাব আপনার সংরক্ষিত টোকেন প্রত্যাখ্যান করেছে - Fix token চাপুন (বা Options থেকে টোকেন দিন)",
      popTokenLocked: "হাব এই IP সাময়িকভাবে সীমিত করেছে - রিট্রি বিরতিতে আছে, স্বয়ংক্রিয়ভাবে পুনরায় শুরু হবে",
      popStatAuth: "হাব চালু আছে - টোকেন মিলছে না (এক ক্লিকে ঠিক হবে)",
      popStatSlow: "হাব চালু হচ্ছে - একটু অপেক্ষা করে আবার খুলুন",
      popStatSlowHint: "হাব প্রসেস চালু আছে কিন্তু হেলথ চেক এখনো উত্তর দেয়নি - প্রথম শুরু ধীর হতে পারে।",
      popFixTokenBtn: "টোকেন ঠিক করুন",
      popFixTokenWorking: "হাব থেকে বর্তমান টোকেন আনা হচ্ছে...",
      popFixTokenOk: "টোকেন স্বয়ংক্রিয়ভাবে ঠিক হয়েছে - হাবের সাথে সংযোগ হয়েছে",
      popFixTokenFail: "স্বয়ংক্রিয় ঠিক করা যায়নি - Options > Settings থেকে টোকেন দিন",
      popSwitchEnabled: "অ্যাডভান্সড প্রিন্টার চালু",
      popEnabledOn: "প্রিন্টিং চালু আছে",
      popEnabledOff: "প্রিন্টিং বন্ধ - কিছুই প্রিন্ট হবে না",
      popSwitchQueue: "কিউ মোড",
      popQueueOn: "কাজ লাইনে অপেক্ষা করে + পজ কাজ করে",
      popQueueOff: "ইনস্ট্যান্ট প্রিন্ট - প্রিন্টার সক্রিয় না থাকলে স্বয়ংক্রিয়ভাবে কিউ হয়",
      popPrinting: "প্রিন্টারে পাঠানো হচ্ছে...",
      popQueued: "কিউ হয়েছে, জব #",
      popSaved: "PDF হিসেবে সংরক্ষিত",
      popCheckPrinter: " - প্রিন্টার দেখুন",
      popFailed: "ব্যর্থ: ",
      popHubOfflineHint: "হাব পাওয়া যাচ্ছে না। চালু করুন:  python advprint.py serve",
      popStatOfflineCenter: "সেন্টার হাব অফলাইন",
      popOfflineCenter: "সেন্টার হাব অফলাইন - কাজ সংরক্ষিত আছে, পরে আবার চেষ্টা হবে",
      popHubOfflineCenterHint: "সেন্টার হাব পাওয়া যাচ্ছে না - সেই পিসিতে AdvPrint Pro চালু করুন (python advprint.py serve), inbound TCP 9235 অনুমতি দিন (FIX-FIREWALL.bat), তারপর Retry now চাপুন।",
      popPaused: "বিরত",
      popRunning: "চলছে",
      popResume: "চালু করুন",
      popPause: "বিরত করুন",
      popRecentJobs: "সাম্প্রতিক কাজ",
      popNoJobs: "এখনও কোনো কাজ নেই - কিছু প্রিন্ট করুন!",
      popEnabledMsg: "অ্যাডভান্সড প্রিন্টার চালু হয়েছে",
      popDisabledMsg: "অ্যাডভান্সড প্রিন্টার বন্ধ - কিছুই প্রিন্ট হবে না",
      popQueueOnMsg: "কিউ মোড চালু - কাজ ক্রমানুসারে প্রিন্ট হবে",
      popQueueOffMsg: "কিউ মোড বন্ধ - কাজ সাথে সাথে প্রিন্ট হবে",
      popLanSection: "LAN শেয়ারিং",
      popPowerSection: "পাওয়ার",
      popSelectPrinter: "প্রিন্টার বাছুন",
      // THE SETUP PANEL (the status pill's Setup toggle)
      popSetup: "সেটআপ",
      popSetupHide: "লুকান",
      popSetupThisPc: "এই পিসির হাব",
      popSetupCenter: "সেন্টার / অন্য পিসি",
      popSetupConnect: "সংযোগ",
      popSetupUrlPh: "http://192.168.1.102:9235",
      popSetupTokPh: "টোকেন - শুধু অন্য পিসির হাবের জন্য",
      popSetupHint: "সিম্পল কানেক্ট: হাবের ঠিকানা লিখুন - এই পিসি http://127.0.0.1:9235, সেন্টার পিসি http://192.168.1.102:9235 - হাব টোকেন দিন, Connect চাপুন। মোড নিজে থেকেই ঠিক হয় এবং হাবের Connections তালিকায় এক্সটেনশনটি চলে আসবে।",
      popSetupBad: "ঠিকানাটা হাবের মতো দেখাচ্ছে না - লিখুন http://192.168.1.102:9235 (অন্য পিসির ip:port)",
      popSetupConnecting: "সংযোগ হচ্ছে...",
      popSetupOkCenter: "সংযোগ হয়েছে - অন্য পিসির হাব দিয়ে প্রিন্ট হবে",
      popSetupOkLocal: "সংযোগ হয়েছে - এই পিসির হাবে প্রিন্ট হবে",
      popSetupFail: "সেই হাবে পৌঁছানো যায়নি - ঠিকানা ও টোকেন দেখুন (ওই পিসিতে AdvPrint Pro চালু আছে কি না)",
      popSetupSavedLocal: "সেভ হয়েছে। এই পিসির হাব উত্তর দিচ্ছে না - ট্রে আইকন দেখুন / AdvPrint Pro চালু করুন।",
      popStatusCenter: " (সেন্টার হাব)",
      popShareRx: "শেয়ারিং",
      popShareRxOn: "এই পিসি অন্য পিসি থেকে কাজ নেয়",
      popShareRxOff: "এই পিসি শুধু নিজের জন্য প্রিন্ট করে",
      popShareRxMsgOn: "শেয়ারিং চালু - অন্য পিসি সংযোগ পেতে হাব রিস্টার্ট করুন (ট্রে আইকন → Exit, আবার চালু)। ফায়ারওয়াল দেখুন!",
      popShareRxMsgOff: "শেয়ারিং বন্ধ - হাব শুধু এই পিসিতে শোনে (LAN আনবাইন্ড করতে রিস্টার্ট করুন)",
      popShareTx: "শেয়ার সেন্ড মোড",
      popShareTxOn: "প্রিন্ট LAN পিসিতে যাবে",
      popShareTxOff: "এই পিসিতে প্রিন্ট হবে",
      popShareTxOnLan: "প্রিন্ট যাবে",
      popShareTxNoUrl: "শেয়ার সেন্ডের আগে LAN পিসি দরকার - Options > Connection 2 (LAN PC): URL + টোকেন",
      popShareTxMsgOn: "শেয়ার সেন্ড চালু - প্রিন্ট কাজ LAN পিসিতে যাবে (Options-এ Connection 2)",
      popShareTxMsgOff: "শেয়ার সেন্ড বন্ধ - প্রিন্ট কাজ এই পিসিতেই হবে",
      popShareRxOffline: "আগে হাবের সাথে সংযোগ করুন",
      popTestQueued: "টেস্ট পেজ কিউ হয়েছে, জব #",
      popScreenshotQueued: "স্ক্রিনশট কিউ হয়েছে, জব #",
      popCapturing: "স্ক্রিনশট নেওয়া হচ্ছে...",
      popSavingPdf: "পেজ PDF হিসেবে সংরক্ষিত হচ্ছে...",
      popConfigError: "কনফিগ সমস্যা",
      popPrinterSection: "প্রিন্টার",
      popPrinterNone: "কোনো প্রিন্টার পাওয়া যায়নি",
      popPrinterNoneSub: "হাব কোনো প্রিন্টার দেখাচ্ছে না - আগে সংযোগ করুন",
      popPrinterNow: "ওএস ডিফল্ট:",
      popPrinterNoDefault: "কোনো ওএস ডিফল্ট নেই - একটি বাছুন",
      popPrinterDefaultTag: "ডিফল্ট",
      popPrinterLastUsed: "সর্বশেষ ব্যবহৃত:",
      popPrinterSetting: "ডিফল্ট প্রিন্টার সেট হচ্ছে...",
      popPrinterSetOk: "ডিফল্ট প্রিন্টার সেট হয়েছে:",
      popPrinterAlready: "এটিই বর্তমান ওএস ডিফল্ট:",
      popPrinterSetFail: "ডিফল্ট প্রিন্টার সেট করা যায়নি",
      popReloadBtn: "রিলোড",
      popNetOn: "এই পিসিতে হাব সংযুক্ত আছে",
      popNetLan: "LAN শেয়ারিং চালু - অন্য পিসি ও ফোন এই হাবে কাজ পাঠাতে পারবে",
      popNetOff: "হাব অফলাইন",
      popShareRxListen: "শুনছে",
      optLanguage: "ইন্টারফেস ভাষা",
      optLangAuto: "স্বয়ংক্রিয় (ব্রাউজারের ভাষা)",
      optRetryOffline: "হাব ফিরে এলে আবার পাঠান",
      optRetryOfflineDesc: "হাব অফলাইন থাকলে কাজগুলো ব্রাউজারে জমা থাকে এবং হাব চালু হতেই স্বয়ংক্রিয়ভাবে পাঠানো হয় (প্রতি মিনিটে পরীক্ষা)।",
      optDashboard: "হাব ড্যাশবোর্ড খুলুন",
      optAudit: "অডিট লগ খুলুন",
      optRulesRegex: "URL প্যাটার্ন (glob বা regex)",
      optRulesTitle: "পেজ শিরোনামে থাকবে",
      optRulesEnabled: "চালু",
      optRulesType: "ধরন",
      optTypeGlob: "Glob (* ওয়াইল্ডকার্ড)",
      optTypeRegex: "Regex",
      brandLine: "সংস্করণ 3.5.34 - AdvPrint Pro (Advanced Printer) by Bit Dream IT - Innovative Healthcare Solutions - MIT লাইসেন্স - ১০০% লোকাল - কোনো ক্লাউড নেই, কোনো ট্র্যাকিং নেই।"
    }
  };

  function detect() {
    try {
      const ui = (chrome.i18n && chrome.i18n.getUILanguage ?
                  chrome.i18n.getUILanguage() : "en").toLowerCase();
      return ui.startsWith("bn") ? "bn" : "en";
    } catch (_) { return "en"; }
  }

  function dict(lang) {
    return STRINGS[lang] || STRINGS[detect()];
  }

  function t(key, lang) {
    const d = dict(lang);
    return d[key] != null ? d[key] : (STRINGS.en[key] || key);
  }

  function apply(lang) {
    const d = dict(lang);
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const v = d[el.dataset.i18n];
      if (v != null) el.textContent = v;
    });
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
      const v = d[el.dataset.i18nPh];
      if (v != null) el.placeholder = v;
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      const v = d[el.dataset.i18nTitle];
      if (v != null) el.title = v;
    });
  }

  async function currentLang() {
    try {
      const st = await chrome.storage.local.get({ lang: "auto" });
      return st.lang === "auto" ? detect() : st.lang;
    } catch (_) { return detect(); }
  }

  global.AdvPrintI18n = { t, apply, detect, currentLang, languages: Object.keys(STRINGS) };
})(typeof window !== "undefined" ? window : this);
