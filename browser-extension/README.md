# CG Shield — Browser Protection (Manifest V3, V3.2)

A small, **local-first** companion to the CG Smart Shield web app. Check the text you
select on any page, a message you paste, or the address of the page you are on, using
deterministic rules. It has **no model, no fraud probability and no automatic upload**.
Hosted analysis is optional and always requires a reviewed preview.

## Install (unpacked, developer mode)

1. Open `chrome://extensions` (or `edge://extensions`).
2. Turn on **Developer mode**.
3. Choose **Load unpacked** and select this `browser-extension` folder.
4. Pin **CG Shield - Browser Protection** to the toolbar.

No store listing is published. This is an unpacked developer build, not a Chrome Web
Store release.

## What it does

- **Check selected text** — highlight a suspicious sentence, SMS, WhatsApp, Telegram or
  e-mail text, right-click and choose **Check selection with CG Shield**. The extension
  opens its own popup with only that selection, runs the local rule engine and clears
  the selection from the window address.
- **Check a message** — paste SMS / WhatsApp / Telegram / e-mail / other chat text and
  press *Check message*. It looks for OTP or password requests, urgency, prizes, advance
  fees, authority pressure, fake jobs, investment promises, UPI collect requests, QR
  receive traps, customer-care/remote-access fraud, fake loans, marketplace tricks,
  government-scheme bait, romance/emergency requests, parcel scams and links.
- **Check current page URL** — reads the active tab's address **only after you press
  the button**. It parses the address on-device: credentials in the URL, raw IP hosts,
  punycode, odd ports, stacked subdomains, brand look-alikes, link shorteners and heavy
  encoding.
- Shows the **host and registered domain** separately, because the words before the real
  domain can be chosen freely.
- Leads with the **outcome, then why, then the next action**; supporting findings stay in
  the list below.
- Never opens, fetches or resolves a submitted link or page.
- Never shows a probability, a model score or a "safe" verdict. HTTPS is deliberately
  **not** treated as trust.
- Results are rendered with `textContent`; scanned text is never injected as HTML.
- Routine bank/transaction alerts, salary credits and genuine interview invitations are
  not flagged merely for mentioning money or a bank. English patterns are reviewed; other
  languages are not claimed.

## On, paused and off

The popup shows the current state and two controls:

- **On** — the selection menu is available and manual checks work.
- **Paused** — the selection menu is removed and automatic entry points stay quiet. You
  can still open the popup yourself and resume.
- **Off** — the popup explains that protection is off and refuses to check anything.

There is no background page reading: the extension never runs on a tab's content
without your action.

## Optional hosted analysis

The extension is fully local by default. Open **Optional: send for hosted analysis** only
if you run a compatible HTTPS service:

1. Enter a **public HTTPS** endpoint. For this project's verified V3.2 service use
   `https://cg-shield.vercel.app/api/v3/scan`. HTTP, loopback, private and `.local`
   hosts, and URLs with embedded credentials, are refused.
2. Review the **exact JSON body** shown in the panel. It contains only `kind`, `text`
   (bounded to 4,000 characters) and `consent_reputation: false`.
3. Tick the consent box and press **Send reviewed text**. The browser asks for access to
   that one origin; if you refuse, nothing is sent.
4. The request omits cookies and credentials, refuses redirects, uses normal TLS
   validation (never disabled) and times out after 20 seconds. The extension keeps no
   stored copy.

The hosted response is labelled as a server result. It is still rules and, for SMS only,
the English model configured on that server — never a universal probability. The
extension itself does not bundle the model.

## Permissions and privacy

- Permissions: **`activeTab`**, **`contextMenus`** and **`storage`**.
- `storage` keeps only the **on/paused/off state**. No message text, URL, page content or
  history is stored or synchronised.
- Optional host access: **`https://*/*`**, ungranted at install. Access is requested for
  the exact origin only when you use hosted analysis.
- No static `host_permissions`, no `all_urls`, no content scripts, no cookies/history/
  downloads, no remote code.
- The active tab address is read on an explicit click and is not stored, transmitted,
  logged or synchronised.
- A right-click selection is held in the popup window for that check and is cleared from
  the address on load. Nothing is collected in the background.

## Tests

The rule engine and hosted-request guards are plain ES modules and are testable with
Node's built-in runner:

```cmd
cd /d "%USERPROFILE%\CyberScamDetection\browser-extension"
node --test tests
```

The Python suite also validates the manifest, context-menu, state and consent guards, and
runs those Node tests when Node is installed:

```cmd
cd /d "%USERPROFILE%\CyberScamDetection"
.venv\Scripts\python.exe -m pytest tests\integration\test_extension.py -q
```

## Known automation limit

The popup, selection flow, local results and hosted validation were exercised in a real
Chromium build. The native Chrome context-menu surface itself cannot be clicked by browser
automation, so the menu item is verified from the manifest and service-worker registration
rather than by an automated mouse click through Chrome's UI.

## Limitations

- Rule-based only. It cannot prove a sender, payee or website is legitimate.
- No live threat-intelligence feed and no Google Safe Browsing call.
- The registered-domain helper uses a short public-suffix list (`.co.in`, `.gov.in`,
  `.co.uk`, etc.); it is not a full Public Suffix List.
- Browser and extension pages do not expose an address; the popup says so.
- This build is not published to a browser store and is not a substitute for reporting
  fraud on **1930** or at <https://cybercrime.gov.in/>.
