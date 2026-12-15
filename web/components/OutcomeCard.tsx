import type { ScanResult, Severity } from "@/lib/types";

function toneFor(result: ScanResult): "danger" | "warn" | "good" {
  const high = result.indicators.some((item) => item.severity === "high");
  const medium = result.indicators.some((item) => item.severity === "medium");
  if (result.model?.flagged || high) return "danger";
  if (medium) return "warn";
  return "warn";
}

function outcome(result: ScanResult): {
  headline: string;
  why: string;
  action: string;
} {
  const high = result.indicators.filter((item) => item.severity === "high").length;
  const medium = result.indicators.filter((item) => item.severity === "medium").length;
  const flagged = Boolean(result.model?.flagged);
  const action =
    result.safety_actions[0] ||
    "Do not pay or share a code until you verify the sender independently.";

  if (flagged || high) {
    const why = flagged
      ? "The English SMS model flagged this text" +
        (high ? ` and ${high} strong rule warning sign(s) also matched.` : ".") +
        " This is a warning, not a final verdict."
      : `${high} strong warning sign(s) matched fixed rules` +
        (medium ? `, plus ${medium} weaker sign(s).` : ".") +
        " A rule match is not proof of fraud, but it deserves a pause.";
    return { headline: "Possible scam — please be careful.", why, action };
  }
  if (medium) {
    return {
      headline: "Some warning signs — check before you act.",
      why: `${medium} warning sign(s) matched fixed rules. None of them proves fraud, and this project cannot confirm who sent the message.`,
      action,
    };
  }
  return {
    headline: "No obvious scam pattern found — still verify.",
    why:
      "Fixed rules found no OTP, payment, prize, job, investment, impersonation or link pattern. Absence of a pattern is not proof that a message is safe.",
    action,
  };
}

function Finding({ item }: { item: { label: string; detail: string; severity: Severity; evidence?: string[] } }) {
  return (
    <li className={`finding ${item.severity}`}>
      <strong>{item.label}</strong>
      <span>{item.detail}</span>
      {item.evidence && item.evidence.length > 0 ? (
        <span style={{ display: "block", marginTop: 3, fontSize: "0.8rem" }}>
          {item.evidence.join(" · ")}
        </span>
      ) : null}
    </li>
  );
}

export function OutcomeCard({ result }: { result: ScanResult }) {
  const { headline, why, action } = outcome(result);
  const tone = toneFor(result);

  return (
    <section className="mt-lg" aria-live="polite">
      <div className={`outcome ${tone}`}>
        <p className="eyebrow">Result</p>
        <h2>{headline}</h2>
        <p className="why">{why}</p>
        <div className="next-action">
          <b>Do this next</b>
          {action}
        </div>
      </div>

      <div className="card mt">
        <h3>Why this result</h3>
        {result.indicators.length === 0 ? (
          <p className="muted">
            No known rule matched. That is not proof of safety, and no model score
            is shown for this channel.
          </p>
        ) : (
          <ul className="findings">
            {result.indicators.map((item) => (
              <Finding key={item.code} item={item} />
            ))}
          </ul>
        )}
        {result.model ? (
          <p className="small muted" style={{ marginTop: 12 }}>
            {result.model.flagged
              ? "The English SMS model flagged this text."
              : "The English SMS model did not flag this text."}{" "}
            This score is uncalibrated and is not a probability.
          </p>
        ) : (
          <p className="small muted" style={{ marginTop: 12 }}>
            {result.model_note}
          </p>
        )}
      </div>

      {result.urls.length > 0 ? (
        <div className="card mt">
          <h3>Link structure</h3>
          {result.urls.map((report, index) => (
            <div key={`${report.host}-${index}`} style={{ marginTop: index ? 14 : 0 }}>
              <p className="small muted">
                Host <b style={{ color: "var(--cg-text)" }}>{report.host || "—"}</b>
                {" · "}Registered domain{" "}
                <b style={{ color: "var(--cg-text)" }}>
                  {report.registered_domain || "—"}
                </b>
              </p>
              {report.findings.length > 0 ? (
                <ul className="findings">
                  {report.findings.map((item) => (
                    <Finding key={item.code} item={item} />
                  ))}
                </ul>
              ) : (
                <p className="small muted">
                  No structural warning matched. The link was not opened, and its
                  absence of warnings is not proof of safety.
                </p>
              )}
            </div>
          ))}
        </div>
      ) : null}

      {result.qr ? (
        <div className="card mt">
          <h3>QR payload</h3>
          <p className="small muted">
            Decoded in your browser and shown as inert text. Nothing was opened.
          </p>
          <pre
            style={{
              whiteSpace: "pre-wrap",
              wordBreak: "break-word",
              background: "#07111e",
              border: "1px solid var(--cg-line)",
              borderRadius: 10,
              padding: 12,
              fontSize: "0.86rem",
            }}
          >
            {result.qr.payload}
          </pre>
          {result.qr.upi ? (
            <div className="grid-2 mt">
              <div>
                <p className="small muted">Payee name (self-declared)</p>
                <p>{result.qr.upi.payee_name || "—"}</p>
              </div>
              <div>
                <p className="small muted">Payee address</p>
                <p style={{ wordBreak: "break-all" }}>
                  {result.qr.upi.payee_address || "—"}
                </p>
              </div>
              <div>
                <p className="small muted">Amount in the QR</p>
                <p>
                  {result.qr.upi.amount
                    ? `${result.qr.upi.currency || "INR"} ${result.qr.upi.amount}`
                    : "Not specified"}
                </p>
              </div>
              <div>
                <p className="small muted">Mode</p>
                <p>{result.qr.upi.mode || "—"}</p>
              </div>
            </div>
          ) : null}
          {result.qr.upi?.warnings?.length ? (
            <ul className="findings">
              {result.qr.upi.warnings.map((warning) => (
                <li key={warning} className="finding medium">
                  <span>{warning}</span>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}

      <div className="mt">
        <details>
          <summary>What this evidence can and cannot support</summary>
          <p>{result.uncertainty.summary}</p>
          <ul>
            {result.uncertainty.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        </details>

        {result.model ? (
          <details>
            <summary>SMS model detail — score, threshold and word contributions</summary>
            <p className="small muted">
              Raw score <b>{result.model.raw_score.toFixed(3)}</b> · threshold{" "}
              <b>{result.model.threshold.toFixed(2)}</b>. The score is
              uncalibrated: it is not a probability.
            </p>
            <div className="grid-2">
              <div>
                <p className="small muted">Toward spam</p>
                <ul>
                  {result.model.top_positive.map((term) => (
                    <li key={`p-${term.term}`}>
                      {term.term} ({term.weight.toFixed(3)})
                    </li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="small muted">Toward ham</p>
                <ul>
                  {result.model.top_negative.map((term) => (
                    <li key={`n-${term.term}`}>
                      {term.term} ({term.weight.toFixed(3)})
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </details>
        ) : null}

        <details>
          <summary>Evidence ledger (every finding, labelled by source)</summary>
          <ul>
            {result.evidence.map((row, index) => (
              <li key={`${row.source}-${row.label}-${index}`}>
                <b>{row.source}</b>: {row.label} — {row.detail}
              </li>
            ))}
          </ul>
        </details>

        <details>
          <summary>Limits of this analysis</summary>
          <ul>
            {result.limitations.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <p className="small muted">
            Only the English SMS model has held-out measurements. WhatsApp, other
            chat text, email, URL, screenshot OCR and QR results come from separate
            rules, structure checks or local extraction.
          </p>
        </details>
      </div>
    </section>
  );
}
