import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="shell footer-grid">
        <p style={{ margin: 0 }}>
          CG Smart Shield V3.2 · Charan A M · MIT licence · educational prototype
        </p>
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
    </footer>
  );
}
