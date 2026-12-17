import Link from "next/link";

export const metadata = {title:"CG Smart Protection — Privacy & Permissions"};

export default function Privacy() {
  return <div className="shell page">
    <h1>CG Smart Protection: Privacy &amp; Permissions</h1>
    <p>Chrome extension 4.1 · Charan A M · 18 December 2026</p>
    <section className="card">
      <h2>What stays on your device</h2>
      <p>Local checks use the active address, text you paste or select, and links you choose. Ask CG uses curated guidance. CG does not collect browsing history, read your clipboard, sell data, use advertising trackers or train models on your content.</p>
      <p>Settings, approved origins, counters and the last check’s time, type and level stay in browser storage. Clear activity in Protection Settings. Session approvals and pending checks are temporary. Clear chat or close the panel to discard local conversation content. Uninstall to remove local extension storage.</p>
      <h2>Permissions you control</h2>
      <p>Active tab and scripting let you check an address or selected text. Context menus provide right-click checks. Storage keeps settings and counters. The side panel displays Ask CG.</p>
      <p>Optional website access supports link checks on a tab or approved messaging site. Chrome grants access at host level; CG limits checks to the mode you select. Optional WhatsApp Web link watch examines newly visible links, not chat databases. Pause in the popup, remove approved sites or revoke access in Chrome. Some pages restrict extensions.</p>
      <p>Only the top-level cg-shield.vercel.app website can request a local installation confirmation. The response includes no scan results, activity or account details.</p>
      <h2>When information leaves the browser</h2>
      <p>Hosted checks are optional. Only after you review the payload, approve access to an HTTPS service and consent to sending it does the extension transmit the reviewed text or question. It can contain personal communications, links or sensitive information. Remove private details before sending. The receiving service sees connection metadata including your IP address; its own retention rules apply. The project API uses Vercel and does not save message bodies in an application database. Opening external help links contacts those websites.</p>
      <p>Support and privacy queries: <a href="https://github.com/charan-am/CyberScamDetection/issues">project issues</a>. Do not post personal data. <Link href="/download">Return to CG Smart Protection</Link>.</p>
    </section>
  </div>;
}
