import type { Metadata } from "next";
import { AccessibilityPanel } from "@/components/AccessibilityPanel";
import { EmergencyCard } from "@/components/EmergencyCard";

export const metadata: Metadata = {
  title: "Protection",
  description:
    "Android Share & Analyze, CG Shield browser checks, accessibility controls, privacy and emergency steps.",
};

const EMERGENCY_STEPS = [
  "Call 1930 immediately. The sooner a fraudulent transfer is reported, the better the chance a bank can act.",
  "Inform your bank or wallet provider, ask them to freeze the account or card, and note the reference number.",
  "File a complaint at cybercrime.gov.in and keep the acknowledgement number.",
  "Keep screenshots, UPI references, transaction IDs and the caller's number. Do not delete the chat.",
  "Do not pay anyone who promises to recover your money. Paid recovery agents are usually a second fraud.",
];

const PRIVACY_ROWS = [
  ["Website storage", "No application database and no message log"],
  ["Python API", "Stateless analysis; submitted text is not echoed or logged"],
  ["Screenshots / QR", "Read in the browser; the image is not uploaded or retained"],
  ["External reputation", "Off by default; explicit consent and server configuration required"],
  ["Android", "No inbox access, no message persistence, no analytics"],
  ["Browser extension", "Only the selection you trigger; no page or history access"],
  ["Transport", "HTTPS for the hosted API; cleartext only for loopback development"],
  ["Sensitive codes", "Never enter a real OTP, PIN, CVV or account number"],
];

export default function ProtectionPage() {
  return (
    <div className="shell page">
      <div className="section-head">
        <p className="eyebrow">Protection</p>
        <h1 style={{ margin: 0, fontSize: "clamp(1.7rem, 3.4vw, 2.4rem)" }}>
          Help where you already read messages
        </h1>
        <p>
          The Android app and the browser extension are user-triggered. Neither
          reads your inbox, browsing history or another person's messages.
        </p>
      </div>

      <div className="grid-2">
        <div className="card" id="android">
          <h2>Android: Share &amp; Analyze</h2>
          <p>
            Share a message or screenshot from WhatsApp, Gmail or another app into
            CG Smart Shield. Share &amp; Analyze shows a preview so you can redact
            names, numbers and codes before anything is checked.
          </p>
          <ul>
            <li>Local heuristic checks work without a network connection.</li>
            <li>
              Hosted analysis is optional, uses HTTPS, and happens only after you
              confirm the preview.
            </li>
            <li>
              Optional alerts are limited to notifications you explicitly enable
              in Android settings.
            </li>
            <li>No inbox permission, no contact access, no background uploads.</li>
          </ul>
          <p className="small muted">
            The Android APK is a development build. Install it only from a source
            you trust, and verify the version shown in the app.
          </p>
        </div>

        <div className="card" id="extension">
          <h2>CG Shield browser check</h2>
          <p>
            CG Shield is a Manifest V3 extension. Select text on a page, right-click
            and choose the CG Shield check, or inspect the current page address from
            the popup.
          </p>
          <ul>
            <li>Local heuristics run first and need no network.</li>
            <li>
              Hosted analysis is opt-in, asks for consent once, and sends only the
              text you selected or the current address.
            </li>
            <li>No broad host permissions, no history access, no automatic link opening.</li>
            <li>The popup has an on / pause / off switch so the menu can be hidden.</li>
          </ul>
          <p className="small muted">
            A browser check cannot see the page's content unless you select it. A
            result is a warning sign, never a guarantee.
          </p>
        </div>
      </div>

      <section className="section" aria-labelledby="access-title">
        <div className="section-head">
          <p className="eyebrow">Family safety and accessibility</p>
          <h2 id="access-title">Large type, high contrast and simple language</h2>
          <p>
            These controls change only this browser. Nothing is stored on a server,
            and no person is monitored.
          </p>
        </div>
        <AccessibilityPanel />
        <div className="callout good mt">
          <strong>No surveillance</strong>
          <p>
            This project does not read SMS, track location, forward messages, monitor
            another person or notify anyone automatically. Family safety here means
            shared knowledge, not watching someone.
          </p>
        </div>
      </section>

      <section className="section" id="emergency" aria-labelledby="emergency-title">
        <div className="section-head">
          <p className="eyebrow">Emergency access</p>
          <h2 id="emergency-title">If money has already moved</h2>
          <p>
            Use official channels. There is no guaranteed recovery, and paid recovery
            agents are a second fraud.
          </p>
        </div>
        <div className="card">
          <ol style={{ margin: 0, paddingLeft: 22 }}>
            {EMERGENCY_STEPS.map((step) => (
              <li key={step} style={{ marginBottom: 8 }}>
                {step}
              </li>
            ))}
          </ol>
        </div>
        <EmergencyCard />
      </section>

      <section className="section" aria-labelledby="privacy-title">
        <div className="section-head">
          <p className="eyebrow">Privacy</p>
          <h2 id="privacy-title">What happens to what you submit</h2>
          <p>
            The hosted site processes message text on the server for that request
            only. Screenshots and QR images stay in your browser.
          </p>
        </div>
        <div className="card">
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead>
              <tr>
                <th scope="col" style={{ textAlign: "left", padding: "8px 10px" }}>
                  Area
                </th>
                <th scope="col" style={{ textAlign: "left", padding: "8px 10px" }}>
                  Behaviour
                </th>
              </tr>
            </thead>
            <tbody>
              {PRIVACY_ROWS.map(([area, behaviour]) => (
                <tr key={area}>
                  <th
                    scope="row"
                    style={{
                      textAlign: "left",
                      padding: "8px 10px",
                      borderTop: "1px solid var(--cg-line)",
                      verticalAlign: "top",
                    }}
                  >
                    {area}
                  </th>
                  <td
                    style={{
                      padding: "8px 10px",
                      borderTop: "1px solid var(--cg-line)",
                      color: "var(--cg-muted)",
                    }}
                  >
                    {behaviour}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="callout good mt">
          <strong>Consent before any external request</strong>
          <p>
            Reputation checks are off by default. The Android app can analyse locally
            without a network; hosted analysis happens only after you confirm the
            preview. The extension defaults to local analysis.
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="language-title">
        <div className="section-head">
          <p className="eyebrow">Simple language</p>
          <h2 id="language-title">Guidance in English, Kannada and Hindi</h2>
          <p>
            Kannada content is bundled and awaiting native-speaker review; Hindi is a
            draft. The review status is shown, not hidden.
          </p>
        </div>
        <div className="card">
          <p>
            The Android app includes short, plain-language checklists. Kannada strings
            are marked as pending native review, and the Hindi draft is labelled as a
            draft. No machine translation is presented as reviewed content.
          </p>
        </div>
      </section>
    </div>
  );
}
