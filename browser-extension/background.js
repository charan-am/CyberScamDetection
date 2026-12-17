/*
 * MV3 service worker for CG Shield - Smart Protection (V3.4).
 *
 * Three protection modes:
 *   A. Manual checks (default): selected text, pasted text, current page
 *      address and right-click link checks. Nothing runs in pages.
 *   B. Current-session tab link protection: the user explicitly enables it
 *      for one tab. The extension requests the tab origin as an optional host
 *      permission, injects content/link-guard.js into that tab and re-injects
 *      it only while the tab stays on that origin. It is removed when the tab
 *      closes, the user turns it off, or protection is paused or turned off.
 *   C. Approved-site protection: the user explicitly approves one origin.
 *      A dynamic content script is registered for that origin only while
 *      protection is on and not paused, and is unregistered when revoked.
 *
 * The worker makes no network requests, never reads cookies/history, and never
 * stores message text. Writes session-tab bookkeeping and aggregate counts.
 */

import { analyseText, analyseUrl } from "./analyzer.mjs";

const MENU_SELECTION_ID = "cg-shield-check-selection";
const MENU_LINK_ID = "cg-shield-check-link";
const MAX_SELECTION_CHARS = 4000;
const WINDOW_WIDTH = 460;
const WINDOW_HEIGHT = 760;
const STATE_DEFAULTS = { enabled: true, paused: false, siteOrigins: [] };
const SESSION_KEY = "sessionTabs";
const DYNAMIC_SCRIPT_PREFIX = "cg-site-";
const LINK_GUARD_FILE = "content/link-guard.js";

const SUPPORTED_SITE_ORIGINS = [
  { origin: "https://mail.google.com", label: "Gmail (experimental)", adapter: "selected text check" },
  { origin: "https://web.whatsapp.com", label: "WhatsApp Web", adapter: "selected text check; optional session-only new-link check" },
  { origin: "https://messages.google.com", label: "Google Messages Web", adapter: "selected text check" },
];

let memorySessionTabs = null;

function readState() {
  return chrome.storage.local.get(STATE_DEFAULTS).catch(() => ({ ...STATE_DEFAULTS }));
}

async function readSessionTabs() {
  if (!chrome.storage.session) {
    if (!memorySessionTabs) memorySessionTabs = {};
    return { ...memorySessionTabs };
  }
  try {
    const stored = await chrome.storage.session.get({ [SESSION_KEY]: {} });
    const value = stored && stored[SESSION_KEY];
    return value && typeof value === "object" ? value : {};
  } catch {
    return {};
  }
}

async function writeSessionTabs(tabs) {
  if (!chrome.storage.session) {
    memorySessionTabs = { ...tabs };
    return;
  }
  try {
    await chrome.storage.session.set({ [SESSION_KEY]: tabs });
  } catch {
    memorySessionTabs = { ...tabs };
  }
}

function normaliseOrigin(raw) {
  if (typeof raw !== "string") return "";
  try {
    const url = new URL(raw);
    if (url.protocol !== "https:" && url.protocol !== "http:") return "";
    if (url.username || url.password) return "";
    return url.origin;
  } catch {
    return "";
  }
}

function patternForOrigin(origin) {
  return `${origin}/*`;
}

function scriptIdForOrigin(origin) {
  return DYNAMIC_SCRIPT_PREFIX + origin.replace(/[^a-zA-Z0-9]/g, "_");
}

function trustedSender(sender) {
  return Boolean(sender && sender.id === chrome.runtime.id);
}

function serialiseUrlResult(result) {
  return {
    valid: result.valid,
    warning: result.warning,
    warningLevel: result.warningLevel,
    statusLabel: result.statusLabel,
    summary: result.summary,
    displayHost: result.host || "",
    registeredDomain: result.registeredDomain || "",
    https: Boolean(result.https),
    findings: (result.findings || []).slice(0, 10).map((item) => ({
      code: item.code,
      label: item.label,
      severity: item.severity,
      detail: item.detail,
      advice: item.advice || "",
    })),
    safetyAdvice: (result.safetyAdvice || []).slice(0, 3),
    limitations: (result.limitations || []).slice(0, 3),
    modelUsed: false,
    networkUsed: false,
  };
}

function serialiseTextResult(result) {
  return {
    valid: result.valid,
    warningLevel: result.warningLevel,
    statusLabel: result.statusLabel,
    summary: result.summary,
    channel: result.channel,
    findings: (result.findings || []).slice(0, 12).map((item) => ({
      code: item.code,
      label: item.label,
      severity: item.severity,
      detail: item.detail,
      evidence: item.evidence || "",
      advice: item.advice || "",
    })),
    safetyAdvice: (result.safetyAdvice || []).slice(0, 3),
    limitations: (result.limitations || []).slice(0, 4),
    modelUsed: false,
    networkUsed: false,
  };
}

/* ------------------------------------------------------------------ */
/* Local protection dashboard counters                                 */
/* ------------------------------------------------------------------ */
/* Only aggregate counts and a fixed status label are stored. Message  */
/* text, URLs, page titles and hostnames are never written here.       */

const ACTIVITY_DEFAULTS = {
  scans: 0,
  linksChecked: 0,
  messagesChecked: 0,
  suspicious: 0,
  flaggedLinks: 0, flaggedMessages: 0, pages: 0,
  warningsShown: 0,
  last: null,
};
const ACTIVITY_KINDS = ["message", "selection", "url", "warning", "page"];
const ACTIVITY_LEVELS = ["high", "medium", "low", "none", "unknown"];

function cleanCount(value) {
  return Number.isFinite(value) ? Math.max(0, Math.floor(value)) : 0;
}

function cleanLevel(value) {
  if (value === "clean") return "low";
  return ACTIVITY_LEVELS.includes(value) ? value : "unknown";
}

async function readActivity() {
  if (!chrome.storage || !chrome.storage.local) return { ...ACTIVITY_DEFAULTS };
  try {
    const stored = await chrome.storage.local.get({ activity: null });
    const raw = stored && stored.activity;
    if (!raw || typeof raw !== "object") return { ...ACTIVITY_DEFAULTS };
    const last = raw.last && typeof raw.last === "object"
      ? {
          level: cleanLevel(raw.last.level),
          kind: ACTIVITY_KINDS.includes(raw.last.kind) ? raw.last.kind : "message",
          at: typeof raw.last.at === "string" ? raw.last.at.slice(0, 30) : "",
        }
      : null;
    return {
      scans: cleanCount(raw.scans),
      linksChecked: cleanCount(raw.linksChecked),
      messagesChecked: cleanCount(raw.messagesChecked),
      suspicious: cleanCount(raw.suspicious),
      flaggedLinks: cleanCount(raw.flaggedLinks),
      flaggedMessages: cleanCount(raw.flaggedMessages),
      pages: cleanCount(raw.pages),
      warningsShown: cleanCount(raw.warningsShown),
      last,
    };
  } catch {
    return { ...ACTIVITY_DEFAULTS };
  }
}

let writes = Promise.resolve();
function enqueue(task) {
  const pending = writes.then(task);
  writes = pending.catch(() => {});
  return pending;
}

async function recordActivity(kind, result) {
  const safeKind = ACTIVITY_KINDS.includes(kind) ? kind : "message";
  const activity = await readActivity();
  const level = cleanLevel(result && result.warningLevel);
  const suspicious = level === "high" || level === "medium";

  if (safeKind === "warning") {
    activity.warningsShown += 1;
  } else if (safeKind === "url" || safeKind === "page") {
    if (safeKind === "page") activity.pages++;
    if (suspicious) activity.flaggedLinks++;
    activity.scans += 1;
    activity.linksChecked += 1;
    if (suspicious) activity.suspicious += 1;
  } else {
    activity.scans += 1;
    activity.messagesChecked += 1;
    if (suspicious) activity.flaggedMessages++;
    if (suspicious) activity.suspicious += 1;
  }

  if (safeKind !== "warning") activity.last = {
    level,
    kind: safeKind,
    at: new Date().toISOString(),
  };

  try {
    await chrome.storage.local.set({ activity });
  } catch {
    /* storage full or disabled: counters simply stay unchanged */
  }
  return activity;
}

function openAssistantWindow(question) {
  let url = chrome.runtime.getURL("assistant.html");
  const clean = question === "Why was this link flagged?" ? question.slice(0, 160) : "";
  if (clean) url += `#q=${encodeURIComponent(clean)}`;
  chrome.windows.create({
    url,
    type: "popup",
    width: WINDOW_WIDTH,
    height: WINDOW_HEIGHT,
  });
}

/* ------------------------------------------------------------------ */
/* Context menus                                                       */
/* ------------------------------------------------------------------ */

const MENUS = [
  { id: MENU_SELECTION_ID, title: "Check selection with CG Shield", contexts: ["selection"] },
  { id: MENU_LINK_ID, title: "Check link address with CG Shield", contexts: ["link"] },
];

// create() returns the ID immediately, not a completion promise. Chrome 116
// also needs callbacks for removeAll/update. Read lastError inside the callback.
function menuCall(operation, invoke) {
  return new Promise((resolve, reject) => {
    const pending = invoke(() => {
      const error = chrome.runtime.lastError;
      if (error) reject(new Error(`${operation}: ${error.message}`));
      else resolve();
    });
    if (pending?.then) pending.then(resolve, reject);
  });
}

// Chrome owns the menus across MV3 worker suspensions. An unknown cache on
// wake is not a reason to recreate them. Serialize the complete transaction,
// including its state read, so a late callback cannot undo a newer pause.
let menuQueue = Promise.resolve();
let menuVisible;
let rebuildMenus = false;

function syncMenu(install = false) {
  const task = menuQueue.then(async () => {
    if (install && menuVisible === undefined) rebuildMenus = true;
    const { enabled, paused } = await chrome.storage.local.get(STATE_DEFAULTS);
    const visible = enabled && !paused;
    if (visible === menuVisible && !rebuildMenus) return;
    if (!rebuildMenus) {
      try {
        for (const {id} of MENUS) {
          await menuCall(`update ${id}`, done => chrome.contextMenus.update(id, {visible}, done));
        }
        menuVisible = visible;
        return;
      } catch (error) {
        // Repair an interrupted installation or missing browser-owned entry.
        console.warn("CG Shield: menu update failed; rebuilding once", error);
        rebuildMenus = true;
      }
    }
    menuVisible = undefined;
    await menuCall("removeAll", done => chrome.contextMenus.removeAll(done));
    for (const item of MENUS) {
      await menuCall(`create ${item.id}`, done => chrome.contextMenus.create({...item, visible}, done));
    }
    menuVisible = visible;
    rebuildMenus = false;
  });
  // Report failures even for lifecycle events with no response channel.
  // Keep the queue usable and leave a failed build dirty for the next sync.
  menuQueue = task.catch(error => console.error("CG Shield: context menu sync failed", error));
  return task;
}

// Never put user content in a window URL, even in its fragment.
const pendingMenus = new Map();
function openPopupWindow(kind, value) {
  const token = crypto.randomUUID();
  if (pendingMenus.size >= 8) pendingMenus.delete(pendingMenus.keys().next().value);
  pendingMenus.set(token, { kind, value, expires: Date.now() + 15000 });
  setTimeout(() => pendingMenus.delete(token), 15000);
  const page = chrome.runtime.getURL("popup.html");
  chrome.windows.create({
    url: `${page}#check=${token}`,
    type: "popup",
    width: WINDOW_WIDTH,
    height: WINDOW_HEIGHT,
  });
}

chrome.contextMenus.onClicked.addListener((info) => {
  if (info.menuItemId !== MENU_SELECTION_ID && info.menuItemId !== MENU_LINK_ID) {
    return;
  }
  readState().then((state) => {
    if (!state.enabled || state.paused) {
      return;
    }
    if (info.menuItemId === MENU_SELECTION_ID) {
      const selected =
        typeof info.selectionText === "string" ? info.selectionText.trim() : "";
      if (!selected) {
        return;
      }
      const text = selected.slice(0, MAX_SELECTION_CHARS);
      openPopupWindow("selection", text);
      return;
    }
    const link = typeof info.linkUrl === "string" ? info.linkUrl : "";
    if (!link) {
      return;
    }
    openPopupWindow("link", link.length <= 4096 ? link : "");
  });
});

/* ------------------------------------------------------------------ */
/* Dynamic content scripts for approved sites (mode C)                 */
/* ------------------------------------------------------------------ */

async function registeredIds() {
  try {
    const scripts = await chrome.scripting.getRegisteredContentScripts();
    return new Map(scripts.map((script) => [script.id, script]));
  } catch {
    return new Map();
  }
}

async function unregisterScript(id) {
  try {
    await chrome.scripting.unregisterContentScripts({ ids: [id] });
  } catch {
    /* already gone */
  }
}

async function syncSiteScripts() {
  const state = await readState();
  const desiredOrigins =
    state.enabled && !state.paused
      ? (Array.isArray(state.siteOrigins) ? state.siteOrigins : [])
          .map(normaliseOrigin)
          .filter(Boolean)
      : [];

  const registered = await registeredIds();
  const desiredIds = new Set();
  for (const origin of desiredOrigins) {
    if (siteInfoFor(origin) && await chrome.permissions.contains({ origins: [patternForOrigin(origin)] })) {
      desiredIds.add(scriptIdForOrigin(origin));
    }
  }

  for (const id of registered.keys()) {
    if (id.startsWith(DYNAMIC_SCRIPT_PREFIX) && !desiredIds.has(id)) {
      await unregisterScript(id);
    }
  }

  for (const origin of desiredOrigins) {
    const id = scriptIdForOrigin(origin);
    if (!desiredIds.has(id) || registered.has(id)) continue;
    const pattern = patternForOrigin(origin);
    let granted = false;
    try {
      granted = await chrome.permissions.contains({ origins: [pattern] });
    } catch {
      granted = false;
    }
    if (!granted) continue;
    try {
      await chrome.scripting.registerContentScripts([
        {
          id,
          js: [LINK_GUARD_FILE],
          matches: [pattern],
          runAt: "document_idle",
          persistAcrossSessions: true,
          allFrames: false,
        },
      ]);
    } catch {
      /* registration can fail for restricted origins; nothing is forced */
    }
  }
}

/* ------------------------------------------------------------------ */
/* Session tab protection (mode B)                                     */
/* ------------------------------------------------------------------ */

async function injectGuard(tabId) {
  try {
    await chrome.scripting.executeScript({
      target: { tabId },
      files: [LINK_GUARD_FILE],
    });
    return true;
  } catch {
    return false;
  }
}

function messageTab(tabId, message) {
  try {
    chrome.tabs.sendMessage(tabId, message).catch(() => {});
  } catch {
    /* tab has no content script or is gone */
  }
}

function disableEverywhereInTabs() {
  try {
    chrome.tabs.query({}, (tabs) => {
      if (chrome.runtime.lastError || !Array.isArray(tabs)) return;
      for (const tab of tabs) {
        if (typeof tab.id === "number") {
          messageTab(tab.id, { type: "CG_DISABLE_SITE" });
        }
      }
    });
  } catch {
    /* ignore */
  }
}

function disableTabsForOrigin(origin) {
  if (!origin) return;
  try {
    chrome.tabs.query({}, (tabs) => {
      if (chrome.runtime.lastError || !Array.isArray(tabs)) return;
      for (const tab of tabs) {
        if (typeof tab.id === "number" && typeof tab.url === "string" && tab.url.startsWith(origin + "/")) {
          messageTab(tab.id, { type: "CG_DISABLE_SITE" });
        }
      }
    });
  } catch {
    /* ignore */
  }
}

async function releaseSessionOriginIfUnused(origin, tabs) {
  if (!origin) return;
  const state = await readState();
  if ((state.siteOrigins || []).map(normaliseOrigin).includes(origin)) return;
  const stillUsed = Object.values(tabs).some((entry) => entry && entry.origin === origin);
  if (stillUsed) return;
  try {
    await chrome.permissions.remove({ origins: [patternForOrigin(origin)] });
  } catch {
    /* permission may already be gone */
  }
}

async function enableTabProtection(tabId, rawOrigin) {
  const origin = normaliseOrigin(rawOrigin);
  if (!origin || typeof tabId !== "number") {
    return { ok: false, reason: "This tab does not have a checkable web address." };
  }
  let granted = false;
  try {
    granted = await chrome.permissions.contains({ origins: [patternForOrigin(origin)] });
  } catch {
    granted = false;
  }
  if (!granted) {
    return { ok: false, reason: "Site access was not granted, so link protection was not enabled." };
  }
  const state = await readState();
  if (!state.enabled || state.paused || normaliseOrigin((await chrome.tabs.get(tabId)).url) !== origin) {
    return { ok: false, reason: "The tab changed or protection is paused." };
  }
  const tabs = await readSessionTabs();
  tabs[String(tabId)] = { origin, createdAt: Date.now() };
  await writeSessionTabs(tabs);
  const injected = await injectGuard(tabId);
  if (!injected) {
    await disableTabProtection(tabId);
    return { ok: false, reason: "The browser did not allow the check on this page (browser and store pages are protected)." };
  }
  return { ok: true, origin, label: siteLabel(origin) };
}

async function disableTabProtection(tabId) {
  const tabs = await readSessionTabs();
  const key = String(tabId);
  const entry = tabs[key];
  if (!entry) {
    return { ok: true, removed: false };
  }
  delete tabs[key];
  await writeSessionTabs(tabs);
  messageTab(tabId, { type: "CG_DISABLE_SITE" });
  await releaseSessionOriginIfUnused(entry.origin, tabs);
  return { ok: true, removed: true };
}

function siteLabel(origin) {
  const match = SUPPORTED_SITE_ORIGINS.find((site) => site.origin === origin);
  if (match) return match.label;
  try {
    return new URL(origin).hostname;
  } catch {
    return origin;
  }
}

function siteInfoFor(origin) {
  return SUPPORTED_SITE_ORIGINS.find((site) => site.origin === origin) || null;
}

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== "complete") return;
  const tabs = await readSessionTabs();
  const entry = tabs[String(tabId)];
  if (!entry) return;
  const tabOrigin = normaliseOrigin(tab && tab.url);
  if (!tabOrigin || tabOrigin !== entry.origin) {
    delete tabs[String(tabId)];
    await writeSessionTabs(tabs);
    await releaseSessionOriginIfUnused(entry.origin, tabs);
    return;
  }
  const state = await readState();
  if (!state.enabled || state.paused) {
    delete tabs[String(tabId)];
    await writeSessionTabs(tabs);
    return;
  }
  await injectGuard(tabId);
});

chrome.tabs.onRemoved.addListener(async (tabId) => {
  const tabs = await readSessionTabs();
  const key = String(tabId);
  const entry = tabs[key];
  if (!entry) return;
  delete tabs[key];
  await writeSessionTabs(tabs);
  await releaseSessionOriginIfUnused(entry.origin, tabs);
});

async function rehydrateSessionTabs() {
  const tabs = await readSessionTabs();
  const keys = Object.keys(tabs);
  if (!keys.length) return;
  const state = await readState();
  if (!state.enabled || state.paused) {
    await writeSessionTabs({});
    return;
  }
  const next = {};
  for (const key of keys) {
    const entry = tabs[key];
    const tabId = Number(key);
    if (!entry || !Number.isFinite(tabId)) continue;
    try {
      const tab = await chrome.tabs.get(tabId);
      const tabOrigin = normaliseOrigin(tab && tab.url);
      if (!tabOrigin || tabOrigin !== entry.origin) continue;
      const injected = await injectGuard(tabId);
      if (injected) next[key] = entry;
    } catch {
      /* tab is gone */
    }
  }
  await writeSessionTabs(next);
}

/* ------------------------------------------------------------------ */
/* Messaging                                                           */
/* ------------------------------------------------------------------ */

async function handleMessage(message, sender, sendResponse) {
  if (!trustedSender(sender)) {
    sendResponse({ ok: false, reason: "untrusted_sender" });
    return;
  }
  const type = message && message.type;
  if (type === "CG_TAKE_MENU") {
    const item = pendingMenus.get(message.token);
    pendingMenus.delete(message.token);
    const ok = item && item.expires > Date.now() &&
      sender.url?.startsWith(chrome.runtime.getURL("popup.html"));
    sendResponse(ok ? {ok: true, kind: item.kind, value: item.value} : {ok: false});
    return;
  }

  if (type === "CG_GUARD_ACCESS") {
    const origin = normaliseOrigin(sender.url);
    const state = await readState();
    const site = Boolean(siteInfoFor(origin) && state.siteOrigins.includes(origin));
    const session = (await readSessionTabs())[sender.tab?.id]?.origin === origin;
    const ok = Boolean(origin && state.enabled && !state.paused && (site || session) &&
      await chrome.permissions.contains({ origins: [patternForOrigin(origin)] }));
    sendResponse({ ok, site: ok && site });
    return;
  }

  if (type === "CG_CHECK_LINK") {
    const url = typeof message.url === "string" && message.url.length <= 4096 ? message.url : "";
    const result = serialiseUrlResult(analyseUrl(url));
    if (!result.valid) Object.assign(result, {
      warning: true, warningLevel: "unknown", statusLabel: "Address could not be checked.",
      summary: "The address is malformed or too long. Verify the destination independently.",
    });
    if (result.valid) enqueue(() => recordActivity("url", result));
    sendResponse({ ok: true, result });
    return;
  }

  if (type === "CG_CHECK_TEXT") {
    const text = typeof message.text === "string" ? message.text.slice(0, MAX_SELECTION_CHARS) : "";
    const channel = typeof message.channel === "string" ? message.channel : "other";
    const result = serialiseTextResult(analyseText(text, { channel }));
    sendResponse({ ok: true, result });
    return;
  }

  if (type === "CG_ENABLE_TAB_PROTECTION") {
    const result = await enableTabProtection(
      message.tabId,
      message.origin,
    );
    sendResponse(result);
    return;
  }

  if (type === "CG_DISABLE_TAB_PROTECTION") {
    const result = await disableTabProtection(
      message.tabId,
    );
    sendResponse(result);
    return;
  }

  if (type === "CG_SYNC_PROTECTION") {
    const menusReady = await syncMenu().then(() => true, () => false);
    await syncSiteScripts();
    const state = await readState();
    if (!state.enabled || state.paused) {
      disableEverywhereInTabs();
      const tabs = await readSessionTabs();
      await writeSessionTabs({});
      const origins = new Set(
        Object.values(tabs)
          .map((entry) => (entry && entry.origin) || "")
          .filter(Boolean),
      );
      for (const origin of origins) {
        await releaseSessionOriginIfUnused(origin, {});
      }
    }
    sendResponse(menusReady ? { ok: true } : { ok: false, reason: "menu_sync_failed" });
    return;
  }

  if (type === "CG_GET_STATUS") {
    const state = await readState();
    const sessionTabs = await readSessionTabs();
    sendResponse({
      ok: true,
      state,
      sessionTabs,
      supportedSites: SUPPORTED_SITE_ORIGINS,
      linkGuardFile: LINK_GUARD_FILE,
    });
    return;
  }

  if (type === "CG_RECORD_ACTIVITY") {
    const activity = await enqueue(() => recordActivity(message.kind, message.result || {}));
    sendResponse({ ok: true, activity });
    return;
  }

  if (type === "CG_GET_ACTIVITY") {
    sendResponse({ ok: true, activity: await readActivity() });
    return;
  }

  if (type === "CG_CLEAR_ACTIVITY") {
    const activity = { ...ACTIVITY_DEFAULTS };
    await enqueue(async () => {
      await chrome.storage.local.set({ activity });
    });
    sendResponse({ ok: true, activity });
    return;
  }

  if (type === "CG_OPEN_ASSISTANT") {
    openAssistantWindow(message.question);
    sendResponse({ ok: true });
    return;
  }

  sendResponse({ ok: false, reason: "unknown_message" });
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  handleMessage(message, sender, sendResponse).catch(() => {
    sendResponse({ ok: false, reason: "handler_error" });
  });
  return true;
});

/* ------------------------------------------------------------------ */
/* Lifecycle                                                           */
/* ------------------------------------------------------------------ */

// Only the official top-level site may check presence. Never forward external
// messages to the internal scan, settings or menu handlers.
chrome.runtime.onMessageExternal?.addListener((message, sender, respond) => {
  if (sender.id || sender.frameId !== 0 || sender.origin !== "https://cg-shield.vercel.app" ||
      message?.type !== "CG_PRESENT" || typeof message.nonce !== "string" ||
      !/^[a-f0-9-]{36}$/.test(message.nonce)) return;
  respond({type:"CG_PRESENT", nonce:message.nonce});
});

chrome.runtime.onInstalled.addListener(({reason}) => {
  if (reason === "install") chrome.tabs.create({url: chrome.runtime.getURL("welcome.html")});
  if (reason === "install" || reason === "update") syncMenu(true);
  syncSiteScripts();
  try {
    chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: false }).catch(() => {});
  } catch {
    /* sidePanel API unavailable in this browser/build */
  }
});

chrome.runtime.onStartup.addListener(() => {
  syncSiteScripts();
  rehydrateSessionTabs();
});

chrome.storage.onChanged.addListener((changes, areaName) => {
  if (areaName !== "local") return;
  if (changes.enabled || changes.paused) syncMenu();
  if (changes.enabled || changes.paused || changes.siteOrigins) {
    syncSiteScripts();
    readState().then(async (state) => {
      if (!state.enabled || state.paused) {
        disableEverywhereInTabs();
        const tabs = await readSessionTabs();
        await writeSessionTabs({});
        const origins = new Set(
          Object.values(tabs)
            .map((entry) => (entry && entry.origin) || "")
            .filter(Boolean),
        );
        for (const origin of origins) {
          await releaseSessionOriginIfUnused(origin, {});
        }
      }
    });
  }
});

if (chrome.permissions && chrome.permissions.onRemoved) {
  chrome.permissions.onRemoved.addListener(async (removed) => {
    const origins = (removed && removed.origins) || [];
    const tabs = await readSessionTabs();
    let changed = false;
    for (const [id, entry] of Object.entries(tabs)) {
      if (!await chrome.permissions.contains({ origins: [patternForOrigin(entry.origin)] })) {
        delete tabs[id];
        changed = true;
        messageTab(Number(id), { type: "CG_DISABLE_SITE" });
      }
    }
    if (changed) await writeSessionTabs(tabs);
    await syncSiteScripts();
    // URLs may already be hidden after Chrome revokes access.
    for (const tab of await chrome.tabs.query({})) {
      messageTab(tab.id, { type: "CG_RECHECK_ACCESS" });
    }
    for (const pattern of origins) {
      const origin = normaliseOrigin(pattern.replace(/\*.*$/, ""));
      if (origin) disableTabsForOrigin(origin);
    }
  });
}

async function bootstrap() {
  try {
    const behavior = await chrome.sidePanel.getPanelBehavior();
    if (!behavior || behavior.openPanelOnActionClick !== false) {
      await chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: false });
    }
  } catch {
    /* sidePanel API unavailable; popup fallback still works */
  }
}

bootstrap();
syncSiteScripts();
