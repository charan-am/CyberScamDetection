import { analyseText, analyseUrl } from "./analyzer.mjs";

const messageText = document.getElementById("message-text");
const checkMessage = document.getElementById("check-message");
const clearAll = document.getElementById("clear-all");
const checkUrl = document.getElementById("check-url");
const urlShown = document.getElementById("url-shown");

const result = document.getElementById("result");
const resultKind = document.getElementById("result-kind");
const resultBadge = document.getElementById("result-badge");
const resultSummary = document.getElementById("result-summary");
const resultNote = document.getElementById("result-note");
const findingList = document.getElementById("finding-list");
const emptyFindings = document.getElementById("empty-findings");

const URL_NOTE =
  "Structural analysis only — reputation not checked. HTTPS alone is not treated as trust, and the address was not opened.";
const TEXT_NOTE =
  "Rule-based findings only. The English SMS model is not used here, so no fraud probability is shown.";

function clearFindings() {
  while (findingList.firstChild) {
    findingList.removeChild(findingList.firstChild);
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
    evidence.textContent = finding.evidence;
    item.appendChild(evidence);
  }

  return item;
}

function render(kindLabel, badge, analysis, note) {
  result.hidden = false;
  resultKind.textContent = kindLabel;
  resultBadge.textContent = badge;
  resultSummary.textContent = analysis.summary;
  resultNote.textContent = note;

  clearFindings();
  for (const finding of analysis.findings) {
    findingList.appendChild(renderFinding(finding));
  }

  const empty = analysis.findings.length === 0;
  emptyFindings.hidden = !empty;
  result.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

checkMessage.addEventListener("click", () => {
  const analysis = analyseText(messageText.value);
  if (!analysis.valid) {
    result.hidden = false;
    resultKind.textContent = "Message check";
    resultBadge.textContent = "Nothing scanned";
    resultSummary.textContent = "Paste a message first.";
    resultNote.textContent = "Nothing was sent anywhere.";
    clearFindings();
    emptyFindings.hidden = true;
    return;
  }
  render("Message check", "Rule-based only", analysis, TEXT_NOTE);
});

checkUrl.addEventListener("click", () => {
  if (!globalThis.chrome || !chrome.tabs || typeof chrome.tabs.query !== "function") {
    result.hidden = false;
    resultKind.textContent = "URL structure check";
    resultBadge.textContent = "Unavailable";
    resultSummary.textContent = "This browser context cannot read the active tab address.";
    resultNote.textContent = "Open the extension from the toolbar and try again.";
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
      clearFindings();
      emptyFindings.hidden = true;
      urlShown.hidden = true;
      return;
    }

    urlShown.hidden = false;
    urlShown.textContent = address;
    render("URL structure check", "Structure only", analyseUrl(address), URL_NOTE);
  });
});

clearAll.addEventListener("click", () => {
  messageText.value = "";
  urlShown.hidden = true;
  urlShown.textContent = "";
  result.hidden = true;
  clearFindings();
  emptyFindings.hidden = true;
  messageText.focus();
});

messageText.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    checkMessage.click();
  }
});
