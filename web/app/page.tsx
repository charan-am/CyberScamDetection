import Link from "next/link";
import { BrandMark } from "@/components/BrandMark";
import { CgLogo } from "@/components/CgLogo";
import { EmergencyCard } from "@/components/EmergencyCard";
import { ScannerIcon, type ScannerKind } from "@/components/ScannerIcon";
import { StatsSection } from "@/components/StatsSection";
import { ThreatAdvisories } from "@/components/ThreatAdvisories";
import { VideoLibrary } from "@/components/VideoLibrary";

const SCANNERS: {
  kind: ScannerKind;
  title: string;
  note: string;
  href: string;
  tag: string;
}[] = [
  {
    kind: "sms",
    title: "SMS",
    note: "The trained English SMS model plus fixed rules.",
    href: "/scan?group=messages&mode=sms",
    tag: "Model",
  },
  {
    kind: "whatsapp",
    title: "WhatsApp",
    note: "Chat patterns, payment pushes and link structure.",
    href: "/scan?group=messages&mode=whatsapp",
    tag: "Rules",
  },
  {
    kind: "email",
    title: "Email",
    note: "Phishing wording, urgency and address structure.",
    href: "/scan?group=messages&mode=email",
    tag: "Rules",
  },
  {
    kind: "url",
    title: "Website URL",
    note: "Lookalikes, shorteners and structural red flags. Never opened.",
    href: "/scan?group=links&mode=url",
    tag: "Structure",
  },
  {
    kind: "screenshot",
    title: "Screenshot",
    note: "Read in your browser with Tesseract OCR. Image not uploaded.",
    href: "/scan?group=images&mode=screenshot",
    tag: "Local OCR",
  },
  {
    kind: "qr",
    title: "QR code",
    note: "Decoded locally with jsQR. Payments are never started.",
    href: "/scan?group=images&mode=qr",
    tag: "Local QR",
  },
];

const STEPS = [
  {
    title: "Choose what you have",
    body: "A message, link, screenshot or QR code. No account and no personal details needed.",
  },
  {
    title: "Check and understand",
    body: "See what matched, why it matters and what to do next. The result never declares a message safe.",
  },
  {
    title: "Act with confidence",
    body: "Verify independently, protect your accounts, or reach official help through 1930 and cybercrime.gov.in.",
  },
];

export default function HomePage() {
  return (
    <div className="home">
      <section className="shell hero" aria-labelledby="home-title">
        <div className="hero-copy">
          <p className="eyebrow">AI CyberGuardian · CG Smart Shield</p>
          <h1 id="home-title">
            Think before
            <br />
            you <span className="hero-accent">click.</span>
          </h1>
          <p className="hero-sub">Your digital safety starts here.</p>
          <p className="hero-lead">
            Detect suspicious messages, links and QR codes. Understand the warning
            signs in plain language. Protect yourself and your loved ones.
          </p>
          <div className="hero-actions">
            <Link className="btn btn-primary btn-large" href="/scan">
              Check a suspicious message
            </Link>
            <Link className="btn btn-large" href="/download">
              Get Protected
            </Link>
          </div>
          <ul className="hero-points">
            <li>Local-first checks</li>
            <li>No result claims “safe”</li>
            <li>Videos in 3 languages</li>
          </ul>
        </div>

        <div className="hero-art" aria-hidden="true">
          <div className="hero-orbit-field">
            <div className="hero-orbit orbit-one" />
            <div className="hero-orbit orbit-two" />
          </div>
          <div className="hero-shield">
            <CgLogo size={196} />
          </div>
          <span className="orbit-chip chip-a">SMS</span>
          <span className="orbit-chip chip-b">WhatsApp</span>
          <span className="orbit-chip chip-c">Email</span>
          <span className="orbit-chip chip-d">URL</span>
          <span className="orbit-chip chip-e">OCR</span>
          <span className="orbit-chip chip-f">QR</span>
          <div className="hero-float-card">
            <span className="float-dot" />
            <div>
              <strong>6 scanners</strong>
              <span>One clear next step</span>
            </div>
          </div>
          <div className="hero-float-note">
            <BrandMark size={26} />
            <span>Detect. Understand. Protect.</span>
          </div>
        </div>
      </section>

      <section className="shell emergency-strip" aria-label="Emergency help">
        <div>
          <strong>Money already moved?</strong>
          <span>Call 1930 now, then inform your bank. Do not pay a recovery agent.</span>
        </div>
        <div className="emergency-actions">
          <a className="btn btn-emergency" href="tel:1930">
            Call 1930
          </a>
          <a
            className="btn"
            href="https://cybercrime.gov.in/"
            target="_blank"
            rel="noopener noreferrer"
          >
            Report at cybercrime.gov.in
          </a>
        </div>
      </section>

      <section className="shell section" aria-labelledby="scanners-title">
        <div className="section-head split-head">
          <div>
            <p className="eyebrow">Scan centre</p>
            <h2 id="scanners-title">Six scanners. Separate evidence.</h2>
            <p>
              Every channel uses a different kind of evidence. Only the English SMS
              model has held-out measurements; the other channels show rules,
              structure or local extraction.
            </p>
          </div>
          <Link className="btn btn-small" href="/scan">
            Open the full scan centre
          </Link>
        </div>
        <div className="scanner-grid">
          {SCANNERS.map((item) => (
            <Link key={item.kind} className="scanner-card" href={item.href}>
              <span className={`scanner-icon ${item.kind}`}>
                <ScannerIcon kind={item.kind} />
              </span>
              <span className="scanner-copy">
                <span className="scanner-top">
                  <strong>{item.title}</strong>
                  <span className="chip">{item.tag}</span>
                </span>
                <span className="scanner-note">{item.note}</span>
              </span>
              <span className="scanner-arrow" aria-hidden="true">
                →
              </span>
            </Link>
          ))}
        </div>
      </section>

      <div className="shell">
        <StatsSection />
      </div>

      <div className="shell">
        <ThreatAdvisories limit={3} />
      </div>

      <section className="shell section video-section" aria-labelledby="videos-title">
        <div className="section-head split-head">
          <div>
            <p className="eyebrow">Learn in your language</p>
            <h2 id="videos-title">Short awareness videos from I4C</h2>
            <p>
              Official Ministry of Home Affairs awareness videos in English, Kannada
              and Hindi. Choose a language; nothing loads or plays until you press
              Watch.
            </p>
          </div>
          <Link className="btn btn-small" href="/resources#videos">
            Browse all videos
          </Link>
        </div>
        <VideoLibrary compact />
      </section>

      <section className="shell section" aria-labelledby="protection-home-title">
        <div className="section-head">
          <p className="eyebrow">Protection where you already read messages</p>
          <h2 id="protection-home-title">One Android app, one browser check</h2>
          <p>
            Start with manual checks. Optional local warnings work on approved
            browser pages and new Android notification previews. Hosted checks
            require your review and consent.
          </p>
        </div>
        <div className="protection-grid">
          <div className="feature-card">
            <span className="feature-icon">
              <ScannerIcon kind="whatsapp" size={30} />
            </span>
            <h3>Android: Share &amp; Analyze</h3>
            <p>
              Share a message or screenshot from WhatsApp, Gmail or another app.
              Review and redact it, run local checks, then optionally request hosted
              analysis.
            </p>
            <ul>
              <li>Works offline with local rules.</li>
              <li>Experimental CG Notification Shield; off by default.</li>
              <li>No inbox, contact or background upload permission.</li>
            </ul>
            <Link className="link-btn" href="/download#download-android">
              Android download and limits →
            </Link>
          </div>

          <div className="feature-card">
            <span className="feature-icon">
              <ScannerIcon kind="url" size={30} />
            </span>
            <h3>CG Shield browser extension</h3>
            <p>
              Select text on any page, use the right-click menu, or inspect the current
              page address from the toolbar popup. Local checks run first.
            </p>
            <ul>
              <li>Minimal permissions; no history or password access.</li>
              <li>Hosted analysis only after you review the exact text.</li>
              <li>No automatic link opening or payment.</li>
            </ul>
            <Link className="link-btn" href="/download#download-chrome">
              Extension downloads and setup →
            </Link>
          </div>
        </div>
      </section>

      <section className="shell section" aria-labelledby="download-cta-title">
        <div className="download-cta-card">
          <div>
            <p className="eyebrow">Download Centre</p>
            <h2 id="download-cta-title">Protect your browser and phone</h2>
            <p>
              Chrome, Edge, Firefox, Brave, Opera and Android packages with real
              checksums, installation steps, permission details and privacy notes.
              Developer preview - manual installation only.
            </p>
          </div>
          <div className="download-cta-actions">
            <Link className="btn btn-primary btn-large" href="/download">
              Download Extension
            </Link>
            <Link className="btn" href="/download#whatsapp-setup-title">
              WhatsApp Web setup
            </Link>
          </div>
        </div>
      </section>

      <section className="shell section steps-section" aria-labelledby="steps-title">
        <div className="section-head">
          <p className="eyebrow">How it works</p>
          <h2 id="steps-title">A pause is cheaper than a loss</h2>
        </div>
        <ol className="steps-grid">
          {STEPS.map((step, index) => (
            <li key={step.title}>
              <span className="step-number">{index + 1}</span>
              <h3>{step.title}</h3>
              <p>{step.body}</p>
            </li>
          ))}
        </ol>
        <div className="callout warn">
          <strong>What this site does not claim</strong>
          <p>
            A result with no indicators is not proof that a message is safe. The
            98.45% figure is an English SMS research measurement, not live accuracy
            and not a multilingual result. This is an educational prototype, not a
            bank tool or a substitute for official reporting.
          </p>
        </div>
      </section>

      <section className="shell section" aria-labelledby="emergency-home-title">
        <div className="section-head">
          <p className="eyebrow">Emergency response</p>
          <h2 id="emergency-home-title">If money has already moved</h2>
          <p>
            Use official channels. There is no guaranteed recovery, and paid recovery
            agents are usually a second fraud.
          </p>
        </div>
        <EmergencyCard />
      </section>
    </div>
  );
}
