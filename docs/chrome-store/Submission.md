# CG Smart Protection · Chrome Web Store draft

Developer: Charan A M · AI CyberGuardian · English · Privacy & Security.
Single purpose: help people spot scam indicators in messages and web links
before sharing credentials or sending money.

**Short description (manifest)**

Check messages and links locally, get practical Ask CG guidance and enable optional link warnings on approved pages.

**Detailed description**

Not sure about a bank request, a prize or a sign-in link? Open CG Smart
Protection from Chrome’s toolbar. Check the current address, select a message
or right-click a link. See why a rule matched and what to do next. No need
to open a suspicious link to check its structure.

Ask CG opens curated guidance beside your page. Ask about OTP requests,
payment scams or reporting fraud in India. Local checks and answers work
offline. Optional hosted checks require a separate review and consent.

Start in manual mode. You can allow warnings for external web links on a
tab or on supported sites. Experimental integrations for WhatsApp Web,
Google Messages and Gmail let you check selected text. Pause or remove
access from Protection Settings. Some pages, redirects and scripted
navigation are not covered. Rules can miss fraud and can flag legitimate
content. Verify important requests independently.

**Privacy practices — owner review required**

- `activeTab`: access the current web address on toolbar invocation.
- `scripting`: retrieve only the user's selection on demand; inject an isolated
  top-frame link guard only after approval.
- `contextMenus`: provide selection and link checks from the right-click menu.
- `storage`: remember opt-in settings, site origins and aggregate dashboard
  activity locally; use session storage for temporary tab/origin associations.
- `sidePanel`: show local Ask CG without replacing the current tab.
- Optional HTTP(S) host patterns permit user-chosen sites for tab warnings,
  specific approved messaging adapters and HTTPS-only hosted endpoints.
  No install-time host grant. A host permission can apply beyond one tab;
  the extension separately enforces the approved scope.
- `externally_connectable`: only the official HTTPS top-level site can request
  a presence echo. This is not authentication and provides no access to checks.
- Remote code: **No**. JS, rules, assets and guidance ship inside the ZIP.
  Optional service responses are data, never executed.
- Disclose personal communications and website content, including user-entered
  URLs and any personal, financial or authentication information users may
  include in submitted content. Review applicable sensitive categories and
  web history URL disclosure with the owner. No browsing-history API, tracking,
  ad use, sale, credit decisions or model training. Only user-requested hosted
  checks transmit reviewed content to the selected service for analysis.
  Confirm service retention, contact and Limited Use declarations before signing.

- Website: https://cg-shield.vercel.app/download
- Privacy: https://cg-shield.vercel.app/extension-privacy
- Support: https://github.com/charan-am/CyberScamDetection/issues

**Review instructions and release notes — 4.1.0**

New compact toolbar, local selection check, permission-aware status, shortened
welcome, Ask CG follow-ups and bounded pending link checks. Chrome 116+.
Extract the ZIP; in `chrome://extensions` enable Developer mode and Load
unpacked from the folder containing `manifest.json`. Pin CG. Try “Please
share your OTP now” in Paste a message or link. Check the warning practice
on the welcome page. Open Ask CG and ask how to report fraud. No account
needed. No real credentials or messages are required.

**Submission checklist · checked 18 December 2026**

1. Owner: verify developer identity, registration, contact address, two-step
   verification, agreements and any required fee. No registration or upload
   has been performed. Upload only `CG-Smart-Protection-4.1.0.zip` after approval.
2. The store assigns an ID. The store archive excludes the unpacked preview's
   public identity key. Confirm the assigned ID and public listing before adding
   that ID to the website's presence check and enabling a store installation link.
3. Attach the 128 px icon, one to five full-bleed screenshots and optional
   small promo. Verify metadata, privacy responses, distribution, rights and
   reviewer instructions. Test the assigned package before public release.

Official references: [Prepare](https://developer.chrome.com/docs/webstore/prepare),
[listing](https://developer.chrome.com/docs/webstore/cws-dashboard-listing),
[assets](https://developer.chrome.com/docs/webstore/images),
[privacy](https://developer.chrome.com/docs/webstore/cws-dashboard-privacy),
[publish](https://developer.chrome.com/docs/webstore/publish).
