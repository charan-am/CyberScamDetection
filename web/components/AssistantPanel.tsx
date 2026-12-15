"use client";

import { useState } from "react";
import { ApiError, askAssistant, type AssistantReply } from "@/lib/api";

const EXAMPLES = [
  "I shared an OTP, what should I do?",
  "Is a UPI collect request safe?",
  "Someone asked me to install AnyDesk. Is that a scam?",
];

export function AssistantPanel() {
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<AssistantReply | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function ask() {
    const value = question.trim();
    if (!value) {
      setError("Type a question first. Nothing was sent anywhere.");
      setReply(null);
      return;
    }
    setBusy(true);
    setError("");
    try {
      setReply(await askAssistant(value));
    } catch (caught) {
      setReply(null);
      setError(
        caught instanceof ApiError
          ? caught.message
          : "The assistant could not answer. Nothing was sent anywhere else.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card mt-lg" aria-labelledby="assistant-title">
      <p className="eyebrow" style={{ marginBottom: 4 }}>
        CyberGuardian assistant
      </p>
      <h3 id="assistant-title">Ask about something that happened</h3>
      <p className="small muted">
        Answers come from this project&apos;s bundled safety knowledge base. No
        external AI service is used, and the question is not stored.
      </p>

      <label className="field-label mt" htmlFor="assistant-question">
        Your question
      </label>
      <textarea
        id="assistant-question"
        className="textarea"
        maxLength={1000}
        value={question}
        onChange={(event) => {
          setQuestion(event.target.value);
          setReply(null);
          setError("");
        }}
        placeholder="For example: I shared an OTP with a caller. What should I do first?"
      />

      <div className="btn-row mt">
        <button
          type="button"
          className="btn btn-primary"
          onClick={ask}
          disabled={busy || !question.trim()}
        >
          {busy ? "Looking up the guidance…" : "Ask CyberGuardian"}
        </button>
        <button
          type="button"
          className="btn"
          onClick={() => {
            setQuestion("");
            setReply(null);
            setError("");
          }}
          disabled={busy}
        >
          Clear
        </button>
      </div>

      <p className="small muted" style={{ marginTop: 10 }}>
        Try one of these:
      </p>
      <div className="btn-row">
        {EXAMPLES.map((example) => (
          <button
            key={example}
            type="button"
            className="btn btn-small"
            onClick={() => {
              setQuestion(example);
              setReply(null);
              setError("");
            }}
          >
            {example}
          </button>
        ))}
      </div>

      {error ? (
        <p className="callout warn small" role="alert" style={{ marginTop: 12 }}>
          {error}
        </p>
      ) : null}

      {reply ? (
        <div className="mt" aria-live="polite">
          <div className="callout good">
            <strong>What to do</strong>
            <p>{reply.answer}</p>
          </div>
          {reply.steps.length > 0 ? (
            <>
              <h4 style={{ marginBottom: 6 }}>Next steps</h4>
              <ol>
                {reply.steps.map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            </>
          ) : null}
          {reply.sources.length > 0 ? (
            <>
              <h4 style={{ marginBottom: 6 }}>Official sources</h4>
              <ul>
                {reply.sources.map((source) => (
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
                    {source.url.startsWith("tel:") ? ` — ${source.url.replace("tel:", "call ")}` : ""}
                    {source.note ? ` — ${source.note}` : ""}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
          <p className="small muted">
            Local knowledge version {reply.knowledge_version}. This is general
            guidance, not a verdict on any person or a substitute for official help.
          </p>
        </div>
      ) : null}
    </div>
  );
}
