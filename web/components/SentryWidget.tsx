"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { CgLogo } from "@/components/CgLogo";
import { LanguageSelect } from "@/components/LanguageSelect";
import {
  ApiError,
  askAssistant,
  type AssistantAction,
  type AssistantReply,
  type AssistantSource,
} from "@/lib/api";
import {
  assistantActionKey,
  languageVoiceName,
  makeSessionId,
  normaliseAssistantReply,
  plainText,
  safeActions,
  safeSources,
  speechLanguageTag,
  speechTextFor,
} from "@/lib/assistant";

type Message =
  | { id: string; role: "user"; text: string }
  | { id: string; role: "assistant"; reply: AssistantReply };

const SUGGESTIONS = [
  "Someone took money from my bank account.",
  "I received a suspicious WhatsApp message.",
  "Someone asked for my OTP.",
  "I clicked an unknown link.",
  "Someone threatened me with digital arrest.",
  "How can I report cybercrime?",
];

let nextId = 1;
function makeId() {
  return `m${nextId++}`;
}

function ActionLink({ action }: { action: AssistantAction }) {
  if (action.kind === "internal") {
    return (
      <Link className="sentry-action-btn" href={action.href}>
        {action.label}
      </Link>
    );
  }
  if (action.kind === "external") {
    return (
      <a
        className="sentry-action-btn"
        href={action.href}
        target="_blank"
        rel="noopener noreferrer"
      >
        {action.label}
      </a>
    );
  }
  return (
    <a className="sentry-action-btn" href={action.href}>
      {action.label}
    </a>
  );
}

function SourceItem({ source }: { source: AssistantSource }) {
  const isTel = source.url.startsWith("tel:");
  return (
    <li>
      <a
        href={source.url}
        {...(isTel ? {} : { target: "_blank", rel: "noopener noreferrer" })}
      >
        {source.name}
      </a>
      {source.note ? <span> — {source.note}</span> : null}
    </li>
  );
}

export function SentryWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [consent, setConsent] = useState(false);
  const [sessionId, setSessionId] = useState(makeSessionId);
  const [voiceNote, setVoiceNote] = useState("");
  const [speaking, setSpeaking] = useState(false);

  const launcherRef = useRef<HTMLButtonElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const scrollRef = useRef<HTMLDivElement | null>(null);
  const busyRef = useRef(false);
  const requestRef = useRef(0);
  const speechRef = useRef(0);

  const externalConfigured = messages.some(
    (message) => message.role === "assistant" && message.reply.external_ai_configured,
  );
  const lastAssistantId = [...messages]
    .reverse()
    .find((message) => message.role === "assistant")?.id;

  useEffect(() => {
    const onChange = () => {
      stopSpeaking();
    };
    window.addEventListener("cg-language-change", onChange);
    return () => {
      window.removeEventListener("cg-language-change", onChange);
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
    // stopSpeaking only touches stable state setters and the speech API.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!open) return;
    const timer = window.setTimeout(() => inputRef.current?.focus(), 80);
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        stopSpeaking();
        setOpen(false);
        launcherRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("keydown", onKey);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, busy, error, open]);

  function cancelSpeech() {
    speechRef.current += 1;
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }

  function stopSpeaking() {
    cancelSpeech();
    setVoiceNote("");
  }

  function speak(text: string, language: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      setVoiceNote("This browser does not provide a speech engine.");
      return;
    }
    const speech = window.speechSynthesis;
    const tag = speechLanguageTag(language);
    const base = tag.split("-")[0].toLowerCase();
    const voices = speech.getVoices();
    const voice =
      voices.find((item) => item.lang.toLowerCase() === tag.toLowerCase()) ??
      voices.find((item) => item.lang.toLowerCase().split("-")[0] === base);
    if (!voice) {
      const label = languageVoiceName(language);
      setVoiceNote(
        language === "en"
          ? "No English voice is installed in this browser. Read aloud is not available here."
          : `No ${label} voice is installed in this browser. Read aloud is not available for ${label} here.`,
      );
      return;
    }
    cancelSpeech();
    setVoiceNote("");
    const speechSeq = ++speechRef.current;
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = voice.lang || tag;
    utterance.voice = voice;
    utterance.rate = 0.96;
    utterance.onend = () => {
      if (speechSeq === speechRef.current) setSpeaking(false);
    };
    utterance.onerror = () => {
      if (speechSeq === speechRef.current) setSpeaking(false);
    };
    setSpeaking(true);
    speech.speak(utterance);
  }

  async function ask(value?: string) {
    if (busyRef.current) return;
    const question = (value ?? input).trim();
    if (!question) {
      setError("Type a question first. Nothing was sent anywhere.");
      inputRef.current?.focus();
      return;
    }
    const seq = requestRef.current + 1;
    requestRef.current = seq;
    busyRef.current = true;
    setBusy(true);
    setError("");
    setInput("");
    setMessages((current) => [
      ...current.slice(-39),
      { id: makeId(), role: "user", text: question },
    ]);
    try {
      const raw = await askAssistant(question, {
        sessionId,
        externalAiConsent: consent && externalConfigured,
      });
      if (seq !== requestRef.current) return;
      const reply = normaliseAssistantReply(raw);
      setMessages((current) => [
        ...current.slice(-39),
        { id: makeId(), role: "assistant", reply },
      ]);
    } catch (caught) {
      if (seq !== requestRef.current) return;
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Sentry could not answer. Nothing was sent anywhere else.",
      );
      // Put the question back so it can be edited or retried.
      setInput((current) => current || question);
    } finally {
      if (seq === requestRef.current) {
        busyRef.current = false;
        setBusy(false);
      }
    }
  }

  function resetConversation() {
    const previous = sessionId;
    requestRef.current += 1;
    busyRef.current = false;
    setBusy(false);
    stopSpeaking();
    setMessages([]);
    setInput("");
    setError("");
    setVoiceNote("");
    setConsent(false);
    const next = makeSessionId();
    setSessionId(next);
    // Best-effort server-side reset of the old routing context. The local
    // transcript is cleared immediately even if this request cannot complete.
    if (previous) {
      void askAssistant("", { sessionId: previous, reset: true }).catch(() => undefined);
    }
    window.setTimeout(() => inputRef.current?.focus(), 0);
  }

  function closePanel() {
    stopSpeaking();
    setOpen(false);
    launcherRef.current?.focus();
  }

  return (
    <>
      <button
        ref={launcherRef}
        type="button"
        className={`sentry-launcher ${open ? "is-open" : ""}`}
        aria-expanded={open}
        aria-controls="sentry-panel"
        onClick={() => setOpen((value) => !value)}
      >
        <span className="sentry-launcher-mark">
          <CgLogo size={38} />
        </span>
        <span className="sentry-launcher-label">Ask CG</span>
      </button>

      {open ? (
        <section
          id="sentry-panel"
          className="sentry-panel"
          role="dialog"
          aria-label="Sentry, your cyber safety assistant"
        >
          <header className="sentry-head">
            <div className="sentry-identity">
              <span className="sentry-avatar">
                <CgLogo size={38} />
              </span>
              <div>
                <strong>Sentry</strong>
                <span>Your cyber safety assistant.</span>
              </div>
            </div>
            <div className="sentry-head-actions">
              <button
                type="button"
                className="icon-btn"
                onClick={resetConversation}
                aria-label="Reset conversation"
                title="Reset conversation"
              >
                ↺
              </button>
              <button
                type="button"
                className="icon-btn"
                onClick={closePanel}
                aria-label="Close Sentry"
                title="Close"
              >
                ×
              </button>
            </div>
          </header>

          <div className="sentry-tools">
            <span className="sentry-honest">Curated knowledge · not a general chatbot</span>
            <LanguageSelect compact />
          </div>

          <div className="sentry-log" ref={scrollRef}>
            <div className="sentry-bubble assistant">
              <p>
                I’m Sentry. Ask me what happened and I’ll give you short steps and
                official links. I cannot recover money, file a complaint for you or
                act as a human expert.
              </p>
              <p className="sentry-warning">
                Never paste an OTP, PIN, CVV, card number or password.
              </p>
              <p className="sentry-lang-note">
                Curated guidance in English, with machine-drafted Kannada and Hindi
                (not reviewed by a native speaker). Questions go to our Vercel
                service in memory; raw messages are not stored with the chat.
              </p>
              <details>
                <summary>General safety steps · ಕನ್ನಡ (draft)</summary>
                <p>Stop payments. Verify through the official app. Call 1930 in India if money has moved. Keep evidence.</p>
                <p lang="kn">ಹಣ ಕಳುಹಿಸಬೇಡಿ. ಅಧಿಕೃತ ಆ್ಯಪ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ. ಹಣ ಕಳೆದುಕೊಂಡರೆ 1930 ಗೆ ಕರೆ ಮಾಡಿ. ಸಾಕ್ಷ್ಯಗಳನ್ನು ಉಳಿಸಿ.</p>
              </details>
            </div>

            {messages.length === 0 ? (
              <div className="sentry-suggestions">
                <p>Start with one of these:</p>
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => void ask(suggestion)}
                    disabled={busy}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            ) : null}

            {messages.map((message) => {
              if (message.role === "user") {
                return (
                  <div key={message.id} className="sentry-bubble user">
                    <p>{message.text}</p>
                  </div>
                );
              }
              const reply = message.reply;
              const steps = reply.steps.filter((step) => Boolean(step));
              const sources = safeSources(reply.sources);
              const actions = safeActions(reply.actions);
              const quickReplies = reply.quick_replies;
              const showQuickReplies =
                message.id === lastAssistantId && quickReplies.length > 0;
              return (
                <div key={message.id} className="sentry-bubble assistant">
                  <p className="sentry-answer">{plainText(reply.answer)}</p>
                  {steps.length > 0 ? (
                    <ol>
                      {steps.map((step, index) => (
                        <li key={`${index}-${step}`}>{step}</li>
                      ))}
                    </ol>
                  ) : null}

                  {actions.length > 0 ? (
                    <div className="sentry-message-actions">
                      {actions.map((action) => (
                        <ActionLink key={assistantActionKey(action)} action={action} />
                      ))}
                    </div>
                  ) : null}

                  <div className="sentry-bubble-actions">
                    <button
                      type="button"
                      className="link-btn"
                      onClick={() =>
                        speak(
                          speechTextFor(reply.answer, steps),
                          reply.language,
                        )
                      }
                    >
                      Read aloud
                    </button>
                    {" "}
                    {sources.length > 0 ? (
                      <details className="sentry-more">
                        <summary>Read more: official sources</summary>
                        <ul>
                          {sources.map((source) => (
                            <SourceItem
                              key={`${source.name}-${source.url}`}
                              source={source}
                            />
                          ))}
                        </ul>
                      </details>
                    ) : null}
                  </div>

                  {reply.note ? (
                    <p className="sentry-note">{reply.note}</p>
                  ) : null}

                  {showQuickReplies ? (
                    <div className="sentry-quick" aria-label="Suggested follow-ups">
                      {quickReplies.map((quick) => (
                        <button
                          key={quick}
                          type="button"
                          onClick={() => void ask(quick)}
                          disabled={busy}
                        >
                          {quick}
                        </button>
                      ))}
                    </div>
                  ) : null}
                </div>
              );
            })}

            {busy ? (
              <div className="sentry-bubble assistant sentry-thinking" role="status">
                <span className="thinking-ring" aria-hidden="true" />
                Looking up the guidance…
              </div>
            ) : null}

            {error ? (
              <div className="sentry-bubble assistant sentry-error" role="alert">
                {error}
              </div>
            ) : null}
          </div>

          <div className="sentry-foot">
            {externalConfigured ? (
              <label className="sentry-consent">
                <input
                  type="checkbox"
                  checked={consent}
                  disabled={busy}
                  onChange={(event) => setConsent(event.target.checked)}
                />
                <span>
                  Allow the configured external AI for unmatched, non-sensitive
                  questions. Never include OTPs, passwords or links.
                </span>
              </label>
            ) : null}
            {voiceNote ? (
              <p className="sentry-voice-note" role="status">
                {voiceNote}
              </p>
            ) : null}
            {speaking ? (
              <button type="button" className="link-btn" onClick={stopSpeaking}>
                Stop speaking
              </button>
            ) : null}
            <form
              className="sentry-form"
              onSubmit={(event) => {
                event.preventDefault();
                void ask();
              }}
            >
              <label className="sr-only" htmlFor="sentry-input">
                Ask Sentry a question
              </label>
              <textarea
                id="sentry-input"
                ref={inputRef}
                value={input}
                rows={2}
                maxLength={1000}
                onChange={(event) => {
                  setInput(event.target.value);
                  setError("");
                }}
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault();
                    void ask();
                  }
                }}
                placeholder="Ask about a call, message, link or payment…"
                autoComplete="off"
              />
              <button
                type="submit"
                className="btn btn-primary btn-small"
                disabled={busy || !input.trim()}
              >
                Send
              </button>
            </form>
            <p className="sentry-disclaimer">
              General guidance only. For money already moved, call 1930 now.
            </p>
          </div>
        </section>
      ) : null}
    </>
  );
}
