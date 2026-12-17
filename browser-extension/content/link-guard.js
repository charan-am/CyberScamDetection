/*
 * CG Shield V3.4 in-page protection.
 *
 * This file is injected ONLY on pages the user explicitly approved (site
 * protection) or into a tab whose owner chose current-session link protection.
 * It is never declared as a static content script and never runs at install.
 *
 * What it does, and does not do:
 *  - checks destination links when the user clicks them (local structural rules
 *    in the service worker, never by fetching the link);
 *  - on WhatsApp Web and Google Messages Web, offers a button to check the
 *    text the user selected;
 *  - on WhatsApp Web only, when the user explicitly turns it on, watches for
 *    newly added links in visible content for this page session. It reads only
 *    the link address, never the message text, never existing history, never
 *    uploads anything, and turns off when the page is closed or protection is
 *    paused or turned off.
 */
(() => {
  "use strict";

  if (window.__cgShieldLinkGuardInstalled) {
    window.__cgShieldLinkGuardInstalled();
    return;
  }
  window.__cgShieldLinkGuardInstalled = readStateAndApply;

  const MAX_SELECTION_CHARS = 4000;
  const MAX_TRACKED_URLS = 200;
  const MAX_NODES_PER_FLUSH = 40;
  const MAX_URLS_PER_FLUSH = 5;
  const FLUSH_DELAY_MS = 250;
  const ALLOWED_LINK_MS = 10 * 60 * 1000;
  const CONTINUE_CONFIRM_MS = 7000;

  const SITE_ADAPTERS = {
    "mail.google.com": { label: "Gmail (experimental)", channel: "email", newLinkWatch: false },
    "web.whatsapp.com": {
      label: "WhatsApp Web",
      channel: "whatsapp",
      newLinkWatch: true,
    },
    "messages.google.com": {
      label: "Google Messages Web",
      channel: "sms",
      newLinkWatch: false,
    },
  };

  let adapter = null;

  /* Starts inactive. Listeners are attached only by enableAll() after the
   * stored state is read, so a paused or off extension never intercepts a
   * click, even for a few milliseconds after injection. */
  let active = false;
  let warningCleanup = null;
  let selectionButtonHost = null;
  let selectionButton = null;
  let resultPanelHost = null;
  let linkWatchControlHost = null;
  let linkWatchButton = null;
  let resultCleanup = null;

  const allowedLinks = new Map();
  const pendingChecks = new Map();
  const watchedUrls = [];
  const watchedUrlSet = new Set();
  let checkedAnchors = new WeakSet();
  const badgeAnchors = [];

  /* ------------------------------------------------------------------ */
  /* Small DOM helpers (no page HTML is ever interpreted)                */
  /* ------------------------------------------------------------------ */

  function makeEl(tag, styles, text) {
    const node = document.createElement(tag);
    if (styles) {
      Object.assign(node.style, styles);
    }
    if (typeof text === "string") {
      node.textContent = text;
    }
    return node;
  }

  function makeShadowHost(id) {
    const host = document.createElement("div");
    host.id = id;
    host.setAttribute("data-cg-shield", "1");
    Object.assign(host.style, {
      position: "fixed",
      zIndex: "2147483647",
      inset: "0",
      pointerEvents: "none",
    });
    const shadow = host.attachShadow({ mode: "closed" });
    return { host, shadow };
  }

  function runtimeAlive() {
    try {
      return Boolean(chrome && chrome.runtime && chrome.runtime.id);
    } catch {
      return false;
    }
  }

  function sendMessage(message) {
    return new Promise((resolve) => {
      if (!runtimeAlive()) {
        resolve({ ok: false, reason: "context_invalid" });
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

  /* ------------------------------------------------------------------ */
  /* Link warning dialog                                                 */
  /* ------------------------------------------------------------------ */

  function navigate(url, newTab) {
    try {
      if (newTab) {
        window.open(url, "_blank", "noopener,noreferrer");
      } else {
        window.location.assign(url);
      }
    } catch {
      /* If navigation fails the user stays on the current page. */
    }
  }

  function closeWarning({ restoreFocus = true } = {}) {
    if (warningCleanup) {
      warningCleanup(restoreFocus);
      warningCleanup = null;
    }
  }

  function showLinkWarning({ url, result, newTab, demo = false }) {
    closeWarning({ restoreFocus: false });
    if (!document.documentElement) return;

    const { host, shadow } = makeShadowHost("cg-shield-warning-host");
    host.style.pointerEvents = "auto";

    const backdrop = makeEl("div", {
      position: "fixed",
      inset: "0",
      background: "rgba(18, 35, 63, 0.62)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      padding: "16px",
      fontFamily: '"Segoe UI", system-ui, -apple-system, Arial, sans-serif',
      boxSizing: "border-box",
    });

    const dialog = makeEl("div", {
      role: "alertdialog",
      ariaModal: "true",
      ariaLabelledby: "cg-warning-title",
      ariaDescribedby: "cg-warning-desc",
      background: "#ffffff",
      color: "#16202e",
      width: "min(520px, 100%)",
      maxHeight: "90vh",
      overflowY: "auto",
      borderRadius: "18px",
      borderTop: "6px solid " + (result.warningLevel === "high" ? "#b3261e" : "#8a5a00"),
      boxShadow: "0 18px 50px rgba(6, 16, 34, 0.35)",
      padding: "18px 20px 20px",
      boxSizing: "border-box",
      fontSize: "16px",
      lineHeight: "1.5",
    });
    dialog.setAttribute("role", "alertdialog");
    dialog.setAttribute("aria-modal", "true");
    dialog.setAttribute("aria-labelledby", "cg-warning-title");
    dialog.setAttribute("aria-describedby", "cg-warning-desc");

    const top = makeEl("div", {
      display: "flex",
      alignItems: "center",
      gap: "12px",
      marginBottom: "10px",
    });
    const mark = makeEl(
      "div",
      {
        width: "44px",
        height: "44px",
        borderRadius: "12px",
        background: "#12233f",
        color: "#ffffff",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontWeight: "800",
        fontSize: "17px",
        flex: "none",
      },
      "CG",
    );
    const titleWrap = makeEl("div", { minWidth: "0" });
    const title = makeEl(
      "h2",
      { margin: "0", fontSize: "19px", lineHeight: "1.25", color: "#12233f" },
      demo ? "Practice only · no navigation" : "CG Smart Protection",
    );
    title.id = "cg-warning-title";
    const subtitle = makeEl(
      "p",
      { margin: "2px 0 0", fontSize: "13px", color: "#4a586c" },
      "CG Shield link check · not a Chrome warning.",
    );
    titleWrap.appendChild(title);
    titleWrap.appendChild(subtitle);
    const dismiss = makeEl(
      "button",
      {
        type: "button",
        marginLeft: "auto",
        alignSelf: "flex-start",
        background: "#ffffff",
        color: "#4a586c",
        border: "1px solid #9fb0c8",
        borderRadius: "10px",
        width: "40px",
        height: "40px",
        fontSize: "20px",
        lineHeight: "1",
        cursor: "pointer",
        flex: "none",
      },
      "×",
    );
    dismiss.type = "button";
    dismiss.setAttribute("aria-label", "Dismiss warning");
    top.appendChild(mark);
    top.appendChild(titleWrap);
    top.appendChild(dismiss);
    dialog.appendChild(top);

    const levelWord =
      result.warningLevel === "high"
        ? "High"
        : result.warningLevel === "medium"
          ? "Medium"
          : result.warningLevel === "low"
            ? "Low"
            : "Unknown";
    const levelColor =
      result.warningLevel === "high"
        ? "#b3261e"
        : result.warningLevel === "medium"
          ? "#8a5a00"
          : "#4a586c";
    const levelRow = makeEl("div", {
      display: "flex",
      alignItems: "center",
      gap: "8px",
      margin: "0 0 8px",
    });
    const levelPill = makeEl(
      "span",
      {
        display: "inline-block",
        border: `1px solid ${levelColor}`,
        color: levelColor,
        borderRadius: "999px",
        padding: "2px 10px",
        fontSize: "13px",
        fontWeight: "700",
      },
      `Risk level: ${levelWord}`,
    );
    const levelNote = makeEl(
      "span",
      { fontSize: "12.5px", color: "#4a586c" },
      "Local indicator, not a guarantee.",
    );
    levelRow.appendChild(levelPill);
    levelRow.appendChild(levelNote);
    dialog.appendChild(levelRow);

    const status = makeEl(
      "p",
      {
        margin: "0 0 10px",
        fontWeight: "700",
        color: result.warningLevel === "high" ? "#b3261e" : "#8a5a00",
      },
      result.statusLabel || "Suspicious indicators detected. Exercise caution.",
    );
    dialog.appendChild(status);

    const hostLine = makeEl("p", { margin: "0 0 6px", color: "#16202e" }, "This link would open: ");
    const hostCode = makeEl(
      "code",
      {
        background: "#f4f7fb",
        border: "1px solid #d7dee8",
        borderRadius: "8px",
        padding: "2px 8px",
        fontSize: "15px",
        wordBreak: "break-all",
      },
      result.displayHost || "(address could not be read)",
    );
    hostLine.appendChild(hostCode);
    dialog.appendChild(hostLine);

    const explanation = makeEl(
      "p",
      { margin: "0 0 10px", color: "#16202e" },
      result.summary ||
        "Structural warning signs were found in this link. The link has not been opened.",
    );
    explanation.id = "cg-warning-desc";
    dialog.appendChild(explanation);

    const recommended =
      (Array.isArray(result.safetyAdvice) && result.safetyAdvice[0]) ||
      "Do not enter passwords, OTPs, card details or payments on a link you did not expect.";
    const adviceLine = makeEl(
      "p",
      { margin: "0 0 12px", fontWeight: "600", color: "#12233f" },
      `Recommended: ${recommended}`,
    );
    dialog.appendChild(adviceLine);

    const inertNote = makeEl(
      "p",
      { margin: "0 0 14px", fontSize: "13.5px", color: "#4a586c" },
      "Nothing was opened, fetched or reputation-checked. The site address above is shown as plain text.",
    );
    dialog.appendChild(inertNote);

    const primaryRow = makeEl("div", {
      display: "flex",
      flexWrap: "wrap",
      gap: "10px",
      marginBottom: "10px",
    });

    const goBack = makeEl(
      "button",
      {
        type: "button",
        background: "#1b5fd1",
        color: "#ffffff",
        border: "1px solid #1b5fd1",
        borderRadius: "12px",
        minHeight: "52px",
        padding: "12px 22px",
        fontSize: "16px",
        fontWeight: "700",
        cursor: "pointer",
        flex: "1 1 160px",
      },
      "Go back",
    );
    goBack.type = "button";

    const why = makeEl(
      "button",
      {
        type: "button",
        background: "#ffffff",
        color: "#12233f",
        border: "1px solid #9fb0c8",
        borderRadius: "12px",
        minHeight: "52px",
        padding: "12px 18px",
        fontSize: "15px",
        fontWeight: "600",
        cursor: "pointer",
        flex: "1 1 140px",
      },
      "Why was this flagged?",
    );
    why.type = "button";
    why.setAttribute("aria-expanded", "false");
    why.setAttribute("aria-controls", "cg-warning-reasons");

    const askCg = makeEl(
      "button",
      {
        type: "button",
        background: "#ffffff",
        color: "#12233f",
        border: "1px solid #9fb0c8",
        borderRadius: "12px",
        minHeight: "52px",
        padding: "12px 18px",
        fontSize: "15px",
        fontWeight: "600",
        cursor: "pointer",
        flex: "1 1 140px",
      },
      "Ask CG about this link",
    );
    askCg.type = "button";

    primaryRow.appendChild(goBack);
    primaryRow.appendChild(why);
    primaryRow.appendChild(askCg);
    dialog.appendChild(primaryRow);

    const reasons = makeEl("div", {
      display: "none",
      background: "#f4f7fb",
      border: "1px solid #d7dee8",
      borderRadius: "12px",
      padding: "10px 12px",
      marginBottom: "12px",
    });
    reasons.id = "cg-warning-reasons";
    const reasonsTitle = makeEl(
      "p",
      { margin: "0 0 6px", fontWeight: "700", color: "#12233f" },
      "What the local check found",
    );
    reasons.appendChild(reasonsTitle);
    const reasonList = makeEl("ul", { margin: "0", paddingLeft: "20px" });
    const findings = Array.isArray(result.findings) ? result.findings : [];
    if (findings.length === 0) {
      const li = makeEl(
        "li",
        { marginBottom: "6px" },
        "The address could not be fully parsed, so it is treated as untrusted.",
      );
      reasonList.appendChild(li);
    }
    for (const finding of findings.slice(0, 8)) {
      const li = makeEl("li", { marginBottom: "8px" });
      const strong = makeEl("strong", null, String(finding.label || finding.code || "Indicator"));
      li.appendChild(strong);
      if (finding.detail) {
        li.appendChild(makeEl("span", { display: "block" }, String(finding.detail)));
      }
      if (finding.advice) {
        li.appendChild(
          makeEl(
            "span",
            { display: "block", fontSize: "13px", color: "#4a586c" },
            String(finding.advice),
          ),
        );
      }
      reasonList.appendChild(li);
    }
    reasons.appendChild(reasonList);
    if (result.registeredDomain) {
      reasons.appendChild(
        makeEl(
          "p",
          { margin: "6px 0 0", fontSize: "13px", color: "#4a586c" },
          `Registered domain: ${result.registeredDomain}. A name placed before it can be chosen freely.`,
        ),
      );
    }
    reasons.appendChild(
      makeEl(
        "p",
        { margin: "6px 0 0", fontSize: "13px", color: "#4a586c" },
        "Limitations: structural URL indicators only. No reputation service was called and HTTPS does not prove a site is genuine.",
      ),
    );
    dialog.appendChild(reasons);

    const continueBtn = makeEl(
      "button",
      {
        type: "button",
        background: "transparent",
        color: "#4a586c",
        border: "1px solid transparent",
        borderRadius: "10px",
        minHeight: "44px",
        padding: "8px 10px",
        fontSize: "14px",
        textDecoration: "underline",
        cursor: "pointer",
      },
      "Continue anyway",
    );
    continueBtn.type = "button";
    dialog.appendChild(continueBtn);

    const footer = makeEl(
      "p",
      { margin: "10px 0 0", fontSize: "13px", color: "#4a586c" },
      "If you are unsure, close this and open the organisation's official app instead.",
    );
    dialog.appendChild(footer);

    backdrop.appendChild(dialog);
    shadow.appendChild(backdrop);

    const previousFocus = document.activeElement;
    const previousOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = "hidden";
    document.documentElement.appendChild(host);

    let continueTimer = null;
    let confirming = false;
    let closed = false;

    function resetContinue() {
      confirming = false;
      continueBtn.textContent = "Continue anyway";
      continueBtn.style.color = "#4a586c";
      if (continueTimer) {
        clearTimeout(continueTimer);
        continueTimer = null;
      }
    }

    function goBackNow() {
      resetContinue();
      cleanup(true);
    }

    function cleanup(restoreFocus) {
      if (closed) return;
      closed = true;
      warningCleanup = null;
      resetContinue();
      document.removeEventListener("keydown", onKeydown, true);
      document.removeEventListener("focusin", onFocusIn, true);
      try {
        document.documentElement.style.overflow = previousOverflow;
      } catch {
        /* ignore */
      }
      if (host.parentNode) host.parentNode.removeChild(host);
      if (restoreFocus && previousFocus && typeof previousFocus.focus === "function") {
        try {
          previousFocus.focus();
        } catch {
          /* ignore */
        }
      }
    }

    function focusable() {
      return [goBack, why, askCg, leave, dismiss, continueBtn].filter(button => button.isConnected);
    }

    function onKeydown(event) {
      if (event.key === "Escape") {
        event.preventDefault();
        event.stopPropagation();
        goBackNow();
        return;
      }
      if (event.key === "Tab") {
        const items = focusable();
        const currentIndex = items.indexOf(shadow.activeElement);
        event.preventDefault();
        event.stopPropagation();
        const step = event.shiftKey ? -1 : 1;
        const nextIndex =
          currentIndex < 0
            ? 0
            : (currentIndex + step + items.length) % items.length;
        items[nextIndex].focus();
      }
    }

    function onFocusIn(event) {
      if (!host.contains(event.target) && event.target !== host) {
        goBack.focus();
      }
    }

    document.addEventListener("keydown", onKeydown, true);
    document.addEventListener("focusin", onFocusIn, true);

    const leave = makeEl("button", {minHeight:"44px", cursor:"pointer"}, "Leave site (blank page)");
    leave.addEventListener("click", event => {
      if (event.isTrusted) location.replace("about:blank");
    });
    if (!demo) primaryRow.appendChild(leave);
    goBack.addEventListener("click", goBackNow);
    dismiss.addEventListener("click", goBackNow);
    askCg.addEventListener("click", () => {
      sendMessage({
        type: "CG_OPEN_ASSISTANT",
        question: "Why was this link flagged?",
      });
      resetContinue();
      cleanup(true);
    });

    if (!demo) sendMessage({
      type: "CG_RECORD_ACTIVITY",
      kind: "warning",
      result: {
        warningLevel: result.warningLevel,
        statusLabel: result.statusLabel,
      },
    });

    why.addEventListener("click", () => {
      const open = reasons.style.display === "none";
      reasons.style.display = open ? "block" : "none";
      why.setAttribute("aria-expanded", open ? "true" : "false");
      why.textContent = open ? "Hide reasons" : "Why was this flagged?";
    });

    continueBtn.addEventListener("click", event => {
      if (!event.isTrusted) return;
      if (demo) return goBackNow();
      if (!confirming) {
        confirming = true;
        continueBtn.textContent = `Click again to continue to ${result.displayHost || "this site"} anyway`;
        continueBtn.style.color = "#b3261e";
        continueTimer = setTimeout(resetContinue, CONTINUE_CONFIRM_MS);
        return;
      }
      resetContinue();
      allowedLinks.set(url, Date.now() + ALLOWED_LINK_MS);
      cleanup(false);
      navigate(url, newTab);
    });

    warningCleanup = cleanup;
    try {
      goBack.focus();
    } catch {
      /* ignore */
    }
  }

  /* ------------------------------------------------------------------ */
  /* Link click interception                                             */
  /* ------------------------------------------------------------------ */

  function isActive() {
    return active && runtimeAlive();
  }

  function findAnchor(target) {
    let node = target;
    while (node && node !== document) {
      if (node.nodeType === 1 && node.tagName === "A" && node.hasAttribute("href")) {
        return node;
      }
      node = node.parentNode;
    }
    return null;
  }

  function resolveLink(anchor) {
    const rawHref = anchor.getAttribute("href") || "";
    if (!rawHref || rawHref.startsWith("#")) return null;
    if (anchor.hasAttribute("download")) return null;
    let parsed;
    try {
      parsed = new URL(rawHref, anchor.baseURI);
    } catch {
      return null;
    }
    if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return null;
    if (parsed.origin === location.origin) return null;
    const current = new URL(location.href);
    if (parsed.href === current.href) return null;
    return parsed;
  }

  function handleLinkActivation(event, newTab) {
    if (!isActive() || !event.isTrusted) return;
    if (event.defaultPrevented) return;
    const anchor = findAnchor(event.target);
    if (!anchor) return;
    const parsed = resolveLink(anchor);
    if (!parsed) return;

    const url = parsed.href;
    newTab ||= anchor.target === "_blank";
    if (allowedLinks.size >= MAX_TRACKED_URLS) allowedLinks.delete(allowedLinks.keys().next().value);
    const allowedUntil = allowedLinks.get(url);
    if (allowedUntil && allowedUntil > Date.now()) {
      return; /* the user already chose to continue to this exact link */
    }
    if (allowedUntil) allowedLinks.delete(url);

    event.preventDefault();
    event.stopPropagation();

    if (pendingChecks.has(url) || pendingChecks.size >= 8 || warningCleanup) return;
    const requestGeneration = generation;
    const pending = sendMessage({ type: "CG_CHECK_LINK", url }).then((response) => {
      if (pendingChecks.get(url) === pending) pendingChecks.delete(url);
      return response;
    });
    pendingChecks.set(url, pending);

    pending.then((response) => {
      if (generation !== requestGeneration || warningCleanup || !isActive() ||
          !anchor.isConnected || resolveLink(anchor)?.href !== url) return;
      if (!response || response.ok !== true || !response.result) {
        showLinkWarning({url, newTab, result: {
          warningLevel: "unknown", displayHost: parsed.hostname,
          statusLabel: "Check unavailable", summary: "No assessment was possible. Verify before continuing.",
        }});
        return;
      }
      const result = response.result;
      if (!result.warning) {
        allowedLinks.set(url, Date.now() + 60 * 1000);
        navigate(url, newTab);
        return;
      }
      showLinkWarning({ url, result, newTab });
    });
  }

  function onClick(event) {
    if (event.button !== 0) return;
    const newTab = event.ctrlKey || event.metaKey || event.shiftKey;
    handleLinkActivation(event, newTab);
  }

  function onAuxClick(event) {
    if (event.button !== 1) return;
    handleLinkActivation(event, true);
  }

  /* ------------------------------------------------------------------ */
  /* Selection check on supported messaging sites                        */
  /* ------------------------------------------------------------------ */

  function removeSelectionUi() {
    if (selectionButtonHost && selectionButtonHost.parentNode) {
      selectionButtonHost.parentNode.removeChild(selectionButtonHost);
    }
    selectionButtonHost = null;
    selectionButton = null;
  }

  function closeResultPanel(restoreFocus) {
    if (resultCleanup) {
      resultCleanup(restoreFocus);
      resultCleanup = null;
    }
    if (resultPanelHost && resultPanelHost.parentNode) {
      resultPanelHost.parentNode.removeChild(resultPanelHost);
    }
    resultPanelHost = null;
  }

  function showTextResultPanel(text, response) {
    closeResultPanel(false);
    if (!document.documentElement) return;
    const { host, shadow } = makeShadowHost("cg-shield-result-host");

    const panel = makeEl("div", {
      pointerEvents: "auto",
      position: "fixed",
      right: "16px",
      bottom: "16px",
      width: "min(380px, calc(100vw - 32px))",
      maxHeight: "70vh",
      overflowY: "auto",
      background: "#ffffff",
      color: "#16202e",
      border: "1px solid #d7dee8",
      borderTop: "5px solid " + (response.warningLevel === "high" ? "#b3261e" : response.warningLevel === "medium" ? "#8a5a00" : "#1b5fd1"),
      borderRadius: "16px",
      boxShadow: "0 14px 40px rgba(6, 16, 34, 0.28)",
      padding: "14px 16px",
      fontFamily: '"Segoe UI", system-ui, -apple-system, Arial, sans-serif',
      fontSize: "15px",
      lineHeight: "1.45",
      boxSizing: "border-box",
    });
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", "CG Shield check result");

    const head = makeEl("div", {
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      gap: "8px",
      marginBottom: "6px",
    });
    const heading = makeEl(
      "h2",
      { margin: "0", fontSize: "17px", color: "#12233f" },
      `CG Shield - ${adapter ? adapter.label : "selected text"}`,
    );
    const closeBtn = makeEl(
      "button",
      {
        type: "button",
        background: "#ffffff",
        color: "#12233f",
        border: "1px solid #9fb0c8",
        borderRadius: "10px",
        minHeight: "40px",
        padding: "6px 12px",
        fontSize: "14px",
        cursor: "pointer",
      },
      "Close",
    );
    closeBtn.type = "button";
    head.appendChild(heading);
    head.appendChild(closeBtn);
    panel.appendChild(head);

    panel.appendChild(
      makeEl(
        "p",
        { margin: "0 0 8px", fontSize: "12.5px", color: "#4a586c" },
        "Checked locally. The selected text was not stored or uploaded.",
      ),
    );

    if (!response.valid) {
      panel.appendChild(makeEl("p", { margin: "0 0 8px" }, "No text was selected."));
    } else {
      panel.appendChild(
        makeEl(
          "p",
          {
            margin: "0 0 8px",
            fontWeight: "700",
            color: response.warningLevel === "high" ? "#b3261e" : response.warningLevel === "medium" ? "#8a5a00" : "#1e6b3a",
          },
          response.statusLabel || "",
        ),
      );
      panel.appendChild(makeEl("p", { margin: "0 0 8px" }, response.summary || ""));

      const findings = Array.isArray(response.findings) ? response.findings : [];
      if (findings.length) {
        const list = makeEl("ul", { margin: "0 0 8px", paddingLeft: "20px" });
        for (const finding of findings.slice(0, 6)) {
          const item = makeEl("li", { marginBottom: "6px" });
          item.appendChild(makeEl("strong", null, String(finding.label || finding.code || "Indicator")));
          if (finding.detail) {
            item.appendChild(makeEl("span", { display: "block" }, String(finding.detail)));
          }
          list.appendChild(item);
        }
        panel.appendChild(list);
      }

      if (Array.isArray(response.safetyAdvice) && response.safetyAdvice.length) {
        const advice = makeEl("p", {
          margin: "0 0 8px",
          background: "#f4f7fb",
          border: "1px solid #d7dee8",
          borderRadius: "10px",
          padding: "8px 10px",
          fontSize: "14px",
        }, `Do this next: ${response.safetyAdvice[0]}`);
        panel.appendChild(advice);
      }

      panel.appendChild(
        makeEl(
          "p",
          { margin: "0 0 4px", fontSize: "12.5px", color: "#4a586c" },
          "Rule-based indicators only. No fraud probability is shown and the English SMS model is not used here.",
        ),
      );
      sendMessage({
        type: "CG_RECORD_ACTIVITY",
        kind: "selection",
        result: {
          warningLevel: response.warningLevel,
          statusLabel: response.statusLabel,
        },
      });
    }

    shadow.appendChild(panel);
    document.documentElement.appendChild(host);
    resultPanelHost = host;

    const onKey = (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        event.stopPropagation();
        closeResultPanel(true);
      }
    };
    document.addEventListener("keydown", onKey, true);

    resultCleanup = () => {
      document.removeEventListener("keydown", onKey, true);
      host.remove();
    };

    closeBtn.addEventListener("click", () => closeResultPanel(true));
    try {
      closeBtn.focus();
    } catch {
      /* ignore */
    }
    return text;
  }

  function selectionText() {
    try {
      const selection = window.getSelection();
      if (!selection || selection.isCollapsed) return "";
      const text = selection.toString().trim();
      if (text.length < 2) return "";
      return text.slice(0, MAX_SELECTION_CHARS);
    } catch {
      return "";
    }
  }

  function hideSelectionButton() {
    if (selectionButtonHost) selectionButtonHost.style.display = "none";
  }

  function positionSelectionButton() {
    if (!selectionButtonHost) return;
    let selection;
    try {
      selection = window.getSelection();
    } catch {
      selection = null;
    }
    if (!selection || selection.isCollapsed || selection.rangeCount === 0) {
      hideSelectionButton();
      return;
    }
    const rect = selection.getRangeAt(0).getBoundingClientRect();
    if (!rect || (rect.width === 0 && rect.height === 0)) {
      hideSelectionButton();
      return;
    }
    const top = Math.min(window.innerHeight - 64, Math.max(8, rect.bottom + 8));
    const left = Math.min(window.innerWidth - 210, Math.max(8, rect.left));
    selectionButtonHost.style.top = `${Math.round(top)}px`;
    selectionButtonHost.style.left = `${Math.round(left)}px`;
    selectionButtonHost.style.display = "block";
  }

  function ensureSelectionButton() {
    if (!adapter || selectionButtonHost) return;
    const { host, shadow } = makeShadowHost("cg-shield-selection-host");
    host.style.pointerEvents = "auto";
    host.style.left = "0";
    host.style.top = "0";
    host.style.right = "auto";
    host.style.bottom = "auto";
    host.style.display = "none";

    const button = makeEl(
      "button",
      {
        type: "button",
        background: "#12233f",
        color: "#ffffff",
        border: "1px solid #12233f",
        borderRadius: "12px",
        minHeight: "44px",
        padding: "8px 14px",
        fontSize: "14px",
        fontWeight: "600",
        cursor: "pointer",
        boxShadow: "0 6px 18px rgba(6, 16, 34, 0.3)",
        whiteSpace: "nowrap",
      },
      "Check with CG Shield",
    );
    button.type = "button";
    button.addEventListener("mousedown", (event) => {
      /* keep the text selection while clicking the button */
      event.preventDefault();
      event.stopPropagation();
    });
    button.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      const text = selectionText();
      if (!text) return;
      window.getSelection()?.removeAllRanges();
      hideSelectionButton();
      const response = await sendMessage({
        type: "CG_CHECK_TEXT",
        text,
        channel: adapter.channel,
      });
      if (!isActive()) return;
      if (!response || response.ok !== true || !response.result) {
        return;
      }
      showTextResultPanel(text, response.result);
    });

    shadow.appendChild(button);
    document.documentElement.appendChild(host);
    selectionButtonHost = host;
    selectionButton = button;
  }

  function onSelectionEnd(event) {
    if (!adapter || !isActive()) return;
    if (event?.key === "Escape" || resultPanelHost || warningCleanup) {
      hideSelectionButton();
      return;
    }
    setTimeout(() => {
      if (!isActive() || resultPanelHost || warningCleanup) return;
      ensureSelectionButton();
      if (selectionText()) {
        positionSelectionButton();
      } else {
        hideSelectionButton();
      }
    }, 10);
  }

  /* Selection listeners are attached in enableAll() only. */

  /* ------------------------------------------------------------------ */
  /* Optional, session-only new-link watch (WhatsApp Web only)           */
  /* ------------------------------------------------------------------ */

  let watchEnabled = false;
  let observer = null;
  let flushTimer = null;
  const pendingNodes = [];

  function removeBadges() {
    while (badgeAnchors.length) {
      const entry = badgeAnchors.pop();
      try {
        if (entry.badge && entry.badge.parentNode) {
          entry.badge.parentNode.removeChild(entry.badge);
        }
      } catch {
        /* ignore */
      }
    }
  }

  function stopLinkWatch() {
    watchEnabled = false;
    if (observer) {
      observer.disconnect();
      observer = null;
    }
    if (flushTimer) {
      clearTimeout(flushTimer);
      flushTimer = null;
    }
    pendingNodes.length = 0;
    checkedAnchors = new WeakSet();
    watchedUrls.length = 0;
    watchedUrlSet.clear();
    removeBadges();
    updateWatchButton();
  }

  function updateWatchButton() {
    if (!linkWatchButton) return;
    linkWatchButton.textContent = watchEnabled
      ? "CG link watch: ON (this page only)"
      : "CG link watch: off";
    linkWatchButton.setAttribute("aria-pressed", watchEnabled ? "true" : "false");
    linkWatchButton.style.background = watchEnabled ? "#1e6b3a" : "#ffffff";
    linkWatchButton.style.color = watchEnabled ? "#ffffff" : "#12233f";
    linkWatchButton.style.borderColor = watchEnabled ? "#1e6b3a" : "#9fb0c8";
  }

  function addBadge(anchor, result, url) {
    if (!anchor || !anchor.parentNode) return;
    const badge = makeEl(
      "span",
      {
        display: "inline-block",
        marginLeft: "6px",
        padding: "1px 7px",
        borderRadius: "999px",
        background: "#b3261e",
        color: "#ffffff",
        fontSize: "11.5px",
        fontWeight: "700",
        cursor: "pointer",
        verticalAlign: "middle",
      },
      "CG: risky link",
    );
    badge.setAttribute("role", "button");
    badge.setAttribute("tabindex", "0");
    badge.setAttribute("title", "CG Shield flagged this link. Activate for details.");
    badge.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      if (!isActive() || !watchEnabled || resolveLink(anchor)?.href !== url) return;
      showLinkWarning({ url, result, newTab: true });
    });
    badge.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        badge.click();
      }
    });
    anchor.parentNode.insertBefore(badge, anchor.nextSibling);
    badgeAnchors.push({ badge, anchor });
    if (badgeAnchors.length > MAX_TRACKED_URLS) badgeAnchors.shift().badge.remove();
  }

  function rememberUrl(url) {
    if (watchedUrlSet.has(url)) {
      const index = watchedUrls.indexOf(url);
      if (index >= 0) watchedUrls.splice(index, 1);
    }
    watchedUrls.push(url);
    watchedUrlSet.add(url);
    while (watchedUrls.length > MAX_TRACKED_URLS) {
      const oldest = watchedUrls.shift();
      watchedUrlSet.delete(oldest);
    }
  }

  function collectAnchors(node, output) {
    if (!node || !node.querySelectorAll) return;
    if (node.nodeType === 1 && node.tagName === "A" && node.hasAttribute("href")) {
      output.push(node);
    }
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT);
    for (let i = 0; i < MAX_NODES_PER_FLUSH; i++) {
      const anchor = walker.nextNode();
      if (!anchor) break;
      if (anchor.matches('a[href^="http"]')) output.push(anchor);
      if (output.length >= MAX_NODES_PER_FLUSH) return;
    }
  }

  function flushPendingNodes() {
    flushTimer = null;
    if (!watchEnabled || !isActive()) {
      pendingNodes.length = 0;
      return;
    }
    const anchors = [];
    let remaining = MAX_NODES_PER_FLUSH;
    while (remaining-- && pendingNodes.length && anchors.length < MAX_NODES_PER_FLUSH) {
      const node = pendingNodes.shift();
      collectAnchors(node, anchors);
    }

    const seenThisFlush = new Set();
    let checked = 0;
    for (const anchor of anchors) {
      if (checked >= MAX_URLS_PER_FLUSH) break;
      if (!anchor.isConnected || document.hidden || !anchor.checkVisibility({checkVisibilityCSS:true, checkOpacity:true})) continue;
      const rect = anchor.getBoundingClientRect();
      if (!rect.width || !rect.height || rect.bottom <= 0 || rect.top >= innerHeight ||
          rect.right <= 0 || rect.left >= innerWidth) continue;
      if (checkedAnchors.has(anchor)) continue;
      let parsed;
      try {
        parsed = new URL(anchor.getAttribute("href"), location.href);
      } catch {
        continue;
      }
      if (parsed.protocol !== "http:" && parsed.protocol !== "https:") continue;
      if (parsed.origin === location.origin) continue;
      const url = parsed.href;
      if (url.length > 2000 || seenThisFlush.has(url) || watchedUrlSet.has(url)) continue;
      seenThisFlush.add(url);
      checkedAnchors.add(anchor);
      rememberUrl(url);
      checked += 1;

      sendMessage({ type: "CG_CHECK_LINK", url }).then((response) => {
        if (!watchEnabled || !isActive()) return;
        if (!response || response.ok !== true || !response.result) return;
        if (response.result.warning) {
          if (resolveLink(anchor)?.href === url) addBadge(anchor, response.result, url);
        }
      });
    }
  }

  function onMutations(mutations) {
    if (!watchEnabled || !isActive()) return;
    for (const mutation of mutations.slice(0, 120)) {
      for (const node of mutation.addedNodes) {
        if (pendingNodes.length >= 120) break;
        if (node && node.nodeType === 1) {
          pendingNodes.push(node);
        }
      }
    }
    if (!flushTimer && pendingNodes.length) {
      flushTimer = setTimeout(flushPendingNodes, FLUSH_DELAY_MS);
    }
  }

  function startLinkWatch() {
    if (!adapter || !adapter.newLinkWatch || watchEnabled) return;
    const root =
      document.querySelector('[data-testid="conversation-panel-messages"]') ||
      document.querySelector("#main");
    if (!root) {
      linkWatchButton.textContent = "Chat unavailable. Select text instead.";
      return;
    }
    watchEnabled = true;
    updateWatchButton();
    observer = new MutationObserver(onMutations);
    /* Filtered and bounded: only newly added element nodes are inspected. */
    observer.observe(root, { childList: true, subtree: true });
  }

  function ensureLinkWatchControl() {
    if (!adapter || !adapter.newLinkWatch || linkWatchControlHost) return;
    const { host, shadow } = makeShadowHost("cg-shield-watch-host");
    host.style.pointerEvents = "auto";
    host.style.inset = "auto";
    host.style.left = "12px";
    host.style.bottom = "12px";

    const button = makeEl(
      "button",
      {
        type: "button",
        background: "#ffffff",
        color: "#12233f",
        border: "1px solid #9fb0c8",
        borderRadius: "999px",
        minHeight: "40px",
        padding: "6px 14px",
        fontSize: "13px",
        fontWeight: "600",
        cursor: "pointer",
        boxShadow: "0 4px 14px rgba(6, 16, 34, 0.2)",
        fontFamily: '"Segoe UI", system-ui, -apple-system, Arial, sans-serif',
      },
      "CG link watch: off",
    );
    button.type = "button";
    button.setAttribute("aria-pressed", "false");
    button.setAttribute("title", "Checks only links in newly visible messages, for this page only. Never reads chat history or message text.");
    button.addEventListener("click", () => {
      if (watchEnabled) {
        stopLinkWatch();
      } else {
        startLinkWatch();
      }
    });
    shadow.appendChild(button);
    document.documentElement.appendChild(host);
    linkWatchControlHost = host;
    linkWatchButton = button;
    updateWatchButton();
  }

  function removeLinkWatchUi() {
    stopLinkWatch();
    if (linkWatchControlHost && linkWatchControlHost.parentNode) {
      linkWatchControlHost.parentNode.removeChild(linkWatchControlHost);
    }
    linkWatchControlHost = null;
    linkWatchButton = null;
  }

  /* ------------------------------------------------------------------ */
  /* Enable / disable lifecycle                                          */
  /* ------------------------------------------------------------------ */

  function enableAll() {
    if (active) return;
    active = true;
    document.addEventListener("click", onClick, true);
    document.addEventListener("auxclick", onAuxClick, true);
    if (adapter) {
      document.addEventListener("mouseup", onSelectionEnd, true);
      document.addEventListener("keyup", onSelectionEnd, true);
      window.addEventListener("scroll", hideSelectionButton, true);
      window.addEventListener("resize", hideSelectionButton, true);
      ensureLinkWatchControl();
    }
  }

  function disableAll() {
    if (!active) return;
    active = false;
    closeWarning({ restoreFocus: false });
    closeResultPanel(false);
    removeSelectionUi();
    removeLinkWatchUi();
    hideSelectionButton();
    document.removeEventListener("click", onClick, true);
    document.removeEventListener("auxclick", onAuxClick, true);
    document.removeEventListener("mouseup", onSelectionEnd, true);
    document.removeEventListener("keyup", onSelectionEnd, true);
    window.removeEventListener("scroll", hideSelectionButton, true);
    window.removeEventListener("resize", hideSelectionButton, true);
    allowedLinks.clear();
    pendingChecks.clear();
    watchedUrls.length = 0;
    watchedUrlSet.clear();
  }

  let generation = 0;
  if (location.href === chrome.runtime.getURL("welcome.html")) {
    document.querySelector("#skip").addEventListener("click", () => window.close());
    document.querySelector("#practice").addEventListener("click", () => {
      showLinkWarning({demo:true, result:{
        displayHost:"bank-login.example", warningLevel:"high",
        summary:"Practice example: a fake sign-in request. This is not a real destination.",
        findings:[{label:"Imitation sign-in", detail:"A familiar name does not prove who operates the site."}],
      }});
    });
    return;
  }
  async function readStateAndApply() {
    const request = ++generation;
    const access = await sendMessage({ type: "CG_GUARD_ACCESS" });
    if (request !== generation) return;
    const next = access.site ? SITE_ADAPTERS[location.hostname] : null;
    if (!access.ok || next !== adapter) disableAll();
    adapter = next;
    if (access.ok) enableAll();
  }

  try {
    chrome.storage.onChanged.addListener((changes, areaName) => {
      if (areaName !== "local") return;
      if (changes.enabled || changes.paused || changes.siteOrigins) {
        readStateAndApply();
      }
    });
    chrome.runtime.onMessage.addListener((message, sender, respond) => {
      if (message?.type === "CG_GUARD_STATUS" && sender.id === chrome.runtime.id) {
        respond({active:isActive(), origin:location.origin, site:Boolean(adapter)});
        return;
      }
      if (message?.type === "CG_RECHECK_ACCESS") readStateAndApply();
      if (message && message.type === "CG_DISABLE_SITE") {
        generation++;
        disableAll();
      }
    });
  } catch {
    /* storage access unavailable; script still works while the page lives */
  }

  /* Cleanup on navigation and when the page is hidden for good. */
  window.addEventListener("pagehide", () => {
    generation++;
    disableAll();
  });
  window.addEventListener("pageshow", readStateAndApply);

  readStateAndApply();
})();
