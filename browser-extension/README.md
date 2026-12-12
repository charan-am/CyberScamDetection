# AI CyberGuardian — Browser Check (Manifest V3)

A small, **local-only** companion to the CyberScamDetection web app. It checks a
message you paste, or the address of the page you are on, using deterministic
rules. It has **no model, no fraud probability and no network code**.

## Install (unpacked, developer mode)

1. Open `chrome://extensions` (or `edge://extensions`).
2. Turn on **Developer mode**.
3. Choose **Load unpacked** and select this `browser-extension` folder.
4. Pin **AI CyberGuardian Browser Check** to the toolbar.

No store listing is published. This is an unpacked developer build, not a Chrome
Web Store release.

## What it does

- **Check a message** — paste SMS / WhatsApp / e-mail text and press
  *Check message*. It looks for OTP or password requests, urgency, prizes,
  advance fees, authority pressure, job/investment/UPI-KYC patterns and links.
- **Check current page URL** — reads the active tab's address **only after you
  press the button**. It parses the address on-device: credentials in the URL,
  raw IP hosts, punycode, odd ports, stacked subdomains, brand look-alikes,
  link shorteners and heavy encoding.
- Shows the **host and registered domain** separately, because the words before
  the real domain can be chosen freely.
- Never opens, fetches or resolves a submitted link or page.
- Never shows a probability, a model score or a "safe" verdict. HTTPS is
  deliberately **not** treated as trust.
- Results are rendered with `textContent`; scanned text is never injected as
  HTML.

## Why there is no API call

The shipped English SMS model is trained on SMS only. Scoring WhatsApp, e-mail
or URLs with it would be an unsupported claim. The extension therefore keeps
rule findings separate and labels them as such. Reputation is **not checked**;
the popup says so. The full app (including the SMS model, OCR/QR manual fallback
and incident checklist) is linked for deeper checks.

## Permissions and privacy

- Permissions: **`activeTab` only**.
- No `host_permissions`, no content scripts, no background service worker, no
  `storage`, no cookies/history/downloads, no remote code.
- The active tab address is read on an explicit click and is not stored,
  transmitted, logged or synchronised.
- Pasted text stays in the popup's memory for the current session. Closing the
  popup discards it.
- The extension has no analytics, tracking pixels or external assets.

## Tests

The rule engine is plain ES modules and is testable with Node's built-in runner:

```cmd
cd /d "%USERPROFILE%\CyberScamDetection\browser-extension"
node --test tests
```

The Python suite also validates the manifest and runs those Node tests when Node
is installed:

```cmd
cd /d "%USERPROFILE%\CyberScamDetection"
.venv\Scripts\python.exe -m pytest tests\integration\test_extension.py -q
```

## Limitations

- Rule-based only. It cannot prove a sender, payee or website is legitimate.
- No live threat-intelligence feed and no Google Safe Browsing call.
- The registered-domain helper uses a short public-suffix list (`.co.in`,
  `.gov.in`, `.co.uk`, etc.); it is not a full Public Suffix List.
- Browser and extension pages do not expose an address; the popup says so.
- This build is not published to a browser store and is not a substitute for
  reporting fraud on **1930** or at <https://cybercrime.gov.in/>.
