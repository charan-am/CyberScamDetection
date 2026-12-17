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
  ["Browser extension", "Manual by default. Optional page access for approved sites or tabs. No history permission."],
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
          Start with a manual check. Optional warnings use local English rules,
          not the SMS model. They can miss scams or flag genuine messages.
        </p>
      </div>

      <div className="grid-2">
        <div className="card" id="android">
          <h2>Android Protection</h2>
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
              <strong>CG Notification Shield (experimental)</strong> is off by default.
              Allow notification access in Android settings, enable the shield, allow
              warning notifications and choose WhatsApp, Google Messages, system
              SMS, Gmail or Telegram individually.
            </li>
            <li>No inbox permission, no contact access, no background uploads.</li>
          </ul>
          <p className="small muted">
            Only new, available previews are checked. Hidden content, device settings
            and battery restrictions can prevent alerts. Pause in the app or revoke
            notification access in Settings. Device behavior is not fully verified.
            The debug APK is a developer preview, not in Google Play.
          </p>
          <div className="btn-row">
            <a className="btn btn-primary" href="/downloads/cyberguardian-android.apk" download>
              Download Android APK (debug)
            </a>
            <a className="btn" href="/download#download-android">
              Android setup and checksums
            </a>
          </div>
        </div>

        <div className="card" id="extension">
          <h2>Chrome Protection</h2>
          <p>
            CG Shield is a Manifest V3 extension. Select text on a page, right-click
            and choose the CG Shield check, or inspect the current page address from
            the popup.
          </p>
          <ul>
            <li>Local heuristics run first and need no network.</li>
            <li>
              Right-click a link to inspect its address without opening it.
              For optional warnings, protect one tab or approve a site. Pause,
              turn off or remove site access from the popup.
            </li>
            <li>Experimental: check selected text on approved WhatsApp Web, Gmail and Google Messages pages. Signed-in accounts are unverified.</li>
            <li>Ask CG provides curated guidance offline. Optional hosted checks send only the reviewed text or question to your chosen service, including Vercel if selected.</li>
          </ul>
          <p className="small muted">
            Desktop Chrome 116+. Extract the ZIP, open <code>chrome://extensions</code>,
            enable Developer mode, choose Load unpacked, select the extracted folder
            with manifest.json, then pin CG Shield. Enable optional features only where needed.
          </p>
          <div className="btn-row">
            <a className="btn btn-primary" href="/downloads/cyberguardian-chrome.zip" download>
              Download Chrome extension (ZIP)
            </a>
            <a className="btn" href="/download">
              Open Download Centre
            </a>
          </div>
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
            This project does not access your SMS inbox, track location, forward messages, monitor
            another person or send alerts to family members. Family safety here means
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
