import Link from "next/link";
import { BrandMark } from "./BrandMark";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="shell footer-grid">
        <div className="footer-brand">
          <BrandMark size={34} />
          <div>
            <strong>CG Smart Shield</strong>
            <p>Detect. Understand. Protect.</p>
          </div>
        </div>
        <div className="footer-links">
          <Link href="/scan">Scan</Link>
          <Link href="/protection">Protection</Link>
          <Link href="/resources">Resources</Link>
          <a href="https://cybercrime.gov.in/" target="_blank" rel="noopener noreferrer">
            Report fraud
          </a>
          <a href="tel:1930">Call 1930</a>
        </div>
      </div>
      <div className="shell footer-note">
        <p>
          AI CyberGuardian V4.0.0 · CG Smart Shield · Charan A M · MIT licence ·
          educational prototype. Not a bank, government or emergency service. A scan
          can be wrong in both directions; no result proves a message is safe.
        </p>
        <p>
          Reported statistics come from linked PIB releases. Advisories are a curated
          official list, not a live feed.
        </p>
      </div>
    </footer>
  );
}
