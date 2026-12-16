"use client";

import { useEffect, useRef, useState } from "react";
import { LoadingShield } from "@/components/LoadingShield";
import { OutcomeCard } from "@/components/OutcomeCard";
import { ApiError, scanMessage, scanQrPayload, scanUrl } from "@/lib/api";
import type { MessageKind, ScanResult } from "@/lib/types";

type Group = "Messages" | "Links" | "Images & QR";
type Mode = "SMS" | "WhatsApp" | "Email" | "Other text" | "URL" | "Screenshot" | "QR";

const EXAMPLES: { label: string; text: string }[] = [
  {
    label: "Fake prize",
    text: "Congratulations! Your number won Rs 25,00,000. Pay Rs 6,500 processing fee and share your OTP within 24 hours.",
  },
  {
    label: "OTP request",
    text: "This is your bank. Share the OTP we just sent to verify your account, otherwise it will be blocked today.",
  },
  {
    label: "Fake job",
    text: "Work from home and earn Rs 5,000 per day. Pay a refundable registration fee of Rs 999 to start immediately.",
  },
];

const KIND_BY_MODE: Record<string, MessageKind> = {
  SMS: "sms",
  WhatsApp: "whatsapp",
  Email: "email",
  "Other text": "whatsapp",
};

function messageFor(error: unknown): string {
  if (error instanceof ApiError) return error.message;
  return "Something went wrong. Nothing was sent anywhere else.";
}

export function ScanConsole() {
  const [group, setGroup] = useState<Group>("Messages");
  const [mode, setMode] = useState<Mode>("SMS");
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [busyLabel, setBusyLabel] = useState("");

  const [imageFile, setImageFile] = useState<File | null>(null);
  const [ocrText, setOcrText] = useState("");
  const [ocrProgress, setOcrProgress] = useState(0);
  const [ocrBusy, setOcrBusy] = useState(false);
  const [ocrError, setOcrError] = useState("");
  const [qrPayload, setQrPayload] = useState("");
  const [qrError, setQrError] = useState("");
  const [qrKind, setQrKind] = useState("");
  const resultRef = useRef<HTMLDivElement | null>(null);

  // Deep links from the home page: /scan?group=messages|links|images&mode=…
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("group");
    const requestedMode = params.get("mode");
    if (requested === "messages") {
      setGroup("Messages");
      if (requestedMode === "whatsapp") setMode("WhatsApp");
      else if (requestedMode === "email") setMode("Email");
      else if (requestedMode === "other") setMode("Other text");
      else setMode("SMS");
    } else if (requested === "links") {
      setGroup("Links");
      setMode("URL");
    } else if (requested === "images") {
      setGroup("Images & QR");
      setMode(requestedMode === "qr" ? "QR" : "Screenshot");
    }
  }, []);

  function resetResult() {
    setResult(null);
    setError("");
  }

  function selectGroup(next: Group) {
    setGroup(next);
    resetResult();
    if (next === "Messages") setMode("SMS");
    if (next === "Links") setMode("URL");
    if (next === "Images & QR") {
      setMode("Screenshot");
      setImageFile(null);
      setOcrText("");
      setQrPayload("");
    }
  }

  function selectMode(next: Mode) {
    setMode(next);
    resetResult();
    setOcrError("");
    setQrError("");
  }

  async function analyzeMessage() {
    const value = text.trim();
    if (!value) {
      setError("Paste a message first. Nothing was sent anywhere.");
      setResult(null);
      return;
    }
    setBusy(true);
    setBusyLabel("Running local checks…");
    setError("");
    try {
      const data = await scanMessage(KIND_BY_MODE[mode] ?? "whatsapp", value);
      setResult(data);
      requestAnimationFrame(() =>
        resultRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }),
      );
    } catch (caught) {
      setResult(null);
      setError(messageFor(caught));
    } finally {
      setBusy(false);
      setBusyLabel("");
    }
  }

  async function analyzeUrl() {
    const value = url.trim();
    if (!value) {
      setError("Enter a web address first. The address will not be opened.");
      setResult(null);
      return;
    }
    setBusy(true);
    setBusyLabel("Inspecting the address as text…");
    setError("");
    try {
      const data = await scanUrl(value);
      setResult(data);
      requestAnimationFrame(() =>
        resultRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }),
      );
    } catch (caught) {
      setResult(null);
      setError(messageFor(caught));
    } finally {
      setBusy(false);
      setBusyLabel("");
    }
  }

  async function runOcr(file: File) {
    setOcrBusy(true);
    setOcrError("");
    setOcrProgress(0);
    setOcrText("");
    try {
      const { createWorker } = await import("tesseract.js");
      const worker = await createWorker("eng", 1, {
        // Self-hosted assets: no third-party CDN request and no image upload.
        // The English model and three LSTM core builds are served from /tesseract.
        workerPath: "/tesseract/worker.min.js",
        corePath: "/tesseract/core",
        langPath: "/tesseract/lang",
        workerBlobURL: true,
        logger: (message) => {
          if (message.status === "recognizing text") {
            setOcrProgress(Math.max(0, Math.min(100, Math.round(message.progress * 100))));
          }
        },
      });
      try {
        const { data } = await worker.recognize(file);
        const extracted = (data.text || "").trim();
        setOcrText(extracted);
        if (!extracted) {
          setOcrError(
            "No text was found in this image. Try a tighter, brighter screenshot or type the text manually.",
          );
        }
      } finally {
        await worker.terminate();
      }
    } catch {
      setOcrError(
        "The browser OCR engine could not start. Your image never left this page. Type the visible text below instead.",
      );
    } finally {
      setOcrBusy(false);
      setOcrProgress(0);
    }
  }

  async function decodeQr(file: File) {
    setQrError("");
    setQrPayload("");
    setQrKind("");
    try {
      const bitmap = await createImageBitmap(file);
      const canvas = document.createElement("canvas");
      canvas.width = bitmap.width;
      canvas.height = bitmap.height;
      const context = canvas.getContext("2d");
      if (!context) throw new Error("canvas unavailable");
      context.drawImage(bitmap, 0, 0);
      const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
      const jsQR = (await import("jsqr")).default;
      const code = jsQR(imageData.data, imageData.width, imageData.height, {
        inversionAttempts: "attemptBoth",
      });
      bitmap.close();
      if (!code || !code.data) {
        setQrError(
          "No QR code was found. Try a tighter, brighter crop. Nothing was uploaded.",
        );
        return;
      }
      setQrPayload(code.data);
      setQrKind(/^upi:\/\//i.test(code.data) ? "UPI" : /^https?:\/\//i.test(code.data) ? "URL" : "Text");
    } catch {
      setQrError("The QR image could not be read in this browser. Nothing was uploaded.");
    }
  }

  async function analyzeQr() {
    if (!qrPayload) return;
    setBusy(true);
    setBusyLabel("Checking the decoded payload…");
    setError("");
    try {
      const data = await scanQrPayload(qrPayload, false);
      setResult(data);
      requestAnimationFrame(() =>
        resultRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" }),
      );
    } catch (caught) {
      setResult(null);
      setError(messageFor(caught));
    } finally {
      setBusy(false);
      setBusyLabel("");
    }
  }

  function onImagePicked(file: File | null) {
    setOcrText("");
    setOcrError("");
    setOcrProgress(0);
    setResult(null);
    setError("");
    setImageFile(file);
    if (file && file.size > 8 * 1024 * 1024) {
      setOcrError("Choose an image smaller than 8 MB.");
      setImageFile(null);
      return;
    }
    if (file) void runOcr(file);
  }

  function onQrPicked(file: File | null) {
    setQrPayload("");
    setQrKind("");
    setQrError("");
    setResult(null);
    setError("");
    if (!file) return;
    if (file.size > 8 * 1024 * 1024) {
      setQrError("Choose an image smaller than 8 MB.");
      return;
    }
    void decodeQr(file);
  }

  function clearAll() {
    setText("");
    setUrl("");
    setResult(null);
    setError("");
    setImageFile(null);
    setOcrText("");
    setOcrProgress(0);
    setOcrError("");
    setQrPayload("");
    setQrError("");
    setQrKind("");
  }

  const messageMode = group === "Messages";

  return (
    <div>
      <div className="tabs" role="group" aria-label="What do you have?">
        {(["Messages", "Links", "Images & QR"] as Group[]).map((item) => (
          <button
            key={item}
            type="button"
            className="tab"
            aria-pressed={group === item}
            onClick={() => selectGroup(item)}
          >
            {item}
          </button>
        ))}
      </div>

      {messageMode ? (
        <div className="card">
          <div className="subtabs" role="group" aria-label="Message channel">
            {(["SMS", "WhatsApp", "Email", "Other text"] as Mode[]).map((item) => (
              <button
                key={item}
                type="button"
                className="subtab"
                aria-pressed={mode === item}
                onClick={() => selectMode(item)}
              >
                {item}
              </button>
            ))}
          </div>

          <div className="callout warn" style={{ marginBottom: 14 }}>
            <strong>Privacy: keep real codes out</strong>
            <p>
              Do not paste a real OTP, PIN, CVV, card number or account number. The
              text is sent to the analysis API for this request and is not stored or
              logged by this project.
            </p>
          </div>

          <label className="field-label" htmlFor="message-text">
            {mode === "Other text" ? "Chat text" : `${mode} text`}
          </label>
          <textarea
            id="message-text"
            className="textarea"
            maxLength={5000}
            value={text}
            onChange={(event) => {
              setText(event.target.value);
              setResult(null);
              setError("");
            }}
            placeholder={
              mode === "SMS"
                ? "Paste the SMS here…"
                : mode === "WhatsApp"
                  ? "Paste the WhatsApp message here…"
                  : mode === "Email"
                    ? "Paste the email text here…"
                    : "Paste the chat message here…"
            }
          />
          <p className="char-count">{text.length} / 5000 characters</p>
          <p className="small muted">
            Only the SMS scanner receives the trained English model score. WhatsApp,
            other chat text and email use fixed rules and URL structure only.
          </p>

          <div className="mt">
            <p className="small muted" style={{ marginBottom: 6 }}>
              Try an example
            </p>
            <div className="btn-row">
              {EXAMPLES.map((example) => (
                <button
                  key={example.label}
                  type="button"
                  className="btn btn-small"
                  onClick={() => {
                    setText(example.text);
                    setResult(null);
                    setError("");
                  }}
                >
                  {example.label}
                </button>
              ))}
            </div>
          </div>

          <div className="btn-row mt">
            <button
              type="button"
              className="btn btn-primary"
              onClick={analyzeMessage}
              disabled={busy || !text.trim()}
            >
              {busy ? busyLabel : `Check ${mode === "Other text" ? "chat" : mode} message`}
            </button>
            <button type="button" className="btn" onClick={clearAll} disabled={busy}>
              Clear
            </button>
          </div>
        </div>
      ) : null}

      {group === "Links" ? (
        <div className="card">
          <div className="callout good" style={{ marginBottom: 14 }}>
            <strong>Never visits the link</strong>
            <p>
              The address is parsed as text. This project performs no DNS lookup, HTTP
              request, redirect or content download. HTTPS is not treated as trust.
            </p>
          </div>
          <label className="field-label" htmlFor="url-input">
            Web address
          </label>
          <input
            id="url-input"
            className="input"
            inputMode="url"
            spellCheck={false}
            value={url}
            onChange={(event) => {
              setUrl(event.target.value);
              setResult(null);
              setError("");
            }}
            placeholder="https://example.com/login"
          />
          <p className="small muted">
            Structural analysis only — reputation is not checked. The link is never
            opened.
          </p>
          <div className="btn-row mt">
            <button
              type="button"
              className="btn btn-primary"
              onClick={analyzeUrl}
              disabled={busy || !url.trim()}
            >
              {busy ? busyLabel : "Check the address"}
            </button>
            <button type="button" className="btn" onClick={clearAll} disabled={busy}>
              Clear
            </button>
          </div>
        </div>
      ) : null}

      {group === "Images & QR" ? (
        <div className="card">
          <div className="subtabs" role="group" aria-label="Image or QR">
            {(["Screenshot", "QR"] as Mode[]).map((item) => (
              <button
                key={item}
                type="button"
                className="subtab"
                aria-pressed={mode === item}
                onClick={() => selectMode(item)}
              >
                {item === "Screenshot" ? "Screenshot (OCR)" : "QR code"}
              </button>
            ))}
          </div>

          {mode === "Screenshot" ? (
            <>
              <div className="callout good" style={{ marginBottom: 14 }}>
                <strong>Local OCR in your browser</strong>
                <p>
                  The image is read in this browser tab with Tesseract.js. Only the
                  extracted text you review is sent for analysis; the image is not
                  uploaded. The OCR worker, engine and English data are served from
                  this site — no third-party CDN request is made.
                </p>
              </div>
              <label className="field-label" htmlFor="ocr-file">
                Choose a screenshot
              </label>
              <input
                id="ocr-file"
                className="input"
                type="file"
                accept="image/png,image/jpeg,image/webp,image/bmp"
                onChange={(event) => onImagePicked(event.target.files?.[0] ?? null)}
              />
              {ocrBusy ? (
                <p className="small muted" role="status" aria-live="polite">
                  Reading the image locally… {ocrProgress > 0 ? `${ocrProgress}%` : ""}
                </p>
              ) : null}
              {ocrError ? (
                <p className="callout warn small" role="alert" style={{ marginTop: 12 }}>
                  {ocrError}
                </p>
              ) : null}
              <label className="field-label mt" htmlFor="ocr-text">
                Extracted text — correct it before checking
              </label>
              <textarea
                id="ocr-text"
                className="textarea"
                maxLength={5000}
                value={ocrText}
                onChange={(event) => {
                  setOcrText(event.target.value);
                  setResult(null);
                }}
                placeholder="The extracted text appears here. You can edit it."
              />
              <div className="btn-row mt">
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={busy || !ocrText.trim()}
                  onClick={async () => {
                    setBusy(true);
                    setBusyLabel("Running local checks…");
                    setError("");
                    try {
                      const data = await scanMessage("whatsapp", ocrText.trim());
                      setResult(data);
                      requestAnimationFrame(() =>
                        resultRef.current?.scrollIntoView({
                          block: "nearest",
                          behavior: "smooth",
                        }),
                      );
                    } catch (caught) {
                      setResult(null);
                      setError(messageFor(caught));
                    } finally {
                      setBusy(false);
                      setBusyLabel("");
                    }
                  }}
                >
                  {busy ? busyLabel : "Check extracted text"}
                </button>
                <button
                  type="button"
                  className="btn"
                  onClick={clearAll}
                  disabled={busy || ocrBusy}
                >
                  Clear
                </button>
              </div>
              <p className="small muted">
                Screenshot text is checked with the WhatsApp-style rules, not the SMS
                model. OCR can misread digits, names and links, so review it first.
              </p>
            </>
          ) : (
            <>
              <div className="callout warn" style={{ marginBottom: 14 }}>
                <strong>Decode, do not pay</strong>
                <p>
                  A QR code is inert data. This project never opens the payload, starts
                  a payment or verifies the payee. A payee name inside a QR is
                  self-declared.
                </p>
              </div>
              <label className="field-label" htmlFor="qr-file">
                Choose a QR image
              </label>
              <input
                id="qr-file"
                className="input"
                type="file"
                accept="image/png,image/jpeg,image/webp,image/bmp"
                onChange={(event) => onQrPicked(event.target.files?.[0] ?? null)}
              />
              {qrError ? (
                <p className="callout warn small" role="alert" style={{ marginTop: 12 }}>
                  {qrError}
                </p>
              ) : null}
              {qrPayload ? (
                <>
                  <p className="small muted mt">
                    Decoded in your browser ({qrKind}). The payload is inert text.
                  </p>
                  <pre className="code-block">{qrPayload}</pre>
                  <div className="btn-row mt">
                    <button
                      type="button"
                      className="btn btn-primary"
                      onClick={analyzeQr}
                      disabled={busy}
                    >
                      {busy ? busyLabel : "Check QR payload"}
                    </button>
                    <button
                      type="button"
                      className="btn"
                      onClick={clearAll}
                      disabled={busy}
                    >
                      Clear
                    </button>
                  </div>
                </>
              ) : null}
              <p className="small muted">
                Decoding happens in this browser. The payload is sent only when you
                press Check QR payload, and it is never opened.
              </p>
            </>
          )}
        </div>
      ) : null}

      {error ? (
        <div className="callout danger mt" role="alert">
          <strong>Nothing was analysed</strong>
          <p>{error}</p>
        </div>
      ) : null}

      {busy ? <LoadingShield label={busyLabel || "Checking…"} inline /> : null}

      <div ref={resultRef} className="result-anchor">
        {result ? <OutcomeCard result={result} /> : null}
      </div>

      <div className="callout danger mt-lg">
        <strong>Official reporting, if money has moved</strong>
        <p>
          Call <a href="tel:1930">1930</a> immediately and file a complaint at{" "}
          <a href="https://cybercrime.gov.in/" target="_blank" rel="noopener noreferrer">
            cybercrime.gov.in
          </a>
          . Keep screenshots and transaction references. No recovery is guaranteed.
        </p>
      </div>
    </div>
  );
}
