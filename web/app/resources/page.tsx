import type { Metadata } from "next";
import { Academy } from "@/components/Academy";
import { EmergencyCard } from "@/components/EmergencyCard";
import { Tabs } from "@/components/Tabs";
import { ThreatAdvisories } from "@/components/ThreatAdvisories";
import { VideoLibrary } from "@/components/VideoLibrary";
import { formatMetric, SMS_METRICS } from "@/lib/metrics";

export const metadata: Metadata = {
  title: "Resources",
  description:
    "Everyday safety guidance, verified external research and government channels, plus this project's dataset attribution, measurements and limits.",
};

const RESEARCH = [
  {
    kind: "Peer-reviewed paper",
    title: "Contributions to the study of SMS spam filtering",
    body: "Almeida, Gómez Hidalgo and Yamakami (2011), DocEng 2011, pp. 259–262. The paper that introduced the SMS Spam Collection. DOI 10.1145/2034691.2034742.",
    href: "https://doi.org/10.1145/2034691.2034742",
    cta: "Open the DOI record",
  },
  {
    kind: "Dataset",
    title: "UCI SMS Spam Collection",
    body: "5,574 English SMS messages labelled ham or spam, distributed by the UCI Machine Learning Repository under CC BY 4.0. This project normalises exact duplicates before splitting.",
    href: "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
    cta: "Open the dataset page",
  },
];

const GOVERNMENT = [
  {
    kind: "Reporting portal",
    title: "cybercrime.gov.in",
    body: "The Government of India's National Cyber Crime Reporting Portal. File a complaint and keep the acknowledgement number.",
    href: "https://cybercrime.gov.in/",
    cta: "Open the reporting portal",
  },
  {
    kind: "Financial fraud helpline",
    title: "Call 1930",
    body: "The national cyber-fraud helpline for money already transferred. Call immediately, then inform your bank.",
    href: "tel:1930",
    cta: "Call 1930",
  },
  {
    kind: "CERT-In",
    title: "Awareness booklets",
    body: "The Indian Computer Emergency Response Team publishes free awareness booklets, including senior-citizen and AI safety guides, in English and Indian languages.",
    href: "https://www.cert-in.org.in/AwarenessBooklets.jsp",
    cta: "Open the CERT-In booklets",
  },
];

const COVERAGE = [
  ["SMS (English)", "Trained model + fixed rules", "The only channel with held-out measurements."],
  ["WhatsApp / other chat", "Fixed rules + URL structure", "Out of the model's validated domain. No score."],
  ["Email text", "Fixed rules + URL structure", "Out of the model's validated domain. No score."],
  ["Web address", "Structural analysis only", "Never fetched. Reputation is opt-in and off."],
  ["Screenshot", "Browser OCR, then rules", "OCR text is editable before it is checked."],
  ["QR code", "Browser decode, then rules", "Payload is inert. Payments are never started."],
];

function SourceCard({
  kind,
  title,
  body,
  href,
  cta,
}: {
  kind: string;
  title: string;
  body: string;
  href: string;
  cta: string;
}) {
  return (
    <div className="card">
      <p className="eyebrow" style={{ marginBottom: 4 }}>
        {kind}
      </p>
      <h3>{title}</h3>
      <p className="small">{body}</p>
      <a className="btn btn-small mt" href={href} target="_blank" rel="noopener noreferrer">
        {cta}
      </a>
    </div>
  );
}

const practical = (
  <div>
    <h2>Everyday rules that prevent most losses</h2>
    <ul>
      <li>
        <b>No OTP is ever requested by a real bank, police officer or company.</b>{" "}
        A one-time code authorises a transaction; sharing it is the same as paying.
      </li>
      <li>
        <b>Pause any request that creates urgency.</b> "Account blocked today",
        "last chance", "arrest warrant" and "verify within 10 minutes" are pressure
        tactics, not evidence.
      </li>
      <li>
        <b>Verify through a channel you chose.</b> Call the number printed on your
        card or the official app, not the number in the message.
      </li>
      <li>
        <b>Never pay to receive money.</b> A refund, prize, job or government
        benefit never requires a "processing fee", "tax" or "security deposit".
      </li>
      <li>
        <b>Check the address, not the logo.</b> Look at the registered domain
        immediately before the first single slash. A padlock only means the
        connection is encrypted, not that the site is honest.
      </li>
      <li>
        <b>Treat QR codes as unknown links.</b> Scan only codes you expected. A
        payee name inside a QR is typed by whoever made the code.
      </li>
      <li>
        <b>Do not install remote-access apps</b> such as AnyDesk, TeamViewer or
        RustDesk because someone on a call asked you to.
      </li>
    </ul>

    <h3 className="mt-lg">If you are unsure</h3>
    <p>
      Stop the conversation. Take a screenshot, check the message here, then verify
      with a person or an official channel you already trust. Being slow is free;
      a fraudulent transfer usually is not.
    </p>
    <EmergencyCard />
  </div>
);

const research = (
  <div>
    <h2>Research and datasets</h2>
    <p className="muted">
      These links open the publisher or the dataset archive. They are not hosted by
      this project, and their findings are not a claim about this app.
    </p>
    <div className="grid-2 mt">
      {RESEARCH.map((item) => (
        <SourceCard key={item.title} {...item} />
      ))}
    </div>

    <h2 className="mt-lg">Official Indian reporting and awareness channels</h2>
    <p className="muted">
      Use these official channels for reporting or current national guidance. This
      project does not speak for any government body.
    </p>
    <div className="grid-2 mt">
      {GOVERNMENT.map((item) => (
        <SourceCard key={item.title} {...item} />
      ))}
    </div>
  </div>
);

const project = (
  <div>
    <h2>Dataset attribution</h2>
    <p>
      The <b>UCI SMS Spam Collection</b> was assembled in 2011 from Grumbletext,
      Caroline Tagg's PhD corpus, the NUS SMS Corpus and the SMS Spam Corpus v0.1
      Big. After exact normalised de-duplication, 5,144 unique messages were split
      into training, validation and a single held-out test set. The dataset is{" "}
      <b>CC BY 4.0</b> and is not covered by this project's MIT licence. Full
      attribution is in <code>THIRD_PARTY_NOTICES.md</code> and{" "}
      <code>docs/dataset.md</code>.
    </p>

    <h2 className="mt-lg">Our own measurements</h2>
    <p className="small muted">
      Own measurement, evaluated once on {SMS_METRICS.rows} held-out English SMS
      messages. These figures do not estimate performance on modern Indian UPI, OTP,
      KYC, job, investment or digital-arrest messages.
    </p>
    <div className="metrics mt">
      <div className="metric">
        <b>{formatMetric(SMS_METRICS.accuracy)}</b>
        <span>Accuracy · English SMS test split</span>
      </div>
      <div className="metric">
        <b>{formatMetric(SMS_METRICS.precision)}</b>
        <span>Precision · flagged messages that were spam</span>
      </div>
      <div className="metric">
        <b>{formatMetric(SMS_METRICS.recall)}</b>
        <span>Recall · spam messages that were found</span>
      </div>
      <div className="metric">
        <b>{formatMetric(SMS_METRICS.f1)}</b>
        <span>F1 (spam) · harmonic mean</span>
      </div>
    </div>

    <h2 className="mt-lg">What each scanner actually receives</h2>
    <div className="card">
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th scope="col" style={{ textAlign: "left", padding: "8px 10px" }}>
              Channel
            </th>
            <th scope="col" style={{ textAlign: "left", padding: "8px 10px" }}>
              Evidence used
            </th>
            <th scope="col" style={{ textAlign: "left", padding: "8px 10px" }}>
              Boundary
            </th>
          </tr>
        </thead>
        <tbody>
          {COVERAGE.map(([channel, evidence, boundary]) => (
            <tr key={channel}>
              <th
                scope="row"
                style={{
                  textAlign: "left",
                  padding: "8px 10px",
                  borderTop: "1px solid var(--cg-line)",
                  verticalAlign: "top",
                }}
              >
                {channel}
              </th>
              <td
                style={{
                  padding: "8px 10px",
                  borderTop: "1px solid var(--cg-line)",
                  color: "var(--cg-muted)",
                }}
              >
                {evidence}
              </td>
              <td
                style={{
                  padding: "8px 10px",
                  borderTop: "1px solid var(--cg-line)",
                  color: "var(--cg-muted)",
                }}
              >
                {boundary}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>

    <div className="callout warn mt">
      <strong>What the numbers cover</strong>
      <p>
        Only the English SMS classifier has held-out measurements. WhatsApp, other
        chat text, email, URL, screenshot OCR and QR results come from separate
        rules, structure checks or local extraction. They never receive the SMS
        model's score, and this project does not publish one universal fraud
        probability.
      </p>
    </div>

    <details className="mt">
      <summary>Why there is no universal fraud probability</summary>
      <p>
        A single probability across SMS, WhatsApp, other chat text, email, URLs,
        screenshots and QR codes would imply a validated model for every channel. No
        such model exists in this project. Only the English SMS classifier has
        held-out measurements. The other channels return deterministic indicators,
        structural URL findings, local OCR/QR results and curated guidance. Their
        uncertainty is stated qualitatively.
      </p>
      <p>
        This is a deliberate safety choice: a confident-looking universal score
        would be easy to misread as evidence of fraud when it is not.
      </p>
    </details>

    <details>
      <summary>Evaluation boundaries</summary>
      <ul>
        <li>
          Metrics come from the held-out test split of the 2011 UCI English SMS
          corpus.
        </li>
        <li>
          They do not estimate performance on modern Indian UPI, OTP, KYC, job,
          investment or digital-arrest messages.
        </li>
        <li>
          WhatsApp, other chat text and email are out of the model's validated
          domain; no score is shown for them.
        </li>
        <li>
          URL analysis is structural. It never fetches the URL and cannot prove that
          a site is safe.
        </li>
        <li>
          OCR and QR run in the browser; accuracy depends on image quality and the
          extraction is shown for you to correct.
        </li>
      </ul>
    </details>

    <p className="mt">
      <a
        className="btn btn-small"
        href="https://github.com/charan-am/CyberScamDetection/blob/master/THIRD_PARTY_NOTICES.md"
        target="_blank"
        rel="noopener noreferrer"
      >
        Full attribution in the repository
      </a>
    </p>
  </div>
);

export default function ResourcesPage() {
  return (
    <div className="shell page">
      <div className="section-head">
        <p className="eyebrow">Resources</p>
        <h1 style={{ margin: 0, fontSize: "clamp(1.7rem, 3.4vw, 2.4rem)" }}>
          Guidance, sources and honest limits
        </h1>
        <p>
          Practical advice, external research and this project's own evidence are
          kept apart. Nothing external is presented as our own finding.
        </p>
      </div>

      <Tabs
        label="Resources sections"
        items={[
          { id: "practical", label: "Practical guidance", content: practical },
          { id: "research", label: "Research & sources", content: research },
          { id: "project", label: "This project", content: project },
        ]}
      />

      <section id="academy" className="section" aria-labelledby="academy-title">
        <div className="section-head">
          <p className="eyebrow">Cyber safety academy</p>
          <h2 id="academy-title">Five short lessons, five quick checks</h2>
          <p>
            Each lesson takes under a minute. Answer one question to mark it complete;
            progress stays in this browser and no account is created.
          </p>
        </div>
        <Academy />
      </section>

      <section id="videos" className="section" aria-labelledby="videos-library-title">
        <div className="section-head split-head">
          <div>
            <p className="eyebrow">Learn in your language</p>
            <h2 id="videos-library-title">Awareness video library</h2>
            <p>
              Official I4C / Ministry of Home Affairs videos in English, Kannada and
              Hindi. Nothing is fetched from the government server until you press
              Watch.
            </p>
          </div>
        </div>
        <VideoLibrary />
      </section>

      <div id="advisories">
        <ThreatAdvisories />
      </div>

      <div className="callout warn mt-lg">
        <strong>This is an educational prototype</strong>
        <p>
          It is not a bank tool, a security product or a substitute for official
          reporting. A result can be wrong in both directions, and no result is proof
          that a message is safe.
        </p>
      </div>
    </div>
  );
}
