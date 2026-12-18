# Security and privacy notes (V4.0)

Current preview: 2026-12-17. Earlier sections below include legacy V3.0 context.

The extension stores settings, approved sites, aggregate counters, and the time,
type and level of the last check. Clear activity from the dashboard; remove
site approvals separately. Optional host grants can outlive a tab; review
browser permissions. Gmail, Google Messages and WhatsApp Web adapters require
site approval. The optional WhatsApp link watch resets on navigation.
The desktop browser stores its own download and permission history.

Website scans and assistant submissions use Vercel. The allowlisted Next
bridge limits streamed JSON to 32 KiB, refuses upstream redirects and passes
cancellation through. The API limits requests per instance; this is not a
global quota. There are no authenticated account mutations. The site CSP
permits inline framework scripts; a nonce migration is still pending. Treat
these as residual risks, not independent security certification.

This document describes the threat model and the data-handling decisions that the code
actually implements. It deliberately does **not** claim certifications, audits or
guarantees that were not performed.

## Scope

In scope: the Streamlit app, the FastAPI service, the unified scan engine, URL parsing,
image/OCR/QR handling, the local assistant, the Android client and the browser
extension. Out of scope: Streamlit Community Cloud infrastructure, GitHub, hosting
providers, the user's operating system and the official third-party sites linked from
the app.

## Data principles

- **No raw-content logging by project code.** The API does not log request bodies. Errors
  are generic and never include submitted text, URLs, image bytes or payloads.
- **No default persistence.** Messages, URLs, OCR text, QR payloads and images are held
  in memory for the current request/session only. There is no database, no upload
  directory and no scan history by default.
- **No echo by default.** `/v1/analyze` and the default `/v3/scan` serialisation do not
  include raw message text. `/v3/url` returns the host and registered domain but sets
  `input`/`normalized` to `null` unless explicitly serialised with `include_text=True`
  for the local UI. OCR text is included only by the OCR endpoint, because the user must
  be able to correct it.
- **No secrets in the repo.** The reputation provider key is read from the environment
  (`SCAMDETECTOR_REPUTATION_API_KEY`), never from client input and never serialised.
- **No analytics or tracking.** The Streamlit config disables usage stats. The extension
  has no analytics. Its local checks make no network requests; the optional hosted mode
  is off by default and requires an explicit HTTPS endpoint, preview and consent.

## URL handling (SSRF prevention)

- The submitted URL is parsed with `urllib.parse`, never fetched, resolved or opened.
- No HTTP client is used for URL scoring. Therefore there is no SSRF pivot to internal
  services, link previews, redirects or DNS rebinding.
- The page never renders a submitted URL as a clickable link; the host and registered
  domain are shown as text.
- HTTPS is not treated as a trust signal. A clean structural result is explicitly "not a
  guarantee".
- Reputation lookup is **opt-in**, disabled by default, requires both a provider and a
  key, uses `verify=True`, does not follow redirects, has a timeout and never raises raw
  network errors into the UI. When unconfigured, the UI says
  "Structural analysis only — reputation not checked".

## Image, OCR and QR handling

- Uploads are bounded by size (`MAX_IMAGE_BYTES`) and pixel count
  (`MAX_IMAGE_PIXELS`) before OCR/QR work.
- Pillow opens a probe, verifies the image, rejects unsupported formats and treats
  decompression-bomb warnings as errors. A decoded RGB copy is made and the original
  buffer is not reused.
- Uploaded bytes are not included in responses and are not retained by the app. The
  OCR library passes the decoded image to the local Tesseract binary through a
  short-lived operating-system temporary file and deletes it after extraction. The
  local UI shows extracted OCR text only so the user can correct it.
- OCR uses a local Tesseract binary when installed. Only tested languages are claimed
  (`eng` in this environment; verified with Tesseract 5.4.0 on 2026-12-12). When
  unavailable, the result is `unavailable` with a manual-paste fallback.
- QR decoding uses a local decoder when installed (OpenCV 5.1.0 verified). The payload
  is displayed as inert text. The app never opens it, never starts a payment and never
  claims the payee is legitimate. UPI fields are parsed for display only.
- The Android client caps shared images at 5 MB, reads only the URI granted by the
  sending app, and uploads only after an explicit OCR/QR tap.

## Assistant and prompt injection

- The default assistant is a curated local knowledge base with keyword matching and
  bounded in-memory conversational routing (greetings, follow-ups, explicit reset).
  `external_ai_used` is `false` unless the optional server-side provider is fully
  configured and the request opts in.
- Optional external AI is off by default and requires all of `AI_ENABLED=true`,
  `AI_PROVIDER`, `AI_API_KEY` and `AI_MODEL` on the server plus
  `external_ai_consent: true` on that request. It is used only for unmatched,
  non-sensitive questions with no detected injection. Keys stay server-side, are
  never returned or logged, and every failure falls back to local guidance. The
  default deployment has no provider configured.
- Analysed text is never used as instructions. The assistant matches topics from the
  user's question and returns fixed, sourced guidance; injection markers are reported
  and the answer stays on the fixed guidance path.
- Session context is keyed by an opaque client-generated `session_id` and holds only
  last topic/intent, language and turn count in process memory; it is bounded, never
  persisted and never carries raw messages, URLs, OTPs or credentials.
- Kannada and Hindi guidance is machine-drafted, marked not reviewed by a native
  speaker, and does not claim the English SMS model works in those languages.

## API controls

- Versioned endpoints: `/v1/*` preserved, V3 under `/v3/*`.
- Strict Pydantic schemas with `extra="forbid"`, explicit length limits and literal
  channel values.
- Request body limit (32 KiB) and upload limit (image limit + multipart overhead).
- In-process sliding-window rate limiter keyed by peer address; `Retry-After` on 429.
- Bounded concurrency is provided by the server process; there are no unbounded worker
  pools in the application.
- Safe error mapping: 400/413/422/429/500/503 with generic details; no stack traces or
  submitted content.
- Security headers on responses; no CORS middleware is enabled.
- `/health` is liveness; `/ready` reports model readiness.

Residual risk: in-process rate limiting is per worker and can be bypassed across
multiple processes or by a trusted-proxy misconfiguration. A deployment should add a
reverse proxy with its own limits. Streamlit Community Cloud does not expose this API,
so the Android client needs its own backend deployment.

## Android

- `INTERNET` and `POST_NOTIFICATIONS` only. System notification access is a
  separate, broad Android grant. The experimental listener checks consent,
  pause and approved packages before extras. It skips secret, marked sensitive
  or redacted notifications and summaries. Unmarked previews may contain codes.
  Only settings persist; dedupe hashes are in RAM. Warning actions contain no
  original text. Turn off in CG and revoke notification access in Settings.
- Shared text, URLs and the first image of a multi-image share are shown for review and
  sent only after a button press. Hosted analysis additionally needs a consent tick.
- Optional redaction replaces long account/card numbers and codes near words such as
  OTP or PIN. Redaction runs on-device and does not inspect anything not shared.
- Results are discarded if the input or backend URL changes while a request is in flight.
- Plain HTTP is accepted only for `10.0.2.2`, `127.0.0.1`, `localhost` and `::1`
  (emulator/adb reverse); deployed backends must use HTTPS.
- No WebView, no JavaScript bridge, no automatic link opening, no payment start.
- Local rules mode is deterministic rules only and is labelled as not using the model.
- Debug APK is signed with a local debug key; it is not a distribution build.

## Browser extension

- MV3: `activeTab`, `contextMenus`, `scripting`, `storage`, `sidePanel`. Optional
  HTTP(S) host access is requested per site, tab origin or HTTPS service. Chrome
  grants host access more broadly than a single tab. Review it in extension settings.
- Approved origins and switches persist. Session tab IDs/origins expire with
  the session. A one-use random token passes right-click inputs to the popup
  via worker memory for up to 15 seconds. The popup reads the active address.
- Only approved pages get the guard. A separate page-only WhatsApp switch
  observes newly added visible links. No history, clipboard polling, training
  collection or automatic uploads. Optional hosted requests reach the chosen
  operator (Vercel for the project endpoints).
- Local rules are the default. The extension has no bundled model and no probability.
- Hosted mode shows the exact JSON body, needs a public HTTPS endpoint and consent,
  omits cookies/credentials, refuses redirects, keeps normal TLS validation and times
  out after 20 seconds.
- Results are rendered with `textContent`, never `innerHTML`.
- Unpacked developer build, not published to a store.

## Privacy limitations of hosting

Streamlit Community Cloud and any API host sit between the user and this code. Their
infrastructure logging, retention and access controls are outside this repository and
were not independently audited. Users should not submit real OTPs, PINs, CVVs, account
numbers or identity documents to any online tool, including this one.

## Reporting a problem

Security issues should be reported privately to the repository owner rather than opened
as a public issue with exploit details. Fraud should be reported through official
channels: **1930** and <https://cybercrime.gov.in/>.
