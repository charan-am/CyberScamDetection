# AI CyberGuardian V3.1 â€” release and verification report

Date: 2026-12-14
Status: **implemented on a feature branch; not merged, not deployed, release pending
explicit approval**
Branch: `feature/v3.1-smart-protection`
Base: `master` at `b43d42a` (public V3.0 remains live and unchanged)
Public app while this work is unmerged: `https://charan-cyber-scam-detection.streamlit.app/`
(V3.0)
Version: package/API/UI `3.1.0`; Android `versionName 3.1.0`, `versionCode 4`;
extension `3.1.0`
Production model: unchanged English SMS classifier
(`e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d`,
dataset `7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d`,
F1 0.9394, threshold 0.27)

This report separates what was actually run from what is implemented but still
needs hardware, Docker or an approved deployment. Nothing below converts a
static check into a runtime claim.

## What changed in V3.1

### Website

- Navigation reduced to five sections: **Home, Scan, Protection, Learn, About**.
- Every V3.0 deep link still resolves through an explicit legacy map
  (`detection`, `scan-centre`, `scanner`, `assistant`, `academy`, `awareness`,
  `advisories`, `incident`, `mobile`, `android`, `extension`, `privacy`,
  `install`, `performance`, `analytics`).
- **Home** is compact: small shield, â€œThink before you click.â€, one sentence, one
  primary scan action, six quick scans, one Android/browser protection section,
  emergency links, and three advanced expanders.
- **Scan** exposes six explicit modes (SMS, WhatsApp, Email, URL, Screenshot, QR).
  Results are ordered outcome â†’ indicators â†’ next action/uncertainty â†’ model
  detail expander â†’ URL/QR/OCR detail â†’ evidence/limits expanders.
- **Protection** is tabbed: Android app, Browser extension, Privacy, Install &
  usage, Family & accessibility.
- **Learn** is tabbed: Ask the assistant, Cyber Academy, Awareness library,
  Advisories, Incident Response.
- **About** is tabbed: Overview, Attribution, Performance, Architecture,
  Limitations.
- Footer links only the five sections and keeps â€œDeveloped by Charan A Mâ€ and
  the emergency strip.

### Detection

- New reviewed English rule codes: `qr_request`, `customer_care`, `loan`,
  `marketplace`, `government_scheme`, `romance_emergency`.
- Hindi, Kannada and romanised hints were added for OTP/KYC/job/investment/
  digital-arrest/parcel/loan/customer-care/marketplace/government-scheme
  patterns. They carry `coverage="multilingual_unvalidated"` and display as
  â€œkeyword hint Â· unvalidatedâ€. No multilingual model is claimed.
- Routine bank/transaction alerts, salary credits and genuine interview
  invitations are suppressed when no risk cue is present, reducing obvious
  false positives.
- Indicator display order was extended without changing existing codes.

### Android

- Manifest accepts `text/*`, `image/*` and `ACTION_SEND_MULTIPLE` image shares
  from messaging, e-mail, browser, gallery and screenshot UIs.
- `EXTRA_STREAM` is read first; if a sender (notably Gallery) supplies the image
  only through `ClipData`, the first clip item is used and multi-image shares say
  â€œfirst image onlyâ€. This fallback was added after a real Gallery share failed.
- The app previews the shared text, offers optional on-device redaction of long
  numbers and labelled codes, defaults to local rules (no network), and sends
  hosted analysis only after a reviewed preview plus a consent tick.
- No `READ_SMS`, notification listener, accessibility service, contact access,
  camera permission or storage permission was added.
- Links stay inert text; the app never opens a link or starts a payment.
- Version `3.1.0`, `versionCode 4`.

### Browser extension

- Manifest remains MV3. Permissions are exactly `activeTab` and `contextMenus`.
- New minimal service worker creates **Analyze with CyberGuardian** for selected
  text and opens the extensionâ€™s own popup with only that selection.
- No content script, no page/DOM access, no storage, no cookies/history, no
  background monitoring and no automatic blocking.
- Local rules are the default. Optional hosted analysis requires a public HTTPS
  endpoint, shows the exact JSON body, needs a consent tick, requests access to
  that one origin at send time, omits credentials/cookies, refuses redirects,
  keeps normal TLS validation and times out after 20 seconds.
- `optional_host_permissions` is `https://*/*` and is **not granted at install**.
- New local rules mirror the expanded indicator set; routine alerts and genuine
  messages are not flagged merely for mentioning a bank or money.

## Classification

### VERIFIED WORKING (this branch)

| Area | Evidence |
|---|---|
| Python regression suite | `415 passed, 1 warning in 88.51s` locally (0 failed, 0 skipped). Warning is third-party Starlette/httpx. |
| Model/dataset integrity | `scripts/verify_artifact.py`: Artifact OK, both SHA-256 hashes match, sklearn 1.9.1 local/file match, threshold 0.27 |
| New indicator coverage | 45 indicator tests, including reviewed multilingual labelling and routine-alert negatives |
| Navigation and legacy links | 7 navigation tests covering five sections, old slugs and old session labels |
| Streamlit AppTest | Five sections, six scanners, result ordering, local assistant, Academy, incident checklist, tabbed Protection/Learn/About |
| Extension rule suite | `23 pass, 0 fail` with Node 26.12.1 |
| Extension Python guards | 7 manifest/context-menu/consent/no-network guards pass |
| Extension runtime | Real Chromium: MV3 service worker registered, `contextMenus` available, popup selection handoff, OTP finding, HTTPS-only gate, exact preview, consent gate. Screenshot: `verification/screenshots-v31/extension-popup-v31.png` |
| Android offline rules | `LOCAL RULES SMOKE OK` on desktop JVM: text, URL, expanded rules, genuinely benign bank/interview/salary messages, redaction, honest wording |
| Android emulator runtime | Installed the final V3.1 APK on AVD `CyberDemo` (API 30 x86_64). `ACTION_SEND text/plain` previews the shared text, local check reports OTP/urgency/KYC findings, redaction masks the phone number, OCR is refused while local mode is on. Screenshots `android-share-text.png`, `android-local-result.png` |
| Android image share (real Gallery) | Gallery â†’ Share â†’ AI CyberGuardian loads a 282.1 KB image into the preview with OCR/QR actions (`android-image-share.png`). This exposed and fixed a real bug: Gallery supplies the image via `ClipData` only, not `EXTRA_STREAM` |
| Android hosted analysis + consent | Against local FastAPI on `10.0.2.2:8011`: consent ticked â†’ `POST /v3/scan 200 OK`, model 0.94 vs threshold 0.27 plus separate rule indicators (`android-hosted-result.png`); consent unticked â†’ refusal, no second request (`android-consent-gate.png`) |
| APK artifact | `android/build/outputs/apk/debug/CyberScamDetection-debug.apk`, versionCode 4 / versionName 3.1.0, only `INTERNET`, SHA-256 `FD912103D8461330BBA73CB5F5CA6613BD6B6848D18319353D1BD846A28792C0`, 45,544 bytes |
| Version metadata | package 3.1.0, pyproject 3.1.0, Android 3.1.0/4, extension 3.1.0 |

### VERIFIED IN A REAL BROWSER (V3.1 UI)

See `docs/verification-v3.1.md` for the exact run. The capture covers five
sections at 360/768/1366/1920 px, all six scanner modes, and every tab in
Protection, Learn and About: 20 layout checks with `overflow: 0`, 42 detail
screenshots, and 0 console errors in real Chrome.

### IMPLEMENTED BUT NOT RUNTIME VERIFIED

| Area | Why | How to close |
|---|---|---|
| Real share sheets of WhatsApp/Google Messages/Gmail/Telegram/Instagram/Facebook | Those apps are not installed on the AOSP emulator; Gallery was used for a genuine image share | Install one app on a device and share a test message/image into the app |
| Hosted extension analysis against a deployed API | No public HTTPS FastAPI host exists; no account/purchase authorized | Deploy the API, enter its `/v3/scan` URL, confirm the browser permission prompt and a real response |
| Android hosted analysis against a public API | Same hosting blocker | Configure the endpoint and repeat the device checklist |
| Docker image build/run | Docker is not installed | Build `backend/Dockerfile`, run it, repeat API checks in-container |
| Hindi/Kannada OCR | Only `eng`/`osd` Tesseract data installed | Install and validate the language data before claiming either |

### BLOCKED

- **Physical Android device** â€” no phone or tablet attached; the emulator run
  covers the install, share, rules, redaction, image and hosted paths.
- **Third-party app share sheets** â€” WhatsApp/Gmail/Telegram are not installed on
  the emulator.
- **Docker build** â€” Docker is not installed on this machine.
- **Public API HTTPS host** â€” no hosting account was created or purchased.
- **Hosted extension end-to-end request** â€” blocked on the public API host.
- **Native context-menu mouse click** â€” Chromeâ€™s context-menu surface is not
  automatable; the menu item is verified through the manifest and the registered
  MV3 service worker instead.

## Security and privacy review

- Android permissions remain exactly `INTERNET`.
- Extension static permissions remain exactly `activeTab` and `contextMenus`;
  optional host access is requested per origin only after a user action.
- No content scripts, no background page reading, no storage of analysed text,
  no analytics, no remote code.
- The website still never fetches submitted URLs, never opens links, never starts
  a payment, and keeps reputation `not_checked` unless explicitly configured and
  consented.
- Only SMS receives the trained model score. WhatsApp, e-mail, URL, OCR and QR
  never do. â€œNo indicatorsâ€ is displayed as â€œnot proof of safetyâ€.
- TLS validation is not disabled anywhere.

## Local launch commands

```powershell
cd "C:\Users\Charan A M\CyberScamDetection"
$env:PYTHONPATH="app;src"
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py --server.port 8502
```

```powershell
# Shared FastAPI service for local Android/extension testing
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8001
```

```powershell
# Android debug build (requires Android SDK build-tools + JDK; no Gradle wrapper)
cd "C:\Users\Charan A M\CyberScamDetection"
powershell -ExecutionPolicy Bypass -File android\build_apk.ps1
```

Extension: `chrome://extensions` â†’ Developer mode â†’ Load unpacked â†’
`browser-extension`.

## Safe release plan (not executed)

1. Review the diff on `feature/v3.1-smart-protection`; keep `master` at `b43d42a`.
2. Obtain explicit approval for a release.
3. Merge with `--no-ff` into `master`, push, and let Streamlit Cloud rebuild the
   existing app (do not recreate it).
4. Verify the public app with the V3.1 browser script, including legacy links.
5. Tag `v3.1.0` only after hosted verification.
6. Deploy FastAPI over HTTPS only when hosting is approved and credentials exist;
   then close the Android/extension hosted items above.

## Rollback

- Before merge: delete or keep the feature branch; `master` is untouched.
- After merge: `git revert -m 1 <merge-commit>` and let Cloud rebuild.
- The public V3.0 app and model artifact remain available throughout.
