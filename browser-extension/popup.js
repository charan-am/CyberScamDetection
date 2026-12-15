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
const checkMessage = document.getElementById("check-message");
const clearAll = document.getElementById("clear-all");
const checkUrl = document.getElementById("check-url");
const urlShown = document.getElementById("url-shown");
const selectionBanner = document.getElementById("selection-banner");

const protectionState = document.getElementById("protection-state");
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

const hostedEndpoint = document.getElementById("hosted-endpoint");
const hostedValidation = document.getElementById("hosted-validation");
const hostedPreview = document.getElementById("hosted-preview");
const hostedConsent = document.getElementById("hosted-consent");
const hostedSend = document.getElementById("hosted-send");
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
const STATE_DEFAULTS = { enabled: true, paused: false };
const STATE_KEY = "cg-shield-state";

let state = { ...STATE_DEFAULTS };

function hasExtensionStorage() {
  return Boolean(
    globalThis.chrome && chrome.storage && chrome.storage.local
  );
}

async function loadState() {
  if (hasExtensionStorage()) {
    try {
      const stored = await chrome.storage.local.get(STATE_DEFAULTS);
      return { ...STATE_DEFAULTS, ...stored };
    } catch {
      return { ...STATE_DEFAULTS };
    }
  }
  try {
    const raw = localStorage.getItem(STATE_KEY);
    return raw ? { ...STATE_DEFAULTS, ...JSON.parse(raw) } : { ...STATE_DEFAULTS };
  } catch {
    return { ...STATE_DEFAULTS };
  }
}

async function saveState(next) {
  state = { ...STATE_DEFAULTS, ...next };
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
}

function applyState() {
  protectionState.textContent = !state.enabled
    ? "Protection is off"
    : state.paused
      ? "Protection is paused"
      : "Protection is on";
  pauseProtection.textContent = state.paused ? "Resume" : "Pause";
  pauseProtection.disabled = !state.enabled;
  toggleProtection.textContent = state.enabled ? "Turn off" : "Turn on";
  disabledBanner.hidden = state.enabled;
  checkMessage.disabled = !state.enabled;
  checkUrl.disabled = !state.enabled;
  messageText.disabled = !state.enabled;
  if (!state.enabled) {
    result.hidden = true;
    hostedResult.hidden = true;
    hostedStatus.textContent = "Protection is off. Turn it on to send anything.";
  }
  updateHostedPreview();
}

function clearFindings() {
  while (findingList.firstChild) {
    findingList.removeChild(findingList.firstChild);
  }
}

function clearHostedFindings() {
  while (hostedFindings.firstChild) {
    hostedFindings.removeChild(hostedFindings.firstChild);
  }
}

function renderFinding(finding) {
  const item = document.createElement("li");
  item.className = finding.severity || "info";

  const label = document.createElement("span");
  label.className = "finding-label";
  label.textContent = finding.label;
  item.appendChild(label);

  const detail = document.createElement("span");
  detail.className = "finding-detail";
  detail.textContent = finding.detail;
  item.appendChild(detail);

  if (finding.evidence) {
    const evidence = document.createElement("span");
    evidence.className = "finding-evidence";
    evidence.textContent = Array.isArray(finding.evidence)
      ? finding.evidence.join(" · ")
      : finding.evidence;
    item.appendChild(evidence);
  }

  return item;
}

function nextStep(analysis, kind) {
  const high = analysis.findings.some((item) => item.severity === "high");
  const medium = analysis.findings.some((item) => item.severity === "medium");
  if (kind === "url") {
    if (high || medium) {
      return "Do not sign in or pay from this link. Open the official app or type the address you already trust.";
    }
    return "No structural warning matched. Still open the official app or type the known address yourself before signing in.";
  }
  if (high) {
    return "Do not pay, call back or share an OTP, PIN, CVV or password. Verify the sender using a contact detail you already trust.";
  }
  if (medium) {
    return "Pause and verify the sender independently before replying or paying.";
  }
  return "No known pattern matched, but verify the sender before acting. Never share an OTP, PIN, CVV or password.";
}

function render(kindLabel, badge, analysis, note, kind) {
  if (!state.enabled) {
    return;
  }
  result.hidden = false;
  resultKind.textContent = kindLabel;
  resultBadge.textContent = badge;
  resultSummary.textContent = analysis.summary;
  resultNote.textContent = note;
  resultAction.hidden = false;
  resultActionText.textContent = nextStep(analysis, kind);

  clearFindings();
  for (const finding of analysis.findings) {
    findingList.appendChild(renderFinding(finding));
  }

  const empty = analysis.findings.length === 0;
  emptyFindings.hidden = !empty;
  result.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function hostedKindFor(text) {
  return /^https?:\/\/\S+$/i.test(text.trim()) ? "url" : "whatsapp";
}

function currentHostedPayload() {
  return buildHostedPayload(hostedKindFor(messageText.value), messageText.value.trim());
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
  hostedSend.disabled =
    !state.enabled || !endpointCheck.ok || !hostedConsent.checked || empty;
  if (truncated) {
    hostedStatus.textContent = `Only the first ${MAX_SELECTION_CHARS} characters would be sent.`;
  } else if (!empty && state.enabled) {
    hostedStatus.textContent = `Review the ${payload.characters}-character body before sending.`;
  } else if (!state.enabled) {
    hostedStatus.textContent = "Protection is off. Turn it on to send anything.";
  } else {
    hostedStatus.textContent = "Paste or select some text first.";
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
  hostedResult.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function applySelectionHash() {
  const prefix = "#selection=";
  if (!location.hash.startsWith(prefix)) {
    return;
  }
  let selected = "";
  try {
    selected = decodeURIComponent(location.hash.slice(prefix.length));
  } catch {
    selected = "";
  }
  history.replaceState(null, "", location.pathname);
  if (!selected.trim()) {
    return;
  }
  messageText.value = selected.slice(0, MAX_SELECTION_CHARS);
  selectionBanner.hidden = false;
  const analysis = analyseText(messageText.value);
  render("Selected text check", "Local rules only", analysis, TEXT_NOTE, "text");
  updateHostedPreview();
}

checkMessage.addEventListener("click", () => {
  if (!state.enabled) {
    return;
  }
  const analysis = analyseText(messageText.value);
  if (!analysis.valid) {
    result.hidden = false;
    resultKind.textContent = "Message check";
    resultBadge.textContent = "Nothing scanned";
    resultSummary.textContent = "Paste a message first.";
    resultNote.textContent = "Nothing was sent anywhere.";
    resultAction.hidden = true;
    clearFindings();
    emptyFindings.hidden = true;
    return;
  }
  render("Message check", "Rule-based only", analysis, TEXT_NOTE, "text");
});

checkUrl.addEventListener("click", () => {
  if (!state.enabled) {
    return;
  }
  if (!globalThis.chrome || !chrome.tabs || typeof chrome.tabs.query !== "function") {
    result.hidden = false;
    resultKind.textContent = "URL structure check";
    resultBadge.textContent = "Unavailable";
    resultSummary.textContent = "This browser context cannot read the active tab address.";
    resultNote.textContent = "Open the extension from the toolbar and try again.";
    resultAction.hidden = true;
    clearFindings();
    emptyFindings.hidden = true;
    return;
  }

  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const tab = tabs && tabs[0];
    const address = tab && typeof tab.url === "string" ? tab.url : "";
    if (!address) {
      result.hidden = false;
      resultKind.textContent = "URL structure check";
      resultBadge.textContent = "No address";
      resultSummary.textContent =
        "This page does not expose an address (browser and settings pages are protected).";
      resultNote.textContent = "Paste a web address into a message above to check it instead.";
      resultAction.hidden = true;
      clearFindings();
      emptyFindings.hidden = true;
      urlShown.hidden = true;
      return;
    }

    urlShown.hidden = false;
    urlShown.textContent = address;
    render(
      "URL structure check",
      "Structure only",
      analyseUrl(address),
      URL_NOTE,
      "url"
    );
  });
});

hostedEndpoint.addEventListener("input", updateHostedPreview);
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

  hostedSend.disabled = true;
  hostedStatus.textContent = "Requesting permission for this endpoint...";
  const permission = await requestHostPermission(endpointCheck.endpoint);
  if (!permission.ok) {
    hostedStatus.textContent =
      permission.reason || "Access to this endpoint was not granted, so nothing was sent.";
    updateHostedPreview();
    return;
  }

  hostedStatus.textContent = "Sending the reviewed text...";
  try {
    const response = await sendHosted(endpointCheck.endpoint, payload);
    showHostedResult(response);
    hostedStatus.textContent = "Response received. The extension keeps no stored copy.";
    hostedSend.disabled = false;
  } catch (error) {
    hostedStatus.textContent =
      error && error.name === "AbortError"
        ? "The request timed out. Nothing was retried automatically."
        : `Hosted check failed: ${error && error.message ? error.message : "unknown error"}`;
    hostedSend.disabled = false;
  }
});

pauseProtection.addEventListener("click", () => {
  if (!state.enabled) {
    return;
  }
  saveState({ ...state, paused: !state.paused });
});

toggleProtection.addEventListener("click", () => {
  saveState({ ...state, enabled: !state.enabled, paused: false });
});

clearAll.addEventListener("click", () => {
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
  updateHostedPreview();
  messageText.focus();
});

messageText.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    checkMessage.click();
  }
});

messageText.addEventListener("input", updateHostedPreview);

async function start() {
  state = await loadState();
  applyState();
  applySelectionHash();
  updateHostedPreview();
}

start();
