import Link from "next/link";
import { BrandMark } from "@/components/BrandMark";
import { EmergencyCard } from "@/components/EmergencyCard";

const QUICK_SCANS = [
  {
    href: "/scan?group=messages",
    title: "A message",
    note: "SMS, WhatsApp or email text. SMS gets the trained English model; chat and email use rules only.",
  },
  {
    href: "/scan?group=links",
    title: "A link",
    note: "Structural checks only. The web address is never opened or fetched.",
  },
  {
    href: "/scan?group=images",
    title: "A screenshot or QR",
    note: "Read in your browser. You review the text before anything is sent for analysis.",
  },
];

const PROTECTION = [
  {
    title: "Android: Share & Analyze",
    body: "Share a suspicious message or screenshot from another app, review and redact it, then run local checks. Hosted analysis is optional.",
  },
  {
    title: "CG Shield browser check",
    body: "Select text on a page or inspect the current page address. Nothing is read until you ask, and links are never opened automatically.",
  },
];

export default function HomePage() {
  return (
    <div className="shell page">
      <section className="hero" aria-labelledby="home-title">
        <div className="hero-mark">
          <BrandMark size={132} />
        </div>
        <div>
          <p className="eyebrow">CG Smart Shield</p>
          <h1 id="home-title">Stay alert. Stay protected.</h1>
          <p className="hero-lead">
            Check a message, link, screenshot or QR code before you pay, call back
            or share a code.
          </p>
          <div className="btn-row" style={{ marginTop: 20 }}>
            <Link className="btn btn-primary" href="/scan">
              Start a scan
            </Link>
            <Link className="btn" href="/protection">
              How protection works
            </Link>
          </div>
        </div>
      </section>

      <section className="section" aria-labelledby="quick-title">
        <div className="section-head">
          <p className="eyebrow">Choose what you have</p>
          <h2 id="quick-title">Three ways to check</h2>
          <p>
            Every result follows the same order: what it looks like, why the app
            says so, and what to do next. No result ever calls a message safe.
          </p>
        </div>
        <div className="grid-3">
          {QUICK_SCANS.map((item) => (
            <Link key={item.href} className="quick-card" href={item.href}>
              <strong>{item.title}</strong>
              <span>{item.note}</span>
            </Link>
          ))}
        </div>
      </section>

      <section className="section" aria-labelledby="protection-title">
        <div className="section-head">
          <p className="eyebrow">Protection where you read messages</p>
          <h2 id="protection-title">One Android app, one browser check</h2>
          <p>
            Both tools are user-triggered, keep working locally, and never read
            your inbox or browsing history.
          </p>
        </div>
        <div className="grid-2">
          {PROTECTION.map((item) => (
            <div key={item.title} className="card">
              <h3>{item.title}</h3>
              <p>{item.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="section" aria-labelledby="emergency-title">
        <div className="section-head">
          <p className="eyebrow">Emergency</p>
          <h2 id="emergency-title">Money already transferred?</h2>
        </div>
        <EmergencyCard />
      </section>

      <section className="section" aria-labelledby="evidence-title">
        <div className="section-head">
          <p className="eyebrow">How it works</p>
          <h2 id="evidence-title">Separate evidence, never one magic score</h2>
        </div>

        <details>
          <summary>How the evidence layers work</summary>
          <ul>
            <li>
              <b>English SMS model:</b> a trained TF-IDF + logistic-regression
              classifier. Its score is uncalibrated and is shown only for SMS,
              never for WhatsApp, other chat text, email, URL, OCR or QR inputs.
            </li>
            <li>
              <b>Independent rules:</b> deterministic patterns such as OTP
              requests, payment pushes, fake jobs, investment promises,
              impersonation, KYC, loans and QR receive traps. They are warning
              signs, not proof of fraud.
            </li>
            <li>
              <b>URL structure:</b> lookalike domains, shorteners and embedded
              credentials are inspected as text. The link is never fetched.
            </li>
            <li>
              <b>Local extraction:</b> screenshots are read with browser OCR and
              QR codes are decoded in the page. Images are not uploaded.
            </li>
          </ul>
        </details>

        <details>
          <summary>What this site does not claim</summary>
          <ul>
            <li>A no-indicators result is <b>not proof that a message is safe</b>.</li>
            <li>
              The 98.45% figure is a 2011 English SMS research measurement, not
              live detection accuracy and not a multilingual result.
            </li>
            <li>
              Kannada, Hindi and romanised patterns are keyword hints; no model
              was trained or evaluated on those languages.
            </li>
            <li>
              This is an educational prototype, not a bank tool, security product
              or substitute for official reporting.
            </li>
          </ul>
        </details>

        <details>
          <summary>Privacy in one paragraph</summary>
          <p>
            Analysis happens only after you press a button. Text is held in memory
            for that request; this project does not write it to a database or an
            application log. Screenshots and QR images are read in your browser and
            never uploaded. External reputation checks are off by default and need
            explicit consent. The Android app has no inbox permission, and the
            browser check sees only the text you select.
          </p>
        </details>
      </section>
    </div>
  );
}
