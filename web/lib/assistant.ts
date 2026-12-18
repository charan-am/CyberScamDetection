import type {
  AssistantAction,
  AssistantContext,
  AssistantReply,
  AssistantSource,
} from "./api";

/**
 * Presentation helpers for assistant replies. Everything here is pure and
 * conservative: text is rendered as plain text (never HTML), links are limited
 * to in-app routes, HTTPS and tel:, and empty fields are dropped before render.
 */

const CONTROL_RE = /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g;
const FENCE_RE = /```[A-Za-z0-9_-]*\s*|\s*```/g;
const LINK_RE = /\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g;
const INLINE_CODE_RE = /`([^`]*)`/g;
const BOLD_RE = /(\*\*|__)(.+?)\1/g;
const STAR_EM_RE = /(?<![\w*])\*(?!\s)([^*\n]+?)\*(?![\w*])/g;
const HEADING_RE = /^[ \t]{0,3}#{1,6}[ \t]*/gm;
const BULLET_RE = /^[ \t]*[-*+\u2022][ \t]+/gm;
const MULTI_SPACE_RE = /[ \t]+/g;
const BLANK_LINES_RE = /\n{3,}/g;

/**
 * Convert Markdown-ish provider or knowledge-base text into clean plain text.
 * Newlines are preserved so short paragraphs stay readable.
 */
export function plainText(value: unknown, maxChars = 8000): string {
  if (typeof value !== "string") return "";
  let text = value.replace(/\r\n?/g, "\n").replace(CONTROL_RE, " ");
  text = text.replace(FENCE_RE, "");
  text = text.replace(LINK_RE, "$1 ($2)");
  text = text.replace(INLINE_CODE_RE, "$1");
  text = text.replace(BOLD_RE, "$2");
  text = text.replace(STAR_EM_RE, "$1");
  text = text.replace(HEADING_RE, "");
  text = text.replace(BULLET_RE, "\u2022 ");
  text = text.replace(MULTI_SPACE_RE, " ");
  text = text
    .split("\n")
    .map((line) => line.trim())
    .join("\n");
  text = text.replace(BLANK_LINES_RE, "\n\n").trim();
  if (text.length > maxChars) {
    return `${text.slice(0, maxChars - 1).trimEnd()}\u2026`;
  }
  return text;
}

function cleanLine(value: unknown, maxChars: number): string {
  if (typeof value !== "string") return "";
  const text = value
    .replace(CONTROL_RE, " ")
    .replace(/\s+/g, " ")
    .trim();
  return text.length > maxChars ? text.slice(0, maxChars) : text;
}

export function cleanSteps(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  const steps: string[] = [];
  for (const item of value) {
    const text = plainText(item, 2000);
    if (!text || steps.includes(text)) continue;
    steps.push(text);
    if (steps.length >= 8) break;
  }
  return steps;
}

function isSafeHttpsUrl(value: string): boolean {
  if (!value.startsWith("https://") || value.length > 600) return false;
  if (/[\s<>"']/.test(value)) return false;
  try {
    return new URL(value).protocol === "https:";
  } catch {
    return false;
  }
}

function isSafeTel(value: string): boolean {
  return /^tel:\+?[0-9-]{3,20}$/.test(value);
}

function isSafeInternalHref(value: string): boolean {
  return (
    value.startsWith("/") &&
    !value.startsWith("//") &&
    value.length <= 300 &&
    !/[\\\s<>"']/.test(value)
  );
}

export function safeSources(value: unknown): AssistantSource[] {
  if (!Array.isArray(value)) return [];
  const sources: AssistantSource[] = [];
  const seen = new Set<string>();
  for (const item of value) {
    if (!item || typeof item !== "object") continue;
    const raw = item as { name?: unknown; url?: unknown; note?: unknown };
    const url = typeof raw.url === "string" ? raw.url.trim() : "";
    if (!isSafeHttpsUrl(url) && !isSafeTel(url)) continue;
    const key = `${typeof raw.name === "string" ? raw.name.trim() : ""}|${url}`;
    if (seen.has(key)) continue;
    seen.add(key);
    let name = cleanLine(raw.name, 160);
    if (!name) {
      name = url.startsWith("tel:") ? `Call ${url.slice(4)}` : url;
    }
    sources.push({ name, url, note: cleanLine(raw.note, 320) });
    if (sources.length >= 6) break;
  }
  return sources;
}

export function safeActions(value: unknown): AssistantAction[] {
  if (!Array.isArray(value)) return [];
  const actions: AssistantAction[] = [];
  const seen = new Set<string>();
  for (const item of value) {
    if (!item || typeof item !== "object") continue;
    const raw = item as { label?: unknown; href?: unknown; kind?: unknown };
    const href = typeof raw.href === "string" ? raw.href.trim() : "";
    const label = cleanLine(raw.label, 80);
    if (!label || !href) continue;
    const key = `${label}|${href}`;
    if (seen.has(key)) continue;
    let kind = "";
    if (isSafeInternalHref(href)) kind = "internal";
    else if (isSafeHttpsUrl(href)) kind = "external";
    else if (isSafeTel(href)) kind = "tel";
    if (!kind) continue;
    seen.add(key);
    actions.push({ label, href, kind });
    if (actions.length >= 5) break;
  }
  return actions;
}

export function cleanQuickReplies(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  const replies: string[] = [];
  for (const item of value) {
    const text = cleanLine(item, 160);
    if (!text || replies.includes(text)) continue;
    replies.push(text);
    if (replies.length >= 6) break;
  }
  return replies;
}

function safeContext(value: unknown): AssistantContext {
  if (!value || typeof value !== "object" || Array.isArray(value)) return {};
  const raw = value as Record<string, unknown>;
  return {
    last_topic: typeof raw.last_topic === "string" ? raw.last_topic : "",
    last_intent: typeof raw.last_intent === "string" ? raw.last_intent : "",
    pending_topic: typeof raw.pending_topic === "string" ? raw.pending_topic : "",
    channel: typeof raw.channel === "string" ? raw.channel : "",
    introduced: raw.introduced === true,
    language: raw.language === "kn" || raw.language === "hi" ? raw.language : "en",
    turns: typeof raw.turns === "number" ? Math.max(0, Math.min(20, Math.round(raw.turns))) : 0,
  };
}

/** Defensive normalisation for replies from any API deployment version. */
export function normaliseAssistantReply(value: unknown): AssistantReply {
  const raw = (value && typeof value === "object" ? value : {}) as Partial<AssistantReply>;
  const answer = plainText(raw.answer);
  return {
    answer: answer || "I could not read the answer. Please try again.",
    steps: cleanSteps(raw.steps),
    sources: safeSources(raw.sources),
    matched_topic: typeof raw.matched_topic === "string" ? raw.matched_topic : "",
    match_quality: typeof raw.match_quality === "string" ? raw.match_quality : "",
    note: plainText(raw.note, 1600),
    injection_detected: raw.injection_detected === true,
    external_ai_used: raw.external_ai_used === true,
    external_ai_configured: raw.external_ai_configured === true,
    knowledge_version:
      typeof raw.knowledge_version === "string" ? raw.knowledge_version : "",
    actions: safeActions(raw.actions),
    quick_replies: cleanQuickReplies(raw.quick_replies),
    context: safeContext(raw.context),
    language: raw.language === "kn" || raw.language === "hi" ? raw.language : "en",
    session_id: typeof raw.session_id === "string" ? raw.session_id : "",
  };
}

export function makeSessionId(): string {
  const bytes = new Uint8Array(12);
  try {
    if (typeof crypto === "undefined" || typeof crypto.getRandomValues !== "function") {
      throw new Error("crypto unavailable");
    }
    crypto.getRandomValues(bytes);
  } catch {
    for (let index = 0; index < bytes.length; index += 1) {
      bytes[index] = Math.floor(Math.random() * 256);
    }
  }
  const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0")).join("");
  return `cg-${hex}`;
}

export function speechLanguageTag(language: string): string {
  if (language === "kn") return "kn-IN";
  if (language === "hi") return "hi-IN";
  return "en-IN";
}

export function languageVoiceName(language: string): string {
  if (language === "kn") return "Kannada";
  if (language === "hi") return "Hindi";
  return "English";
}

export function speechTextFor(answer: string, steps: string[]): string {
  return plainText([answer, ...steps].filter(Boolean).join(". "), 4000);
}

export function assistantActionKey(action: AssistantAction): string {
  return `${action.label}|${action.href}`;
}
