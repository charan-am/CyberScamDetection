import type { MessageKind, ScanResult } from "./types";

/**
 * Browser requests go to the same origin under /pyapi and Next rewrites them to
 * the Python API. NEXT_PUBLIC_API_BASE is only for unusual deployments that
 * choose to expose the API origin directly (CORS then applies).
 */
const BASE = (process.env.NEXT_PUBLIC_API_BASE || "/pyapi").replace(/\/$/, "");
const TIMEOUT_MS = 25_000;

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(`${BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller.signal,
      cache: "no-store",
      credentials: "omit",
    });
    if (!response.ok) {
      let detail = "The analysis service could not complete this request.";
      try {
        const data = (await response.json()) as { detail?: string };
        if (data && typeof data.detail === "string") {
          detail = data.detail;
        }
      } catch {
        // Keep the generic message.
      }
      throw new ApiError(detail, response.status);
    }
    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError(
        "The request timed out. Nothing was retried automatically.",
        0,
      );
    }
    throw new ApiError(
      "The analysis service is unreachable. Check your connection and try again.",
      0,
    );
  } finally {
    clearTimeout(timer);
  }
}

export function scanMessage(
  kind: MessageKind,
  text: string,
): Promise<ScanResult> {
  return postJson<ScanResult>("/v3/scan", {
    kind,
    text,
    consent_reputation: false,
  });
}

export function scanUrl(url: string): Promise<ScanResult> {
  return postJson<ScanResult>("/v3/scan", {
    kind: "url",
    text: url,
    consent_reputation: false,
  });
}

export function scanQrPayload(
  payload: string,
  consentReputation = false,
): Promise<ScanResult> {
  return postJson<ScanResult>("/v3/qr-text", {
    payload,
    consent_reputation: consentReputation,
  });
}

export interface AssistantSource {
  name: string;
  url: string;
  note: string;
}

export interface AssistantAction {
  label: string;
  href: string;
  kind: string;
}

export interface AssistantContext {
  last_topic?: string;
  last_intent?: string;
  pending_topic?: string;
  channel?: string;
  introduced?: boolean;
  language?: string;
  turns?: number;
}

export interface AssistantReply {
  answer: string;
  steps: string[];
  sources: AssistantSource[];
  matched_topic: string;
  match_quality: string;
  note: string;
  injection_detected: boolean;
  external_ai_used: boolean;
  external_ai_configured: boolean;
  knowledge_version: string;
  actions: AssistantAction[];
  quick_replies: string[];
  context: AssistantContext;
  language: string;
  session_id: string;
}

export interface AssistantRequestOptions {
  /** Opaque client-generated id used for bounded in-memory follow-up context. */
  sessionId?: string;
  /** Ask the server to forget this session's routing context instead of answering. */
  reset?: boolean;
  /** Explicit per-request consent for optional external AI on unmatched questions. */
  externalAiConsent?: boolean;
}

/**
 * Call the assistant. Only the question, opaque session id and explicit flags
 * are sent; nothing is retried automatically and no cookies are attached.
 */
export function askAssistant(
  question: string,
  options: AssistantRequestOptions = {},
): Promise<AssistantReply> {
  const body: Record<string, unknown> = { question };
  if (options.sessionId) body.session_id = options.sessionId;
  if (options.reset) body.reset = true;
  if (options.externalAiConsent) body.external_ai_consent = true;
  return postJson<AssistantReply>("/v3/assistant", body);
}
