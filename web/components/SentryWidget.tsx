"use client";

import { useEffect, useRef, useState } from "react";
import { CgLogo } from "@/components/CgLogo";
import { LanguageSelect, readSiteLanguage, type SiteLanguage } from "@/components/LanguageSelect";
import { ApiError, askAssistant, type AssistantReply } from "@/lib/api";
import { LANGUAGE_CODES } from "@/lib/videos";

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

export function SentryWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [language, setLanguage] = useState<SiteLanguage>("English");
  const [voiceNote, setVoiceNote] = useState("");
  const [speaking, setSpeaking] = useState(false);

  const launcherRef = useRef<HTMLButtonElement | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const scrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    setLanguage(readSiteLanguage());
    const onChange = (event: Event) => {
      const detail = (event as CustomEvent<string>).detail;
      if (detail === "English" || detail === "Kannada" || detail === "Hindi") {
        setLanguage(detail);
        setVoiceNote("");
        stopSpeaking();
      }
    };
    window.addEventListener("cg-language-change", onChange);
    return () => window.removeEventListener("cg-language-change", onChange);
  }, []);

  useEffect(() => {
    if (!open) return;
    const timer = window.setTimeout(() => inputRef.current?.focus(), 80);
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
        launcherRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, busy, error]);

  function stopSpeaking() {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }

  function speak(text: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      setVoiceNote("This browser does not provide a speech engine.");
      return;
    }
    // The local knowledge base is written in English. Reading English text with
    // a Kannada or Hindi voice would be unintelligible, so read-aloud always
    // uses an English voice and says so when another language is selected.
    const code = LANGUAGE_CODES.English;
    const voices = window.speechSynthesis.getVoices();
    const voice =
      voices.find((item) => item.lang.toLowerCase() === "en-in") ??
      voices.find((item) => item.lang.toLowerCase().startsWith("en"));
    if (!voice) {
      setVoiceNote(
        "No English voice is installed in this browser. Read aloud is not available here.",
      );
      return;
    }
    setVoiceNote(
      language === "English"
        ? ""
        : `Sentry's answers are written in English, so read aloud uses an English voice. ${language} is available for the awareness videos.`,
    );
    stopSpeaking();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = code;
    utterance.voice = voice;
    utterance.rate = 0.96;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  async function ask(value?: string) {
    const question = (value ?? input).trim();
    if (!question) {
      setError("Type a question first. Nothing was sent anywhere.");
      return;
    }
    setError("");
    setInput("");
    setMessages((current) => [
      ...current.slice(-37),
      { id: makeId(), role: "user", text: question },
    ]);
    setBusy(true);
    try {
      const reply = await askAssistant(question);
      setMessages((current) => [
        ...current.slice(-37),
        { id: makeId(), role: "assistant", reply },
      ]);
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Sentry could not answer. Nothing was sent anywhere else.",
      );
    } finally {
      setBusy(false);
    }
  }

  function reset() {
    stopSpeaking();
    setMessages([]);
    setInput("");
    setError("");
    setVoiceNote("");
    inputRef.current?.focus();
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
                onClick={reset}
                aria-label="Reset conversation"
                title="Reset conversation"
              >
                ↺
              </button>
              <button
                type="button"
                className="icon-btn"
                onClick={() => {
                  setOpen(false);
                  launcherRef.current?.focus();
                }}
                aria-label="Close Sentry"
                title="Close"
              >
                ×
              </button>
            </div>
          </header>

          <div className="sentry-tools">
            <span className="sentry-honest">Local knowledge · not a generative AI</span>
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
                Ask CG uses curated English answers. Sending a question shares it with our Vercel service.
              </p>
              <details>
                <summary>Offline steps · ಕನ್ನಡ (draft)</summary>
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
                    onClick={() => ask(suggestion)}
                    disabled={busy}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            ) : null}

            {messages.map((message) =>
              message.role === "user" ? (
                <div key={message.id} className="sentry-bubble user">
                  <p>{message.text}</p>
                </div>
              ) : (
                <div key={message.id} className="sentry-bubble assistant">
                  <p>{message.reply.answer}</p>
                  {message.reply.steps.length > 0 ? (
                    <ol>
                      {message.reply.steps.map((step) => (
                        <li key={step}>{step}</li>
                      ))}
                    </ol>
                  ) : null}

                  <div className="sentry-bubble-actions">
                    <button
                      type="button"
                      className="link-btn"
                      onClick={() =>
                        speak(
                          [
                            message.reply.answer,
                            ...message.reply.steps.map(
                              (step, index) => `Step ${index + 1}. ${step}`,
                            ),
                          ].join(" "),
                        )
                      }
                    >
                      Read aloud
                    </button>
                    {message.reply.sources.length > 0 ? (
                      <details className="sentry-more">
                        <summary>Read more: official sources</summary>
                        <ul>
                          {message.reply.sources.map((source) => (
                            <li key={`${source.name}-${source.url}`}>
                              {source.url.startsWith("http") ? (
                                <a
                                  href={source.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                >
                                  {source.name}
                                </a>
                              ) : (
                                <b>{source.name}</b>
                              )}
                              {source.url.startsWith("tel:")
                                ? ` — ${source.url.replace("tel:", "call ")}`
                                : ""}
                              {source.note ? ` — ${source.note}` : ""}
                            </li>
                          ))}
                        </ul>
                      </details>
                    ) : null}
                  </div>

                  {message.reply.note ? (
                    <p className="sentry-note">{message.reply.note}</p>
                  ) : null}
                </div>
              ),
            )}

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
              <input
                id="sentry-input"
                ref={inputRef}
                value={input}
                maxLength={1000}
                onChange={(event) => {
                  setInput(event.target.value);
                  setError("");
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
