import {
  MAX_QUESTION_CHARS,
  QUICK_PROMPTS,
  buildAssistantPayload,
  createConversation,
  extractUrlCandidate,
  formatHostedAssistantResponse,
  resolveActionHref,
} from "./assistant-kb.mjs";
import { analyseText, analyseUrl } from "./analyzer.mjs";
import {
  requestHostPermission,
  sendHosted,
  validateHostedEndpoint,
} from "./hosted.mjs";

const messagesEl = document.getElementById("messages");
const statusEl = document.getElementById("assistant-status");
const inputEl = document.getElementById("assistant-question");
const askBtn = document.getElementById("assistant-ask");
const clearBtn = document.getElementById("assistant-clear");
const minimiseBtn = document.getElementById("assistant-minimise");
const closeBtn = document.getElementById("assistant-close");
const quickEl = document.getElementById("quick-prompts");

// One scroll owner for prompts, optional settings and the entire transcript.
// Keep the composer outside it so long answers never push typing off-screen.
const conversationArea = document.createElement("div");
conversationArea.className = "conversation-area";
conversationArea.tabIndex = 0;
conversationArea.setAttribute("aria-label", "Conversation and optional settings");
const mainEl = document.querySelector(".assistant-main");
mainEl.prepend(conversationArea);
conversationArea.append(quickEl, document.getElementById("assistant-hosted"), messagesEl);
document.getElementById("assistant-hosted").append(document.querySelector(".assistant-footer"));
document.querySelector(".header-actions").prepend(clearBtn);
clearBtn.textContent = "New Chat";
askBtn.textContent = "Send";
document.querySelector(".header-text p").textContent = "Local · build 2026-12-18.3";

function scrollToNewest() {
  conversationArea.scrollTop = conversationArea.scrollHeight;
  requestAnimationFrame(() => {
    conversationArea.scrollTop = conversationArea.scrollHeight;
  });
}

const hostedEndpoint = document.getElementById("assistant-hosted-endpoint");
const hostedPreview = document.getElementById("assistant-hosted-preview");
const hostedConsent = document.getElementById("assistant-hosted-consent");
const hostedSend = document.getElementById("assistant-hosted-send");
const hostedCancel = document.getElementById("assistant-hosted-cancel");
const hostedStatus = document.getElementById("assistant-hosted-status");
const hostedValidation = document.getElementById("assistant-hosted-validation");
const hostedUseProject = document.getElementById("assistant-hosted-project");

const PROJECT_ASSISTANT_ENDPOINT = "https://cg-shield.vercel.app/api/v3/assistant";

const conversation = createConversation();
let hostedController = null;
let speaking = false;
let activeReadButton = null;

function setStatus(text) {
  statusEl.textContent = text;
  scrollToNewest();
}

function clearChildren(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

function isSafeLink(url) {
  if (typeof url !== "string") return false;
  if (url.startsWith("https://")) return true;
  return /^tel:\+?[0-9-]{3,20}$/.test(url);
}

function renderSources(sources) {
  const wrap = document.createElement("div");
  wrap.className = "sources";
  const seen = new Set();
  for (const source of sources || []) {
    if (!source || typeof source.url !== "string" || !isSafeLink(source.url)) continue;
    if (seen.has(source.url)) continue;
    seen.add(source.url);
    const link = document.createElement("a");
    link.href = source.url;
    link.textContent = source.name || source.url;
    if (source.note) link.title = source.note;
    if (!source.url.startsWith("tel:")) {
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
    wrap.appendChild(link);
  }
  return wrap.children.length ? wrap : null;
}

function renderActions(actions) {
  const wrap = document.createElement("div");
  wrap.className = "actions";
  const seen = new Set();
  for (const action of Array.isArray(actions) ? actions : []) {
    if (!action || typeof action.label !== "string") continue;
    const href = resolveActionHref(action);
    if (!href) continue;
    const key = `${action.label}|${href}`;
    if (seen.has(key)) continue;
    seen.add(key);
    const link = document.createElement("a");
    link.href = href;
    link.textContent = action.label.slice(0, 80);
    if (!href.startsWith("tel:")) {
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    }
    wrap.appendChild(link);
  }
  return wrap.children.length ? wrap : null;
}

function removeOldFollowups() {
  for (const node of [...messagesEl.querySelectorAll(".followups")]) {
    node.remove();
  }
}

function speakText(text) {
  return typeof text === "string" ? text.slice(0, 3000) : "";
}

function resetReadButton() {
  if (activeReadButton) activeReadButton.textContent = "Read aloud";
  activeReadButton = null;
}

function stopSpeech() {
  if (globalThis.speechSynthesis) {
    try {
      globalThis.speechSynthesis.cancel();
    } catch {
      /* ignore */
    }
  }
  speaking = false;
  resetReadButton();
}

function readAloud(button, reply) {
  const speech = globalThis.speechSynthesis;
  if (!speech || typeof globalThis.SpeechSynthesisUtterance !== "function") {
    button.disabled = true;
    button.textContent = "Read aloud not supported";
    return;
  }
  try {
    if (speaking && activeReadButton === button) {
      stopSpeech();
      return;
    }
    if (speaking) stopSpeech();
    const language = reply.language === "kn" || reply.language === "hi" ? reply.language : "en";
    const languageName = language === "kn" ? "Kannada" : language === "hi" ? "Hindi" : "English";
    const parts = [reply.answer, ...(Array.isArray(reply.steps) ? reply.steps : [])].filter(Boolean);
    const utterance = new SpeechSynthesisUtterance(speakText(parts.join(". ")));
    const voice = speech
      .getVoices()
      .find((item) => item.localService && new RegExp(`^${language}\\b`, "i").test(item.lang));
    if (!voice) {
      setStatus(`No local ${languageName} voice is available on this device.`);
      return;
    }
    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.onend = () => {
      if (activeReadButton === button) {
        speaking = false;
        resetReadButton();
      }
    };
    utterance.onerror = () => {
      if (activeReadButton === button) {
        speaking = false;
        resetReadButton();
      }
    };
    speech.cancel();
    activeReadButton = button;
    speech.speak(utterance);
    speaking = true;
    button.textContent = "Stop reading";
  } catch {
    speaking = false;
    resetReadButton();
  }
}

function appendAssistantMessage(reply, { hosted = false } = {}) {
  removeOldFollowups();
  while (messagesEl.children.length >= 40) messagesEl.firstChild.remove();
  const bubble = document.createElement("div");
  bubble.className = "msg assistant";

  const heading = document.createElement("h2");
  heading.textContent = reply.title || "CG guidance";
  bubble.appendChild(heading);

  const answer = document.createElement("p");
  answer.textContent = reply.answer;
  bubble.appendChild(answer);

  const steps = Array.isArray(reply.steps)
    ? reply.steps.filter((item) => typeof item === "string" && item.trim())
    : [];
  if (steps.length) {
    const list = document.createElement("ol");
    for (const step of steps.slice(0, 6)) {
      const item = document.createElement("li");
      item.textContent = step;
      list.appendChild(item);
    }
    bubble.appendChild(list);
  }

  const actionWrap = renderActions(reply.actions);
  if (actionWrap) bubble.appendChild(actionWrap);

  const sourceWrap = renderSources(reply.sources);
  if (sourceWrap) bubble.appendChild(sourceWrap);

  const meta = document.createElement("p");
  meta.className = "meta";
  const baseLabel = hosted
    ? "Hosted service answer (curated knowledge base)."
    : "Local curated guidance - no language model was called.";
  // Natural conversational turns (greetings, thanks, goodbyes) stay short and
  // natural: the page header already labels this as a fixed knowledge base.
  const localConversational =
    !hosted && reply.matchQuality === "conversational" && !reply.note;
  if (!localConversational) {
    meta.textContent = reply.note
      ? reply.note.toLowerCase().includes("no language model")
        ? reply.note
        : `${baseLabel} ${reply.note}`
      : baseLabel;
    bubble.appendChild(meta);
  }

  const actions = document.createElement("div");
  actions.className = "answer-actions";

  const readBtn = document.createElement("button");
  readBtn.type = "button";
  readBtn.textContent = "Read aloud";
  readBtn.addEventListener("click", () => readAloud(readBtn, reply));
  actions.appendChild(readBtn);

  const copyBtn = document.createElement("button");
  copyBtn.type = "button";
  copyBtn.textContent = "Copy answer";
  copyBtn.addEventListener("click", async () => {
    const textParts = [reply.answer, ...steps].join("\n");
    try {
      if (!navigator.clipboard || typeof navigator.clipboard.writeText !== "function") {
        throw new Error("unavailable");
      }
      await navigator.clipboard.writeText(textParts.slice(0, 4000));
      setStatus("Answer copied to the clipboard.");
    } catch {
      setStatus("The browser did not allow copying. Select the text and copy it manually.");
    }
  });
  actions.appendChild(copyBtn);
  bubble.appendChild(actions);

  const quickReplies = Array.isArray(reply.quickReplies)
    ? reply.quickReplies.filter((item) => typeof item === "string" && item.trim())
    : [];
  if (quickReplies.length) {
    const follow = document.createElement("div");
    follow.className = "followups";
    follow.setAttribute("aria-label", "Suggested follow-ups");
    for (const quick of quickReplies.slice(0, 5)) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = quick;
      button.addEventListener("click", () => {
        inputEl.value = quick;
        askLocal(quick);
      });
      follow.appendChild(button);
    }
    bubble.appendChild(follow);
  }

  messagesEl.appendChild(bubble);
  quickEl.hidden = true;
  scrollToNewest();
}

function appendUserMessage(text) {
  quickEl.hidden = true;
  removeOldFollowups();
  const bubble = document.createElement("div");
  bubble.className = "msg user";
  bubble.textContent = text;
  messagesEl.appendChild(bubble);
  scrollToNewest();
}

function buildUrlAnalysisReply(rawUrl) {
  const result = analyseUrl(rawUrl);
  const findings = Array.isArray(result.findings)
    ? result.findings.filter((item) => item && item.severity !== "info")
    : [];
  const hostDetails = result.host
    ? `Host checked: ${result.host}${
        result.registeredDomain && result.registeredDomain !== result.host
          ? ` (registered domain: ${result.registeredDomain})`
          : ""
      }.`
    : "The address could not be parsed; it was not opened.";
  const summary = result.summary || result.statusLabel || "Nothing was checked.";
  const status =
    result.statusLabel && result.statusLabel !== summary ? ` ${result.statusLabel}` : "";
  const findingLines = findings.slice(0, 4).map((item) => {
    const severity = typeof item.severity === "string" ? item.severity.toUpperCase() : "NOTE";
    return `${severity}: ${item.label} - ${item.detail}`;
  });
  return {
    title: "Link structure check",
    answer: `${summary}${status} ${hostDetails} This check only reads the address you pasted; it does not open or fetch the link, and a clean result is not proof that the site is safe.`,
    steps: [
      ...findingLines,
      ...(Array.isArray(result.safetyAdvice) ? result.safetyAdvice.slice(0, 1) : []),
      ...(Array.isArray(result.limitations) ? result.limitations.slice(0, 1) : []),
    ],
    sources: [],
    actions: [],
    note: "No language model was called. Only the address structure you pasted was checked; no page content was accessed, no reputation service was called and HTTPS alone does not prove a site is genuine.",
    matchQuality: "local-url",
    local: true,
    language: "en",
    quickReplies: [],
  };
}

function askLocal(question) {
  invalidateHosted();
  while (messagesEl.children.length > 38) messagesEl.firstChild.remove();
  const clean = question.trim();
  if (!clean) {
    setStatus("Type a question first.");
    inputEl.focus();
    return;
  }
  const urlCandidate = extractUrlCandidate(clean);
  appendUserMessage(clean);
  if (urlCandidate) {
    appendAssistantMessage(buildUrlAnalysisReply(urlCandidate), { hosted: false });
    inputEl.value = "";
    updateHostedPreview();
    setStatus("Checked the link structure locally. The link was not opened and nothing was sent.");
    return;
  }
  const reply = conversation.ask(clean);
  appendAssistantMessage(reply, { hosted: false });
  inputEl.value = "";
  updateHostedPreview();
  setStatus(
    "Answered locally from the bundled knowledge base. Nothing was sent anywhere.",
  );
}

function buildQuickPrompts() {
  clearChildren(quickEl);
  const scan = document.createElement("button");
  scan.type = "button";
  scan.textContent = "Check typed message or URL locally · ಕನ್ನಡ";
  scan.addEventListener("click", async () => {
    const text = inputEl.value.trim();
    if (!text) return setStatus("Paste a message or web address first.");
    invalidateHosted();
    const urlCandidate = extractUrlCandidate(text);
    const result = urlCandidate ? analyseUrl(urlCandidate) : analyseText(text);
    const flagged = ["high", "medium"].includes(result.warningLevel);
    while (messagesEl.children.length > 38) messagesEl.firstChild.remove();
    appendAssistantMessage({
      title: result.statusLabel || "Unknown",
      answer: [
        result.summary,
        !result.valid
          ? "ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ."
          : flagged
            ? "ಅನುಮಾನಾಸ್ಪದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ. ಹಣ ಕಳುಹಿಸಬೇಡಿ."
            : "ಅನುಮಾನಾಸ್ಪದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ಇದು ಸುರಕ್ಷತೆಯ ಖಾತರಿಯಲ್ಲ.",
      ].join(" "),
      steps: [
        "ಒಟಿಪಿ ಅಥವಾ ಪಿನ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಅಧಿಕೃತ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಿ ಪರಿಶೀಲಿಸಿ.",
        ...result.findings.slice(0, 3).map((item) => item.label),
        ...(result.safetyAdvice || []).slice(0, 2),
      ],
      note: "Local rules checked. Kannada lines above are machine-drafted and not reviewed by a native speaker.",
      language: "en",
    });
    setStatus("Checked locally. Nothing sent.");
  });
  quickEl.appendChild(scan);
  for (const prompt of QUICK_PROMPTS) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = prompt;
    button.addEventListener("click", () => {
      inputEl.value = prompt;
      askLocal(prompt);
    });
    quickEl.appendChild(button);
  }
}

function hostedInputQuestion() {
  return inputEl.value.trim();
}

function updateHostedPreview() {
  const raw = hostedInputQuestion();
  const payload = buildAssistantPayload(raw);
  const check = validateHostedEndpoint(hostedEndpoint.value);
  const placeholder = check.ok ? check.endpoint : "https://your-trusted-endpoint.example/v3/assistant";
  hostedPreview.textContent = [
    `POST ${placeholder}`,
    "Content-Type: application/json",
    "Cookies and credentials: omitted",
    "Redirects: refused",
    "",
    JSON.stringify(payload.payload, null, 2),
  ].join("\n");

  if (!hostedEndpoint.value.trim()) {
    hostedValidation.textContent =
      "No hosted endpoint configured. Local guidance above works without it.";
  } else if (check.ok) {
    hostedValidation.textContent = `Ready to send only your question to ${check.endpoint}`;
  } else {
    hostedValidation.textContent = check.reason;
  }

  const busy = Boolean(hostedController);
  hostedSend.disabled = busy || !check.ok || !hostedConsent.checked || !payload.characters;
  hostedCancel.disabled = !busy;
  if (!busy) {
    if (!payload.characters) {
      hostedStatus.textContent = "Type a question first. Only that question would be sent.";
    } else if (!hostedConsent.checked) {
      hostedStatus.textContent =
        "Nothing is sent unless you tick the consent box after reviewing the exact body.";
    } else if (!check.ok) {
      hostedStatus.textContent = check.reason;
    } else {
      hostedStatus.textContent = `Review the ${payload.characters}-character body before sending.`;
    }
  }
}

async function sendHostedQuestion() {
  const question = hostedInputQuestion();
  const check = validateHostedEndpoint(hostedEndpoint.value);
  if (!question) {
    hostedStatus.textContent = "Type a question first.";
    return;
  }
  if (!check.ok) {
    hostedStatus.textContent = check.reason;
    return;
  }
  if (!hostedConsent.checked) {
    hostedStatus.textContent = "Tick the consent box after reviewing the exact request body.";
    return;
  }

  hostedController = new AbortController();
  updateHostedPreview();
  hostedStatus.textContent = "Requesting permission for this endpoint...";
  appendUserMessage(question);

  const permission = await requestHostPermission(check.endpoint);
  if (!permission.ok) {
    hostedStatus.textContent =
      permission.reason || "Access to this endpoint was not granted, so nothing was sent.";
    finishHosted();
    return;
  }

  hostedStatus.textContent = "Sending only the question you typed...";
  try {
    const payload = buildAssistantPayload(question).payload;
    const raw = await sendHosted(check.endpoint, payload, {
      signal: hostedController.signal,
    });
    const reply = formatHostedAssistantResponse(raw);
    reply.title = "CG hosted guidance";
    appendAssistantMessage(reply, { hosted: true });
    hostedStatus.textContent = "Response received. The extension keeps no stored copy.";
    setStatus("Answered by the hosted service you chose.");
  } catch (error) {
    const aborted =
      (error && error.name === "AbortError") ||
      (hostedController && hostedController.signal.aborted);
    hostedStatus.textContent = aborted
      ? "The request was cancelled or timed out. Nothing was retried automatically."
      : `Hosted request failed: ${error && error.message ? error.message : "unknown error"}`;
    setStatus("The hosted request did not complete. Local guidance still works.");
  } finally {
    finishHosted();
  }
}

function finishHosted() {
  const status = hostedStatus.textContent;
  hostedController = null;
  hostedConsent.checked = false;
  updateHostedPreview();
  hostedStatus.textContent = status;
}

askBtn.addEventListener("click", () => {
  askLocal(inputEl.value);
});

inputEl.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    askLocal(inputEl.value);
  }
});

function invalidateHosted() {
  hostedController?.abort();
  hostedConsent.checked = false;
  updateHostedPreview();
}
inputEl.addEventListener("input", invalidateHosted);

clearBtn.addEventListener("click", () => {
  conversation.reset();
  invalidateHosted();
  clearChildren(messagesEl);
  quickEl.hidden = false;
  inputEl.value = "";
  stopSpeech();
  setStatus("Conversation cleared from this panel. Nothing was stored.");
  updateHostedPreview();
  inputEl.focus();
});

minimiseBtn.addEventListener("click", () => {
  const minimised = document.body.classList.toggle("minimised");
  minimiseBtn.textContent = minimised ? "Restore" : "Minimise";
  minimiseBtn.setAttribute("aria-expanded", minimised ? "false" : "true");
});

closeBtn.addEventListener("click", () => {
  stopSpeech();
  if (location.pathname.endsWith("/sidepanel.html") && chrome.sidePanel?.close) {
    chrome.windows.getCurrent().then(win => chrome.sidePanel.close({windowId:win.id}))
      .catch(() => setStatus("Use the browser’s panel close button."));
    return;
  }
  window.close();
  setStatus("If this panel stays open, close it with the browser's panel close button.");
});

hostedEndpoint.addEventListener("input", invalidateHosted);
hostedConsent.addEventListener("change", updateHostedPreview);
hostedSend.addEventListener("click", sendHostedQuestion);
hostedCancel.addEventListener("click", () => {
  if (hostedController) {
    hostedController.abort();
    hostedStatus.textContent = "Cancelling the request...";
  }
});
if (hostedUseProject) {
  hostedUseProject.addEventListener("click", () => {
    hostedEndpoint.value = PROJECT_ASSISTANT_ENDPOINT;
    invalidateHosted();
  });
}

window.addEventListener("beforeunload", () => {
  if (hostedController) hostedController.abort();
  stopSpeech();
});

function start() {
  buildQuickPrompts();
  const intro = document.createElement("div");
  intro.className = "msg assistant";
  const heading = document.createElement("h2");
  heading.textContent = "Ask CG";
  const text = document.createElement("p");
  text.textContent =
    "Hi! I'm CG. Ask me about scams, phishing, online safety or this project. You can follow up with “Give me an example” or “How can I prevent it?”. Answers use the bundled local knowledge base; nothing is uploaded.";
  intro.appendChild(heading);
  intro.appendChild(text);
  messagesEl.appendChild(intro);
  inputEl.maxLength = MAX_QUESTION_CHARS;
  setStatus("Ready. Nothing is sent anywhere unless you choose the hosted option.");
  updateHostedPreview();

  const hash = window.location.hash || "";
  if (hash.startsWith("#q=")) {
    let question = "";
    try {
      question = decodeURIComponent(hash.slice(3)).trim();
    } catch {
      question = "";
    }
    if (question) {
      inputEl.value = question.slice(0, MAX_QUESTION_CHARS);
      askLocal(inputEl.value);
    }
  }
}

start();
