import { analyseText, analyseUrl } from "./analyzer.mjs";
import {
  buildHostedPayload,
  describeHostedRequest,
  formatHostedResponse,
  requestHostPermission,
  sendHosted,
  validateHostedEndpoint,
} from "./hosted.mjs";

const messageText = document.getElementById("message-text");
const channelSelect = document.getElementById("channel-select");
const checkMessage = document.getElementById("check-message");
const clearAll = document.getElementById("clear-all");
const checkUrl = document.getElementById("check-url");
const checkSelection = document.getElementById("check-selection");
const selectionStatus = document.getElementById("selection-status");
const urlShown = document.getElementById("url-shown");
const selectionBanner = document.getElementById("selection-banner");
const linkBanner = document.getElementById("link-banner");

const protectionState = document.getElementById("protection-state");
const protectionBar = protectionState.closest(".protection-state");
const pauseProtection = document.getElementById("pause-protection");
const toggleProtection = document.getElementById("toggle-protection");
const disabledBanner = document.getElementById("disabled-banner");

const result = document.getElementById("result");
const resultKind = document.getElementById("result-kind");
const resultBadge = document.getElementById("result-badge");
const resultSummary = document.getElementById("result-summary");
const resultNote = document.getElementById("result-note");
const resultAction = document.getElementById("result-action");
const resultActionText = document.getElementById("result-action-text");
const findingList = document.getElementById("finding-list");
const emptyFindings = document.getElementById("empty-findings");
const resultLimitations = document.getElementById("result-limitations");

const tabSite = document.getElementById("tab-site");
const adapterNote = document.getElementById("adapter-note");
const enableTabProtection = document.getElementById("enable-tab-protection");
const disableTabProtection = document.getElementById("disable-tab-protection");
const enableSiteProtection = document.getElementById("enable-site-protection");
const disableSiteProtection = document.getElementById("disable-site-protection");
const protectionStatus = document.getElementById("protection-status");
const siteList = document.getElementById("site-list");
const siteEmpty = document.getElementById("site-empty");
const openSettings = document.getElementById("open-settings");

const statScans = document.getElementById("stat-scans");
const statLinks = document.getElementById("stat-links");
const statMessages = document.getElementById("stat-messages");
const statSuspicious = document.getElementById("stat-suspicious");
const statWarnings = document.getElementById("stat-warnings");
const lastResult = document.getElementById("last-result");
const clearActivity = document.getElementById("clear-activity");

const openAssistant = document.getElementById("open-assistant");
const assistantStatus = document.getElementById("assistant-status");

const hostedEndpoint = document.getElementById("hosted-endpoint");
const hostedValidation = document.getElementById("hosted-validation");
const hostedPreview = document.getElementById("hosted-preview");
const hostedConsent = document.getElementById("hosted-consent");
const hostedSend = document.getElementById("hosted-send");
const hostedCancel = document.getElementById("hosted-cancel");
const hostedStatus = document.getElementById("hosted-status");
const hostedResult = document.getElementById("hosted-result");
const hostedSummary = document.getElementById("hosted-summary");
const hostedFindings = document.getElementById("hosted-findings");
const hostedActions = document.getElementById("hosted-actions");

const URL_NOTE =
  "Structural analysis only - reputation not checked. HTTPS alone is not treated as trust, and the address was not opened.";
const TEXT_NOTE =
  "Rule-based findings only. The English SMS model is not used here, so no fraud probability is shown.";
const MAX_SELECTION_CHARS = 4000;
const STATE_DEFAULTS = { enabled: true, paused: false, siteOrigins: [] };
const STATE_KEY = "cg-shield-state";

let state = { ...STATE_DEFAULTS };
let currentTab = null;
let currentOrigin = "";
let currentHost = "";
let protectionInfo = { sessionTabs: {}, supportedSites: [] };
let hostedController = null;

function hasExtensionStorage() {
  return Boolean(globalThis.chrome && chrome.storage && chrome.storage.local);
}

function hasRuntime() {
  return Boolean(globalThis.chrome && chrome.runtime && chrome.runtime.id);
}

function normaliseOrigins(value) {
  if (!Array.isArray(value)) return [];
  const out = [];
  for (const item of value) {
    if (typeof item !== "string") continue;
    try {
      const url = new URL(item);
      if (url.protocol !== "https:" && url.protocol !== "http:") continue;
      if (url.username || url.password) continue;
      if (!out.includes(url.origin)) out.push(url.origin);
    } catch {
      /* ignore malformed stored values */
    }
  }
  return out.slice(0, 20);
}

function normaliseState(raw) {
  const base = raw && typeof raw === "object" ? raw : {};
  return {
    enabled: base.enabled !== false,
    paused: base.enabled !== false && base.paused === true,
    siteOrigins: normaliseOrigins(base.siteOrigins),
  };
}

function sendRuntimeMessage(message) {
  return new Promise((resolve) => {
    if (!hasRuntime()) {
      resolve({ ok: false, reason: "no_runtime" });
      return;
    }
    try {
      chrome.runtime.sendMessage(message, (response) => {
        if (chrome.runtime.lastError) {
          resolve({ ok: false, reason: "runtime_error" });
          return;
        }
        resolve(response || { ok: false, reason: "no_response" });
      });
    } catch {
      resolve({ ok: false, reason: "send_failed" });
    }
  });
}

async function loadState() {
  if (hasExtensionStorage()) {
    try {
      const stored = await chrome.storage.local.get(STATE_DEFAULTS);
      return normaliseState(stored);
    } catch {
      return { ...STATE_DEFAULTS };
    }
  }
  try {
    const raw = localStorage.getItem(STATE_KEY);
    return normaliseState(raw ? JSON.parse(raw) : null);
  } catch {
    return { ...STATE_DEFAULTS };
  }
}

async function saveState(next) {
  state = normaliseState(next);
  if (hasExtensionStorage()) {
    await chrome.storage.local.set(state);
  } else {
    try {
      localStorage.setItem(STATE_KEY, JSON.stringify(state));
    } catch {
      /* The popup still works for this session. */
    }
  }
  applyState();
  renderSiteList();
  updateProtectionButtons();
  await sendRuntimeMessage({ type: "CG_SYNC_PROTECTION" });
  await refreshProtectionInfo();
}

function setProtectionState(text, level) {
  protectionState.textContent = text;
  if (protectionBar) protectionBar.dataset.state = level;
}

function applyState() {
  setProtectionState(
    !state.enabled
      ? "Off - checks and menus disabled"
      : state.paused
        ? "Paused - link checks off; manual checks available"
        : "On - manual checks only",
    !state.enabled ? "off" : state.paused ? "paused" : "on",
  );
  pauseProtection.textContent = state.paused ? "Resume" : "Pause";
  pauseProtection.disabled = !state.enabled;
  toggleProtection.textContent = state.enabled ? "Turn off" : "Turn on";
  disabledBanner.hidden = state.enabled;
  checkMessage.disabled = !state.enabled;
  checkUrl.disabled = !state.enabled;
  checkSelection.disabled = !state.enabled;
  messageText.disabled = !state.enabled;
  channelSelect.disabled = !state.enabled;
  if (!state.enabled || state.paused) hostedController?.abort();
  if (!state.enabled) {
    result.hidden = true;
    hostedResult.hidden = true;
    hostedStatus.textContent = "Protection is off. Turn it on to send anything.";
    protectionStatus.textContent = "Protection is off. No page checks are running.";
  }
  if (state.paused) {
    protectionStatus.textContent = "Protection is paused. Resume it to enable link checks.";
  }
  updateProtectionButtons();
  updateHostedPreview();
}

function clearChildren(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

function clearFindings() {
  clearChildren(findingList);
}

function clearHostedFindings() {
  clearChildren(hostedFindings);
}

function renderFinding(finding) {
  const item = document.createElement("li");
  item.className = finding.severity || "info";

  const label = document.createElement("span");
  label.className = "finding-label";
  label.textContent = finding.label || finding.code || "Indicator";
  item.appendChild(label);

  const detail = document.createElement("span");
  detail.className = "finding-detail";
  detail.textContent = finding.detail || "";
  item.appendChild(detail);

  const evidenceValue = Array.isArray(finding.evidence)
    ? finding.evidence.join(" - ")
    : typeof finding.evidence === "string"
      ? finding.evidence
      : "";
  if (evidenceValue) {
    const evidence = document.createElement("span");
    evidence.className = "finding-evidence";
    evidence.textContent = evidenceValue;
    item.appendChild(evidence);
  }

  if (finding.advice) {
    const advice = document.createElement("span");
    advice.className = "finding-evidence";
    advice.textContent = `Advice: ${finding.advice}`;
    item.appendChild(advice);
  }

  return item;
}

function nextStep(analysis) {
  if (Array.isArray(analysis.safetyAdvice) && analysis.safetyAdvice.length) {
    return analysis.safetyAdvice[0];
  }
  return "No known pattern matched, but verify the sender before acting. Never share an OTP, PIN, CVV or password.";
}

const LEVEL_WORDS = {
  high: "High",
  medium: "Medium",
  low: "Low",
  none: "None",
  unknown: "Unknown",
};
const KIND_WORDS = {
  page: "page address check",
  message: "message check",
  selection: "selected text check",
  url: "link check",
  warning: "link warning",
};

function renderActivity(activity) {
  if (!statScans) return;
  const data = activity && typeof activity === "object" ? activity : {};
  statScans.textContent = String(Number(data.scans) || 0);
  statLinks.textContent = String(Number(data.linksChecked) || 0);
  statMessages.textContent = String(Number(data.messagesChecked) || 0);
  statSuspicious.textContent = String(Number(data.suspicious) || 0);
  statWarnings.textContent = String(Number(data.warningsShown) || 0);
  document.getElementById("breakdown").textContent =
    `Page addresses checked: ${data.pages || 0} · Flagged links: ${data.flaggedLinks || 0} · Flagged messages: ${data.flaggedMessages || 0}`;
  const last = data.last;
  if (!last || typeof last !== "object") {
    lastResult.textContent = "No checks yet.";
    return;
  }
  const when = last.at ? new Date(last.at).toLocaleString() : "just now";
  const word = LEVEL_WORDS[last.level] || "Unknown";
  const kindWord = KIND_WORDS[last.kind] || "check";
  lastResult.textContent = `Last ${kindWord}: risk ${word}. ${when}.`;
}

async function recordActivity(kind, analysis) {
  if (!hasRuntime()) return;
  const response = await sendRuntimeMessage({
    type: "CG_RECORD_ACTIVITY",
    kind,
    result: {
      warningLevel: analysis && analysis.warningLevel,
      statusLabel: analysis && analysis.statusLabel,
    },
  });
  if (response && response.ok) renderActivity(response.activity);
}

async function refreshActivity() {
  if (!hasRuntime()) {
    renderActivity(null);
    return;
  }
  const response = await sendRuntimeMessage({ type: "CG_GET_ACTIVITY" });
  if (response && response.ok) renderActivity(response.activity);
}

function render(kindLabel, badge, analysis, note, activityKind = "message") {
  if (!state.enabled) {
    return;
  }
  result.hidden = false;
  resultKind.textContent = kindLabel;
  const risk = analysis.valid ? (LEVEL_WORDS[analysis.warningLevel] || "Low") : "Unknown";
  resultBadge.textContent = `${badge} · Risk: ${risk}`;
  resultSummary.textContent = analysis.statusLabel || analysis.summary || "";
  resultNote.textContent = [analysis.summary, note].filter(Boolean).join(" ");
  resultAction.hidden = false;
  resultActionText.textContent = nextStep(analysis);

  clearFindings();
  for (const finding of analysis.findings || []) {
    findingList.appendChild(renderFinding(finding));
  }

  const empty = !analysis.findings || analysis.findings.length === 0;
  emptyFindings.hidden = !empty;
  resultLimitations.textContent = Array.isArray(analysis.limitations)
    ? analysis.limitations.join(" ")
    : "";
  result.scrollIntoView({ block: "nearest" });
  if (analysis.valid) recordActivity(activityKind, analysis);
}

function hostedKind() {
  const channel = channelSelect.value;
  if (channel === "sms" || channel === "email") return channel;
  return "whatsapp";
}

function currentHostedPayload() {
  return buildHostedPayload(hostedKind(), messageText.value.trim());
}

function updateHostedPreview() {
  const { payload, truncated } = currentHostedPayload();
  const endpointCheck = validateHostedEndpoint(hostedEndpoint.value);
  const placeholder = endpointCheck.ok
    ? endpointCheck.endpoint
    : "https://your-trusted-endpoint.example/v3/scan";
  hostedPreview.textContent = describeHostedRequest(placeholder, payload);

  if (!hostedEndpoint.value.trim()) {
    hostedValidation.textContent = "No endpoint configured. Local checks still work.";
  } else if (endpointCheck.ok) {
    hostedValidation.textContent = `Ready to send to ${endpointCheck.endpoint}`;
  } else {
    hostedValidation.textContent = endpointCheck.reason;
  }

  const empty = payload.text.length === 0;
  const busy = Boolean(hostedController);
  hostedSend.disabled =
    busy || !state.enabled || !endpointCheck.ok || !hostedConsent.checked || empty;
  hostedCancel.disabled = !busy;
  if (!busy) {
    if (truncated) {
      hostedStatus.textContent = `Only the first ${MAX_SELECTION_CHARS} characters would be sent.`;
    } else if (!empty && state.enabled) {
      hostedStatus.textContent = `Review the ${payload.text.length}-character body before sending.`;
    } else if (!state.enabled) {
      hostedStatus.textContent = "Protection is off. Turn it on to send anything.";
    } else {
      hostedStatus.textContent = "Paste or select some text first.";
    }
  }
}

function showHostedResult(raw) {
  const formatted = formatHostedResponse(raw);
  hostedResult.hidden = false;
  hostedSummary.textContent = formatted.summary;

  clearHostedFindings();
  for (const finding of formatted.findings) {
    hostedFindings.appendChild(renderFinding(finding));
  }

  const parts = [];
  if (formatted.model) {
    parts.push(`SMS model: ${formatted.model.flagged ? "flagged" : "not flagged"}.`);
  }
  if (formatted.uncertainty) {
    parts.push(formatted.uncertainty);
  }
  if (formatted.actions.length) {
    parts.push(`Next: ${formatted.actions.slice(0, 3).join(" ")}`);
  }
  hostedActions.textContent = parts.join(" ");
  hostedResult.scrollIntoView({ block: "nearest" });
}

async function applyHash() {
  if (!location.hash.startsWith("#check=")) return;
  const token = location.hash.slice(7);
  history.replaceState(null, "", location.pathname);
  const item = await sendRuntimeMessage({type: "CG_TAKE_MENU", token});
  if (!item.ok || !state.enabled || state.paused) {
    selectionStatus.textContent = "Check unavailable. Re-select the text or link and try again.";
    return;
  }
  if (item.kind === "selection") {
    const selected = item.value;
    if (!selected.trim()) return;
    messageText.value = selected.slice(0, MAX_SELECTION_CHARS);
    selectionBanner.hidden = false;
    const analysis = analyseText(messageText.value, { channel: channelSelect.value });
    render("Selected text check", "Local rules only", analysis, TEXT_NOTE, "selection");
    updateHostedPreview();
    return;
  }
  if (item.kind === "link") {
    const link = item.value;
    if (!link.trim()) {
      selectionStatus.textContent = "Cannot check an empty address or one over 4,096 characters.";
      return;
    }
    linkBanner.hidden = false;
    urlShown.hidden = false;
    urlShown.textContent = analyseUrl(link).displayHost || "Unrecognised address";
    render("Link address check", "Structure only", analyseUrl(link), URL_NOTE, "url");
    return;
  }
}

/* ------------------------------------------------------------------ */
/* Optional link protection                                            */
/* ------------------------------------------------------------------ */

async function getActiveTab() {
  if (!globalThis.chrome || !chrome.tabs || typeof chrome.tabs.query !== "function") {
    return null;
  }
  return new Promise((resolve) => {
    try {
      chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        if (chrome.runtime.lastError) {
          resolve(null);
          return;
        }
        resolve(tabs && tabs[0] ? tabs[0] : null);
      });
    } catch {
      resolve(null);
    }
  });
}

function originOfAddress(address) {
  if (typeof address !== "string" || !address) return "";
  try {
    const url = new URL(address);
    if (url.protocol !== "https:" && url.protocol !== "http:") return "";
    return url.origin;
  } catch {
    return "";
  }
}

function isSupportedSite(origin) {
  return (protectionInfo.supportedSites || []).some((site) => site.origin === origin);
}

async function refreshProtectionInfo() {
  const response = await sendRuntimeMessage({ type: "CG_GET_STATUS" });
  if (response && response.ok) {
    protectionInfo = {
      sessionTabs: response.sessionTabs || {},
      supportedSites: response.supportedSites || [],
    };
  }
  updateProtectionButtons();
  updateAdapterNote();
}

function tabProtected() {
  if (!currentTab || typeof currentTab.id !== "number") return false;
  return protectionInfo.sessionTabs[String(currentTab.id)]?.origin === currentOrigin;
}

function siteProtected() {
  return Boolean(currentOrigin) && state.siteOrigins.includes(currentOrigin);
}

let statusEpoch = 0;
async function confirmGuard(epoch, site) {
  try {
    const granted = await chrome.permissions.contains({origins:[`${currentOrigin}/*`]});
    const reply = granted && await chrome.tabs.sendMessage(currentTab.id,
      {type:"CG_GUARD_STATUS"}, {frameId:0});
    if (epoch !== statusEpoch) return;
    if (reply?.active && reply.origin === currentOrigin) {
      setProtectionState(
        site && reply.site ? "On - site warnings active" : "On - tab warnings active",
        site && reply.site ? "site" : "tab",
      );
    } else if (granted) {
      setProtectionState("Manual checks only - reload page", "reload");
    } else {
      setProtectionState("Permission required", "permission");
    }
  } catch {
    if (epoch === statusEpoch) {
      setProtectionState("Manual checks only - reload page", "reload");
    }
  }
}

function updateProtectionButtons() {
  const epoch = ++statusEpoch;
  const checkable = Boolean(currentTab && currentOrigin);
  const allowed = state.enabled && !state.paused;
  const protectedTab = tabProtected();
  const protectedSite = siteProtected();
  if (allowed) {
    setProtectionState("On - manual checks only", "on");
    if (checkable && (protectedSite || protectedTab)) confirmGuard(epoch, protectedSite);
  }

  enableTabProtection.disabled = !checkable || !allowed || protectedTab || protectedSite;
  disableTabProtection.hidden = !protectedTab && !protectedSite;
  disableTabProtection.disabled = !protectedTab && !protectedSite;
  disableTabProtection.textContent = protectedSite
    ? "Stop protecting this site"
    : "Stop protecting this tab";

  enableSiteProtection.hidden = protectedSite || !isSupportedSite(currentOrigin);
  enableSiteProtection.disabled = !checkable || !allowed || !isSupportedSite(currentOrigin);
  disableSiteProtection.hidden = !protectedSite;
  disableSiteProtection.disabled = !protectedSite;

  if (protectedSite) disableTabProtection.hidden = true;
  else if (protectedTab) {
    disableTabProtection.hidden = false;
    disableTabProtection.disabled = false;
  }
}

function updateAdapterNote() {
  if (!currentOrigin) {
    adapterNote.hidden = true;
    return;
  }
  const site = (protectionInfo.supportedSites || []).find(
    (item) => item.origin === currentOrigin,
  );
  if (!site) {
    adapterNote.hidden = true;
    return;
  }
  adapterNote.hidden = false;
  adapterNote.textContent = `${site.label} adapter: ${site.adapter}. Selected-text checks never read the rest of the page.`;
}

function updateTabSummary() {
  if (!currentTab) {
    tabSite.textContent =
      "This browser context cannot read the active tab address (browser and store pages are protected).";
    return;
  }
  if (!currentOrigin) {
    tabSite.textContent =
      "The current page does not expose a checkable web address (browser and store pages are protected).";
    return;
  }
  const bits = [`Current site: ${currentHost}`];
  if (tabProtected()) bits.push("tab permission requested for this session");
  if (siteProtected()) bits.push("this site is approved");
  tabSite.textContent = bits.join(" - ");
}

function renderSiteList() {
  clearChildren(siteList);
  const origins = state.siteOrigins;
  siteEmpty.hidden = origins.length > 0;
  for (const origin of origins) {
    const item = document.createElement("li");
    const label = document.createElement("span");
    let host = origin;
    try {
      host = new URL(origin).hostname;
    } catch {
      /* keep origin */
    }
    label.textContent = host;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "ghost small";
    remove.textContent = "Remove";
    remove.addEventListener("click", () => removeSite(origin));
    item.appendChild(label);
    item.appendChild(remove);
    siteList.appendChild(item);
  }
}

async function removeSite(origin) {
  const nextOrigins = state.siteOrigins.filter((item) => item !== origin);
  await saveState({ ...state, siteOrigins: nextOrigins });
  try {
    if (chrome.permissions && chrome.permissions.remove) {
      await chrome.permissions.remove({ origins: [`${origin}/*`] });
    }
  } catch {
    /* permission may already be revoked */
  }
  if (currentOrigin === origin) {
    await sendRuntimeMessage({ type: "CG_DISABLE_TAB_PROTECTION", tabId: currentTab.id });
  }
  protectionStatus.textContent = `Stopped protecting ${origin}. Its site access was removed.`;
  updateTabSummary();
}

async function enableCurrentTabProtection() {
  if (!state.enabled || state.paused) {
    protectionStatus.textContent = "Resume protection first.";
    return;
  }
  if (!currentTab || !currentOrigin) {
    protectionStatus.textContent = "This page has no checkable web address.";
    return;
  }
  const pattern = `${currentOrigin}/*`;
  protectionStatus.textContent = "Waiting for your permission for this site...";
  let granted = false;
  try {
    granted = await chrome.permissions.request({ origins: [pattern] });
  } catch {
    granted = false;
  }
  if (!granted) {
    protectionStatus.textContent =
      "Site access was not granted, so link protection was not enabled.";
    return;
  }
  const resultMessage = await sendRuntimeMessage({
    type: "CG_ENABLE_TAB_PROTECTION",
    tabId: currentTab.id,
    origin: currentOrigin,
  });
  if (resultMessage && resultMessage.ok) {
    protectionStatus.textContent =
      "Tab access granted. Check Protection Status above. Closing this tab or pausing ends the session.";
    await refreshProtectionInfo();
  } else {
    protectionStatus.textContent =
      (resultMessage && resultMessage.reason) ||
      "The browser did not allow link protection on this page.";
    if (!siteProtected()) {
      try {
        await chrome.permissions.remove({ origins: [pattern] });
      } catch {
        /* ignore */
      }
    }
  }
  updateTabSummary();
}

async function disableCurrentTabProtection() {
  if (!currentTab) return;
  const wasSite = siteProtected();
  if (wasSite) {
    await removeSite(currentOrigin);
    return;
  }
  const resultMessage = await sendRuntimeMessage({
    type: "CG_DISABLE_TAB_PROTECTION",
    tabId: currentTab.id,
  });
  if (resultMessage && resultMessage.ok) {
    protectionStatus.textContent = "Link protection is off for this tab.";
  } else {
    protectionStatus.textContent = "Could not change protection for this tab.";
  }
  await refreshProtectionInfo();
  updateTabSummary();
}

async function enableCurrentSiteProtection() {
  if (!isSupportedSite(currentOrigin)) return;
  if (!state.enabled || state.paused) {
    protectionStatus.textContent = "Resume protection first.";
    return;
  }
  if (!currentTab || !currentOrigin) {
    protectionStatus.textContent = "This page has no checkable web address.";
    return;
  }
  const pattern = `${currentOrigin}/*`;
  protectionStatus.textContent = "Waiting for your permission for this site...";
  let granted = false;
  try {
    granted = await chrome.permissions.request({ origins: [pattern] });
  } catch {
    granted = false;
  }
  if (!granted) {
    protectionStatus.textContent =
      "Site access was not granted, so this site was not approved.";
    return;
  }
  const nextOrigins = state.siteOrigins.includes(currentOrigin)
    ? state.siteOrigins
    : [...state.siteOrigins, currentOrigin].slice(0, 20);
  await saveState({ ...state, siteOrigins: nextOrigins });
  protectionStatus.textContent = `Approved ${currentHost}. Link checks run on this site while protection is on. You can remove it here or in browser settings.`;
  if (currentTab && !tabProtected()) {
    const activation = await sendRuntimeMessage({
      type: "CG_ENABLE_TAB_PROTECTION",
      tabId: currentTab.id,
      origin: currentOrigin,
    });
    if (!activation.ok) protectionStatus.textContent = "Site approved, but this tab could not be protected. Reload the site.";
  }
  await refreshProtectionInfo();
  updateTabSummary();
}

/* ------------------------------------------------------------------ */
/* Ask CG                                                              */
/* ------------------------------------------------------------------ */

function openAssistantFallback() {
  if (!globalThis.chrome || !chrome.windows || typeof chrome.windows.create !== "function") {
    assistantStatus.textContent = "Ask CG is unavailable in this browser context.";
    return;
  }
  chrome.windows.create(
    {
      url: chrome.runtime.getURL("assistant.html"),
      type: "popup",
      width: 420,
      height: 680,
    },
    () => {
      if (chrome.runtime.lastError) {
        assistantStatus.textContent = "Could not open Ask CG. Try again from the toolbar.";
        return;
      }
      assistantStatus.textContent =
        "Ask CG opened in a separate window (side panel is not available in this browser).";
    },
  );
}

openAssistant.addEventListener("click", () => {
  if (chrome && chrome.sidePanel && typeof chrome.sidePanel.open === "function") {
    try {
      chrome.windows.getCurrent((win) => {
        if (chrome.runtime.lastError || !win || win.id === undefined) {
          openAssistantFallback();
          return;
        }
        chrome.sidePanel
          .open({ windowId: win.id })
          .then(() => {
            assistantStatus.textContent = "Ask CG opened in the browser side panel.";
          })
          .catch(() => {
            openAssistantFallback();
          });
      });
      return;
    } catch {
      /* fall through to popup window */
    }
  }
  openAssistantFallback();
});

/* ------------------------------------------------------------------ */
/* Events                                                              */
/* ------------------------------------------------------------------ */

checkMessage.addEventListener("click", () => {
  if (!state.enabled) return;
  selectionStatus.textContent = "";
  urlShown.hidden = true;
  const value = messageText.value.trim();
  if (/^https?:\/\/\S+$/i.test(value)) {
    render("Link address check", "Structure only", analyseUrl(value), URL_NOTE, "url");
    return;
  }
  const channel = channelSelect.value;
  const analysis = analyseText(messageText.value, { channel });
  if (!analysis.valid) {
    result.hidden = true;
    hostedResult.hidden = true;
    selectionStatus.textContent = "Paste a message or link first.";
    return;
  }
  render("Message check", "Rule-based only", analysis, TEXT_NOTE);
  updateHostedPreview();
});

function invalidateHosted() {
  hostedController?.abort();
  hostedConsent.checked = false;
  hostedResult.hidden = true;
  updateHostedPreview();
}
channelSelect.addEventListener("change", invalidateHosted);

checkSelection.addEventListener("click", async () => {
  if (!state.enabled) return;
  selectionStatus.textContent = "Checking selection…";
  result.hidden = true;
  urlShown.hidden = true;
  try {
    const tab = await getActiveTab();
    if (!originOfAddress(tab?.url)) throw new Error();
    const [response] = await chrome.scripting.executeScript({
      target: {tabId:tab.id},
      func: () => {
        const selected = window.getSelection();
        if (!selected || selected.isCollapsed ||
            document.activeElement?.matches("input, textarea, [contenteditable]")) return "";
        return selected.toString().slice(0, 4000).trim();
      },
    });
    if (!state.enabled) return;
    if (!response?.result) {
      selectionStatus.textContent = "Select visible message text first, or paste it below.";
      return;
    }
    selectionStatus.textContent = "Selected text · local check only";
    invalidateHosted();
    render("Selected text", "Local rules", analyseText(response.result, {channel:"other"}), TEXT_NOTE, "selection");
  } catch {
    selectionStatus.textContent = "Selection unavailable here. Paste text below instead.";
  }
});

checkUrl.addEventListener("click", () => {
  if (!state.enabled) return;
  selectionStatus.textContent = "";
  if (!globalThis.chrome || !chrome.tabs || typeof chrome.tabs.query !== "function") {
    result.hidden = false;
    resultKind.textContent = "URL structure check";
    resultBadge.textContent = "Unavailable";
    resultSummary.textContent =
      "This browser context cannot read the active tab address.";
    resultNote.textContent = "Open the extension from the toolbar and try again.";
    resultAction.hidden = true;
    resultLimitations.textContent = "";
    clearFindings();
    emptyFindings.hidden = true;
    return;
  }

  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const tab = tabs && tabs[0];
    const address = tab && typeof tab.url === "string" ? tab.url : "";
    if (!originOfAddress(address) || address.length > 4096) {
      result.hidden = false;
      resultKind.textContent = "URL structure check";
      resultBadge.textContent = "No address";
      resultSummary.textContent =
        "Use a regular web page with a readable address up to 4,096 characters.";
      resultNote.textContent =
        "Paste a web address into a message above to check it instead.";
      resultAction.hidden = true;
      resultLimitations.textContent = "";
      clearFindings();
      emptyFindings.hidden = true;
      urlShown.hidden = true;
      return;
    }

    urlShown.hidden = false;
    urlShown.textContent = new URL(address).hostname;
    render("URL structure check", "Structure only", analyseUrl(address), URL_NOTE, "page");
  });
});

hostedEndpoint.addEventListener("input", invalidateHosted);
hostedConsent.addEventListener("change", updateHostedPreview);

hostedSend.addEventListener("click", async () => {
  if (!state.enabled) {
    hostedStatus.textContent = "Protection is off. Turn it on first.";
    return;
  }
  const endpointCheck = validateHostedEndpoint(hostedEndpoint.value);
  if (!endpointCheck.ok) {
    hostedStatus.textContent = endpointCheck.reason;
    return;
  }
  const { payload } = currentHostedPayload();
  if (!payload.text) {
    hostedStatus.textContent = "There is nothing to send. Paste or select text first.";
    return;
  }
  if (!hostedConsent.checked) {
    hostedStatus.textContent = "Tick the consent box after reviewing the exact request body.";
    return;
  }

  hostedController = new AbortController();
  updateHostedPreview();
  hostedStatus.textContent = "Requesting permission for this endpoint...";
  const permission = await requestHostPermission(endpointCheck.endpoint);
  if (!permission.ok) {
    hostedStatus.textContent =
      permission.reason ||
      "Access to this endpoint was not granted, so nothing was sent.";
    finishHosted();
    return;
  }

  hostedStatus.textContent = "Sending the reviewed text...";
  try {
    const response = await sendHosted(endpointCheck.endpoint, payload, {
      signal: hostedController.signal,
    });
    showHostedResult(response);
    hostedStatus.textContent = "Response received. The extension keeps no stored copy.";
  } catch (error) {
    const aborted =
      (error && error.name === "AbortError") ||
      (hostedController && hostedController.signal.aborted);
    hostedStatus.textContent = aborted
      ? "The request was cancelled or timed out. Nothing was retried automatically."
      : `Hosted check failed: ${error && error.message ? error.message : "unknown error"}`;
  } finally {
    finishHosted();
  }
});

function finishHosted() {
  const status = hostedStatus.textContent;
  hostedController = null;
  hostedConsent.checked = false;
  updateHostedPreview();
  hostedStatus.textContent = status;
}
hostedCancel.addEventListener("click", () => {
  if (hostedController) {
    hostedController.abort();
    hostedStatus.textContent = "Cancelling the request...";
  }
});

pauseProtection.addEventListener("click", () => {
  if (!state.enabled) return;
  saveState({ ...state, paused: !state.paused });
});

toggleProtection.addEventListener("click", () => {
  invalidateHosted();
  saveState({ ...state, enabled: !state.enabled, paused: false });
});

enableTabProtection.addEventListener("click", enableCurrentTabProtection);
disableTabProtection.addEventListener("click", disableCurrentTabProtection);
enableSiteProtection.addEventListener("click", enableCurrentSiteProtection);
disableSiteProtection.addEventListener("click", () => removeSite(currentOrigin));

openSettings.addEventListener("click", () => {
  if (!globalThis.chrome || !chrome.tabs || typeof chrome.tabs.create !== "function") {
    protectionStatus.textContent =
      "Open your browser's extension settings page to review site access.";
    return;
  }
  if (chrome.runtime.getURL("").startsWith("moz-extension:")) {
    protectionStatus.textContent = "Open about:addons and choose Permissions for CG Shield.";
  } else chrome.tabs.create({ url: `chrome://extensions/?id=${chrome.runtime.id}` });
});

clearAll.addEventListener("click", () => {
  selectionStatus.textContent = "";
  invalidateHosted();
  messageText.value = "";
  urlShown.hidden = true;
  urlShown.textContent = "";
  result.hidden = true;
  hostedResult.hidden = true;
  hostedStatus.textContent = "";
  clearFindings();
  clearHostedFindings();
  emptyFindings.hidden = true;
  selectionBanner.hidden = true;
  linkBanner.hidden = true;
  updateHostedPreview();
  messageText.focus();
});

messageText.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    checkMessage.click();
  }
});

messageText.addEventListener("input", invalidateHosted);
window.addEventListener("pagehide", () => hostedController?.abort());

clearActivity.addEventListener("click", async () => {
  const response = await sendRuntimeMessage({ type: "CG_CLEAR_ACTIVITY" });
  if (response?.ok) renderActivity(response.activity);
  else lastResult.textContent = "Could not clear activity. Try again.";
});

if (globalThis.chrome && chrome.storage && chrome.storage.onChanged) {
  chrome.storage.onChanged.addListener((changes, areaName) => {
    if (areaName !== "local") return;
    if (changes.activity) {
      const value = changes.activity.newValue;
      renderActivity(value || null);
    }
    if (changes.enabled || changes.paused || changes.siteOrigins) {
      loadState().then((loaded) => {
        state = loaded;
        applyState();
        renderSiteList();
        updateTabSummary();
      });
    }
  });
}

async function start() {
  state = await loadState();
  if (hasRuntime()) {
    for (const origin of [...state.siteOrigins]) {
      if (!await chrome.permissions.contains({ origins: [`${origin}/*`] })) {
        state.siteOrigins = state.siteOrigins.filter(item => item !== origin);
        await saveState(state);
      }
    }
  }
  currentTab = await getActiveTab();
  currentOrigin = originOfAddress(currentTab && currentTab.url);
  try {
    currentHost = currentOrigin ? new URL(currentOrigin).hostname : "";
  } catch {
    currentHost = "";
  }
  await refreshProtectionInfo();
  applyState();
  renderSiteList();
  updateTabSummary();
  updateAdapterNote();
  applyHash();
  updateHostedPreview();
  refreshActivity();
}

chrome.permissions?.onRemoved?.addListener(refreshProtectionInfo);
start();
