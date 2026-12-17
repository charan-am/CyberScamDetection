/**
 * Optional hosted-analysis helpers for the CyberGuardian extension.
 *
 * The extension is local by default. This module only runs when the user opens
 * the hosted panel, enters an HTTPS endpoint, reviews the exact JSON body and
 * ticks the consent box. It never disables TLS validation, never sends cookies
 * or credentials, never follows a redirect and never opens a returned link.
 */

const MAX_HOSTED_CHARS = 4000;
const REQUEST_TIMEOUT_MS = 20000;
const ALLOWED_KINDS = new Set(["sms", "whatsapp", "email", "url"]);

const PRIVATE_HOST_RE =
  /^(?:localhost$|127\.|0\.|10\.|192\.168\.|169\.254\.|172\.(?:1[6-9]|2\d|3[01])\.|\[)/i;

function validateHostedEndpoint(raw) {
  const value = typeof raw === "string" ? raw.trim() : "";
  if (!value) {
    return {
      ok: false,
      reason: "Enter the HTTPS address of your analysis service, for example https://api.example.com/v3/scan.",
    };
  }

  let url;
  try {
    url = new URL(value);
  } catch {
    return { ok: false, reason: "That is not a complete web address. Include https:// and the full path." };
  }

  if (url.protocol !== "https:") {
    return { ok: false, reason: "Only HTTPS endpoints are allowed. HTTP, loopback and file addresses are refused." };
  }
  if (url.username || url.password) {
    return { ok: false, reason: "Remove the username or password from the address. Do not put secrets in a URL." };
  }
  if (!url.hostname) {
    return { ok: false, reason: "The address has no host name." };
  }
  if (url.hash) {
    return { ok: false, reason: "Remove the # fragment. The endpoint must be a plain HTTPS URL." };
  }
  const host = url.hostname.replace(/\.$/, "");
  if (PRIVATE_HOST_RE.test(host) || host.endsWith(".local") || host.endsWith(".localhost")) {
    return {
      ok: false,
      reason: "Private, loopback and .local hosts are refused. Use a public HTTPS endpoint with a valid certificate.",
    };
  }
  if (url.pathname === "" || url.pathname === "/") {
    url.pathname = "/v3/scan";
  }

  return { ok: true, endpoint: url.toString() };
}

function buildHostedPayload(kind, text) {
  const cleanKind = ALLOWED_KINDS.has(kind) ? kind : "whatsapp";
  const raw = typeof text === "string" ? text : "";
  const body = raw.slice(0, MAX_HOSTED_CHARS);
  return {
    payload: {
      kind: cleanKind,
      text: body,
      consent_reputation: false,
    },
    truncated: raw.length > MAX_HOSTED_CHARS,
    characters: body.length,
  };
}

function describeHostedRequest(endpoint, payload) {
  const body = JSON.stringify(payload, null, 2);
  return [
    `POST ${endpoint}`,
    "Content-Type: application/json",
    "Cookies and credentials: omitted",
    "Redirects: refused",
    "",
    body,
  ].join("\n");
}

async function requestHostPermission(endpoint) {
  const permissions = globalThis.chrome && chrome.permissions;
  if (!permissions || typeof permissions.request !== "function") {
    return { ok: true, skipped: true };
  }
  const origin = `${new URL(endpoint).origin}/*`;
  try {
    if (globalThis.browser?.runtime?.getURL("").startsWith("moz-extension:")) {
      const api = globalThis.browser.permissions;
      const request = {origins:[origin]};
      if ("data_collection" in await api.getAll()) {
        request.data_collection = ["personalCommunications", "websiteContent"];
      }
      return await api.request(request) ? {ok:true, origin}
        : {ok:false, reason:"Permission declined. Nothing sent."};
    }
    if (typeof permissions.contains === "function") {
      const already = await permissions.contains({ origins: [origin] });
      if (already) {
        return { ok: true, origin };
      }
    }
    const granted = await permissions.request({ origins: [origin] });
    return granted
      ? { ok: true, origin }
      : { ok: false, reason: "Access to this endpoint was not granted, so nothing was sent." };
  } catch {
    return { ok: false, reason: "The browser could not grant access to this endpoint, so nothing was sent." };
  }
}

async function sendHosted(endpoint, payload, options) {
  const settings = options || {};
  const fetchImpl = settings.fetchImpl || globalThis.fetch;
  if (typeof fetchImpl !== "function") {
    throw new Error("This browser context cannot send a request.");
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  const externalSignal = settings.signal;
  let detachSignal = null;
  if (externalSignal && typeof externalSignal.addEventListener === "function") {
    if (externalSignal.aborted) {
      controller.abort();
    } else {
      const onAbort = () => controller.abort();
      externalSignal.addEventListener("abort", onAbort, { once: true });
      detachSignal = () => externalSignal.removeEventListener("abort", onAbort);
    }
  }
  try {
    controller.signal.throwIfAborted();
    const response = await fetchImpl(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      credentials: "omit",
      cache: "no-store",
      redirect: "error",
      referrerPolicy: "no-referrer",
      signal: controller.signal,
    });
    if (!response.ok) {
      let detail = "";
      try {
        const errorBody = await response.json();
        if (errorBody && typeof errorBody.detail === "string") {
          detail = ` ${errorBody.detail.slice(0, 200)}`;
        }
      } catch {
        detail = "";
      }
      throw new Error(`The service returned HTTP ${response.status}.${detail}`.trim());
    }
    return await response.json();
  } finally {
    clearTimeout(timer);
    if (detachSignal) detachSignal();
  }
}

function formatHostedResponse(result) {
  if (!result || typeof result !== "object") {
    return {
      summary: "The service returned an unexpected response. Treat it as unverified.",
      findings: [],
      actions: [],
      uncertainty: "",
      model: null,
    };
  }

  const indicators = Array.isArray(result.indicators) ? result.indicators : [];
  const findings = indicators
    .filter((item) => item && typeof item.label === "string")
    .map((item) => ({
      label: item.label,
      detail: typeof item.detail === "string" ? item.detail : "",
      severity: ["high", "medium", "low", "info"].includes(item.severity) ? item.severity : "info",
      evidence: Array.isArray(item.evidence) ? item.evidence.filter((value) => typeof value === "string") : [],
    }));

  let model = null;
  if (result.model && typeof result.model === "object") {
    model = {
      label: typeof result.model.label === "string" ? result.model.label : "",
      flagged: result.model.flagged === true,
    };
  }

  const actions = Array.isArray(result.safety_actions)
    ? result.safety_actions.filter((item) => typeof item === "string")
    : [];
  const uncertainty =
    result.uncertainty && typeof result.uncertainty.summary === "string"
      ? result.uncertainty.summary
      : "";

  const summary =
    findings.length === 0
      ? "The hosted service returned no rule indicators. That is not proof of safety."
      : "The hosted service returned the rule indicators below. A rule match is a warning sign, not proof of fraud.";

  return { summary, findings, actions, uncertainty, model };
}

export {
  MAX_HOSTED_CHARS,
  buildHostedPayload,
  describeHostedRequest,
  formatHostedResponse,
  requestHostPermission,
  sendHosted,
  validateHostedEndpoint,
};
