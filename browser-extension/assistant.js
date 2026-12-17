import {
  MAX_QUESTION_CHARS,
  QUICK_PROMPTS,
  OFFICIAL_LINKS,
  buildAssistantPayload,
  findLocalAnswer,
  formatHostedAssistantResponse,
} from "./assistant-kb.mjs";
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

const hostedEndpoint = document.getElementById("assistant-hosted-endpoint");
const hostedPreview = document.getElementById("assistant-hosted-preview");
const hostedConsent = document.getElementById("assistant-hosted-consent");
const hostedSend = document.getElementById("assistant-hosted-send");
const hostedCancel = document.getElementById("assistant-hosted-cancel");
const hostedStatus = document.getElementById("assistant-hosted-status");
const hostedValidation = document.getElementById("assistant-hosted-validation");
const hostedUseProject = document.getElementById("assistant-hosted-project");

const PROJECT_ASSISTANT_ENDPOINT = "https://cg-shield.vercel.app/api/v3/assistant";

let hostedController = null;
let speaking = false;

function setStatus(text) {
  statusEl.textContent = text;
}

function clearChildren(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

function renderSources(sources) {
  const wrap = document.createElement("div");
  wrap.className = "sources";
  for (const source of sources) {
    if (!source || typeof source.url !== "string") continue;
    const link = document.createElement("a");
    link.href = source.url;
    link.textContent = source.name || source.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    wrap.appendChild(link);
  }
  return wrap;
}

function speakText(text) {
  return typeof text === "string" ? text.slice(0, 3000) : "";
}

function readAloud(button, reply) {
  const speech = globalThis.speechSynthesis;
  if (!speech || typeof globalThis.SpeechSynthesisUtterance !== "function") {
    button.disabled = true;
    button.textContent = "Read aloud not supported";
    return;
  }
  try {
    if (speaking) {
      speech.cancel();
      speaking = false;
      button.textContent = "Read aloud";
      return;
    }
    const parts = [reply.answer, ...(reply.steps || [])];
    const utterance = new SpeechSynthesisUtterance(speakText(parts.join(". ")));
    const voice = speech.getVoices().find(v => v.localService && /^en\b/i.test(v.lang));
    if (!voice) {
      setStatus("No local English voice is available on this device.");
      return;
    }
    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.onend = () => {
      speaking = false;
      button.textContent = "Read aloud";
    };
    utterance.onerror = () => {
      speaking = false;
      button.textContent = "Read aloud";
    };
    speech.cancel();
    speech.speak(utterance);
    speaking = true;
    button.textContent = "Stop reading";
  } catch {
    speaking = false;
    button.textContent = "Read aloud";
  }
}

function appendAssistantMessage(reply, { hosted = false } = {}) {
  while (messagesEl.children.length >= 40) messagesEl.firstChild.remove();
  const bubble = document.createElement("div");
  bubble.className = "msg assistant";

  const heading = document.createElement("h2");
  heading.textContent = reply.title || "CG guidance";
  bubble.appendChild(heading);

  const answer = document.createElement("p");
  answer.textContent = reply.answer;
  bubble.appendChild(answer);

  if (Array.isArray(reply.steps) && reply.steps.length) {
    const list = document.createElement("ol");
    for (const step of reply.steps.slice(0, 6)) {
      const item = document.createElement("li");
      item.textContent = step;
      list.appendChild(item);
    }
    bubble.appendChild(list);
  }

  if (Array.isArray(reply.sources) && reply.sources.length) {
    bubble.appendChild(renderSources(reply.sources));
  }

  const meta = document.createElement("p");
  meta.className = "meta";
  const label = hosted
    ? "Hosted service answer (curated knowledge base)."
    : "Local curated guidance - no language model was called.";
  meta.textContent = reply.note ? `${label} ${reply.note}` : label;
  bubble.appendChild(meta);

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
    const textParts = [reply.answer, ...(reply.steps || [])].join("\n");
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
  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function appendUserMessage(text) {
  const bubble = document.createElement("div");
  bubble.className = "msg user";
  bubble.textContent = text;
  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

let lastSteps = [];
function askLocal(question) {
  invalidateHosted();
  while (messagesEl.children.length > 38) messagesEl.firstChild.remove();
  const clean = question.trim();
  if (!clean) {
    setStatus("Type a question first.");
    inputEl.focus();
    return;
  }
  appendUserMessage(clean);
  const reply = lastSteps.length && /^(what (now|next|should i do( next)?)|next steps?|then what)\??$/i.test(clean)
    ? {answer:"For your previous question:", steps:lastSteps, sources:[], local:true}
    : {...findLocalAnswer(clean)};
  lastSteps = reply.steps?.slice(0, 4) || [];
  appendAssistantMessage(reply, { hosted: false });
  setStatus(
    "Answered locally from the bundled knowledge base. Nothing was sent anywhere.",
  );
}

function buildQuickPrompts() {
  clearChildren(quickEl);
  const scan = document.createElement("button");
  scan.textContent = "Check typed message or URL locally · ಕನ್ನಡ";
  scan.addEventListener("click", async () => {
    const text = inputEl.value.trim();
    if (!text) return setStatus("Paste a message or web address first.");
    invalidateHosted();
    const {analyseText, analyseUrl} = await import("./analyzer.mjs");
    const result = /^https?:\/\/\S+$/i.test(text) ? analyseUrl(text) : analyseText(text);
    lastSteps = result.safetyAdvice?.slice(0,3) || [];
    const flagged = ["high", "medium"].includes(result.warningLevel);
    while (messagesEl.children.length > 38) messagesEl.firstChild.remove();
    appendAssistantMessage({
      title: result.statusLabel || "Unknown",
      answer: [result.summary, !result.valid ? "ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ." : flagged
        ? "ಅನುಮಾನಾಸ್ಪದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ. ಹಣ ಕಳುಹಿಸಬೇಡಿ."
        : "ಅನುಮಾನಾಸ್ಪದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ಇದು ಸುರಕ್ಷತೆಯ ಖಾತರಿಯಲ್ಲ."].join(" "),
      steps: ["ಒಟಿಪಿ ಅಥವಾ ಪಿನ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಅಧಿಕೃತ ಸಂಖ್ಯೆಗೆ ಕರೆ ಮಾಡಿ ಪರಿಶೀಲಿಸಿ.",
        ...result.findings.slice(0,3).map(item => item.label), ...(result.safetyAdvice || []).slice(0,2)],
      note: "English rules · Kannada guidance pending review.",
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
  if (event.key === "Enter" && !event.shiftKey) {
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
  lastSteps = [];
  invalidateHosted();
  clearChildren(messagesEl);
  inputEl.value = "";
  if (globalThis.speechSynthesis) {
    try {
      globalThis.speechSynthesis.cancel();
    } catch {
      /* ignore */
    }
  }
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
  if (globalThis.speechSynthesis) {
    try {
      globalThis.speechSynthesis.cancel();
    } catch {
      /* ignore */
    }
  }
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
});

function start() {
  buildQuickPrompts();
  const welcomeSources = document.createElement("div");
  welcomeSources.className = "sources";
  for (const source of OFFICIAL_LINKS) {
    const link = document.createElement("a");
    link.href = source.url;
    link.textContent = source.name;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    welcomeSources.appendChild(link);
  }
  const intro = document.createElement("div");
  intro.className = "msg assistant";
  const heading = document.createElement("h2");
  heading.textContent = "Ask CG";
  const text = document.createElement("p");
  text.textContent =
    "Ask about a suspicious message, an OTP request, a UPI payment, a fake job, an investment offer or how to report fraud. Answers come from a fixed, curated knowledge base bundled with the extension. This is not a generative AI model.";
  intro.appendChild(heading);
  intro.appendChild(text);
  intro.appendChild(welcomeSources);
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
