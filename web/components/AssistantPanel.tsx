"use client";

import { useState } from "react";
import {
  ApiError,
  askAssistant,
  type AssistantAction,
  type AssistantReply,
  type AssistantSource,
} from "@/lib/api";
import {
  cleanSteps,
  makeSessionId,
  normaliseAssistantReply,
  plainText,
  safeActions,
  safeSources,
} from "@/lib/assistant";

const EXAMPLES = [
  "I shared an OTP, what should I do?",
  "Is a UPI collect request safe?",
  "Someone asked me to install AnyDesk. Is that a scam?",
];

function PanelAction({ action }: { action: AssistantAction }) {
  if (action.kind === "internal") {
    return (
      <a className="btn btn-small" href={action.href}>
        {action.label}
      </a>
    );
  }
  if (action.kind === "external") {
    return (
      <a
        className="btn btn-small"
        href={action.href}
        target="_blank"
        rel="noopener noreferrer"
      >
        {action.label}
      </a>
    );
  }
  return (
    <a className="btn btn-small" href={action.href}>
      {action.label}
    </a>
  );
}

function PanelSource({ source }: { source: AssistantSource }) {
  return (
    <li>
      <a
        href={source.url}
        {...(source.url.startsWith("tel:")
          ? {}
          : { target: "_blank", rel: "noopener noreferrer" })}
      >
        {source.name}
      </a>
      {source.note ? ` — ${source.note}` : ""}
    </li>
  );
}

export function AssistantPanel() {
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<AssistantReply | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [sessionId, setSessionId] = useState(makeSessionId);

  async function ask(value = question) {
    if (busy) return;
    const text = value.trim();
    if (!text) {
      setError("Type a question first. Nothing was sent anywhere.");
      setReply(null);
      return;
    }
    setBusy(true);
    setError("");
    try {
      const raw = await askAssistant(text, { sessionId });
      setReply(normaliseAssistantReply(raw));
      setQuestion("");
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

  function reset() {
    const previous = sessionId;
    setQuestion("");
    setReply(null);
    setError("");
    setSessionId(makeSessionId());
    if (previous) {
      void askAssistant("", { sessionId: previous, reset: true }).catch(
        () => undefined,
      );
    }
  }

  const steps = reply ? cleanSteps(reply.steps) : [];
  const sources = reply ? safeSources(reply.sources) : [];
  const actions = reply ? safeActions(reply.actions) : [];

  return (
    <div className="card mt-lg" aria-labelledby="assistant-title">
      <p className="eyebrow" style={{ marginBottom: 4 }}>
        CyberGuardian assistant
      </p>
      <h3 id="assistant-title">Ask about something that happened</h3>
      <p className="small muted">
        Answers come from this project&apos;s bundled safety knowledge base. This
        panel never calls an external AI service. Follow-up context is kept in
        memory per session for routing only; raw chat messages are not stored.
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
        onKeyDown={(event) => {
          if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault();
            void ask();
          }
        }}
        placeholder="For example: I shared an OTP with a caller. What should I do first?"
      />

      <div className="btn-row mt">
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => void ask()}
          disabled={busy || !question.trim()}
        >
          {busy ? "Looking up the guidance…" : "Ask CyberGuardian"}
        </button>
        <button type="button" className="btn" onClick={reset} disabled={busy}>
          Reset conversation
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
            disabled={busy}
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
            <p>{plainText(reply.answer)}</p>
          </div>
          {actions.length > 0 ? (
            <div className="btn-row" style={{ marginTop: 8 }}>
              {actions.map((action) => (
                <PanelAction key={`${action.label}-${action.href}`} action={action} />
              ))}
            </div>
          ) : null}
          {steps.length > 0 ? (
            <>
              <h4 style={{ marginBottom: 6 }}>Next steps</h4>
              <ol>
                {steps.map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            </>
          ) : null}
          {sources.length > 0 ? (
            <>
              <h4 style={{ marginBottom: 6 }}>Official sources</h4>
              <ul>
                {sources.map((source) => (
                  <PanelSource
                    key={`${source.name}-${source.url}`}
                    source={source}
                  />
                ))}
              </ul>
            </>
          ) : null}
          {reply.note ? <p className="small muted">{plainText(reply.note)}</p> : null}
          <p className="small muted">
            Local knowledge version {reply.knowledge_version}. This is general
            guidance, not a verdict on any person or a substitute for official help.
          </p>
        </div>
      ) : null}
    </div>
  );
}
