# CG Smart Shield — CyberScamDetection (V4.0)

**[CG Smart Shield 4.0](https://cg-shield.vercel.app/)** adds guided installation, a practice warning, experimental Gmail selection checks,
Ask CG and the experimental Android CG Notification Shield. Start with
[Download Centre](https://cg-shield.vercel.app/download), the [browser guide](browser-extension/README.md)
or [Android setup](android/README.md). See [verification and limitations](docs/V4.md),
[model card](docs/model-card.md), [API](docs/api.md), [privacy](docs/security-privacy.md)
and [store checklist](docs/distribution-v4.md).

Before building the website from source, build Android as described below, then
run `python tools/package_extension.py` at the repository root. The Download
Centre imports metadata from those generated files. Deploy via Vercel CLI
from the prepared workspace; a Git-only checkout excludes binaries.

An explainable machine-learning application that classifies English SMS messages as
ordinary (ham) or scam-like (spam), explains the model's decision, and helps Indian
users check messages, links, screenshots and QR codes, learn to recognise scams, and
respond after a fraud attempt.

**Developed by Charan A M.**

The project was built as a PBL (project-based learning) submission. It is a genuine
end-to-end ML system: a real public dataset, reproducible training, a checksummed model
artifact, a tested browser interface, a native Android client, a local-first browser
extension, and documented performance measured on held-out data. No metric in this
repository is invented.

V3.2 introduced **CG Smart Shield**: the production English SMS model and its artifact
stay unchanged while CG branding, a four-section interface, a Next.js/React/TypeScript
frontend on Vercel that talks to the existing FastAPI engine through Vercel Services,
local-first Android notifications and browser checks, and in-browser document/QR
extraction were added.

V3.3.0 is the **Premium Edition**. It is a light, senior-friendly redesign (palette
`#F7FAFD` / white / `#EEF5FC`, navy `#102745`, blue `#2563EB`, cyan `#0891B2`, danger red,
amber, green) with a new dimensional CG shield logo, larger type and touch targets,
visible emergency access on every page, reduced-motion support, and responsive layouts
from 360 px to 1920 px. It adds:

- **Verified cybercrime statistics** from official PIB releases (PRID `2226441`,
  11 Feb 2026 and PRID `2287039`, 21 Jul 2026): 19,18,835 complaints / ₹22,848 crore
  reported in 2024; 24,02,579 / ₹22,495 crore in 2025; more than ₹11,158 crore saved
  across 32.80 lakh+ complaints to 30 June 2026. Trend arrows are computed from the
  published pairs, never guessed, and each card links to its source.
- **Recent official advisories** (five curated records with real PIB links, clearly
  labelled as a curated list, not a live feed).
- **Awareness video library** in English, Kannada and Hindi using only official
  I4C / Ministry of Home Affairs MP4 files (18 links, six per language, all checked
  with HTTP 206 `video/mp4`). Videos load only when the user presses Watch; failures
  fall back to the official source page. Topics without a verified video show clearly
  labelled project-authored safety text pending native review instead of a mislabelled
  clip.
- **Sentry**, a floating conversational assistant (not a separate page, never opens
  automatically) with natural greetings, bounded session follow-ups, short steps,
  working action links, official sources, read-aloud, clear/reset, Escape close and
  a bottom sheet on phones. It reuses `/v3/assistant`, answers from the curated
  local knowledge base by default, and never persists conversations. Optional
  server-side external AI is off by default and requires explicit per-request
  consent only for unmatched, non-sensitive questions; failures fall back locally.
  Kannada/Hindi drafts are marked unreviewed. Read-aloud uses the matching local
  voice when available.

Every model, rule, URL, OCR and QR layer stays visibly separate; no single "fraud
probability" is claimed across channels because no model was validated on them, and no
result says a message is "safe".

Hosting: **Vercel** (Hobby, one project with two services) at
<https://cg-shield.vercel.app>, with the public API at
<https://cg-shield.vercel.app/api>. The V3.3 rollback deployment
`dpl_B79CrPS32kcgvdj6suerGv1dpvXi` is promoted from the verified preview build of
commit `83384fd09b1ff58a078ceae3d1b983f7aa9a617e`. The V3.0 Streamlit app remains live
at <https://charan-cyber-scam-detection.streamlit.app/> as a fallback; `master` was not
merged or rewritten. See `docs/vercel-deployment.md`, `docs/verification-v3.3.md`,
`docs/verification-v3.2.md` and `docs/VERSION_RECOVERY.md`.

---

## What the application does

Four user-facing sections in the V3.2 web app (`web/`, Next.js App Router):

| Section | Contents |
|---|---|
| **Home** | "Think before you click.", verified cybercrime statistics, recent official advisories, awareness videos, six scanner cards, protection cards and emergency help |
| **Scan** | Messages (SMS, WhatsApp, email, other text), Links, Images & QR (browser OCR and QR decode, with editable extracted text). Outcome first, then why, then the next action |
| **Protection** | Android Share & Analyze, CG Shield browser extension, accessibility toggles, privacy table and emergency steps |
| **Resources** | Practical guidance, verified external research and government channels, plus this project's dataset attribution, own measurements and limits |

The Streamlit V3.2 interface in `app/` keeps the same four sections as a fallback and
for local use; legacy V3.0/V3.1 page links are mapped.

The analysis layers are deliberately kept separate and labelled in the interface:

1. **SMS model prediction and explanation** — logistic-regression coefficients × TF-IDF
   values, only for English SMS-like text.
2. **Deterministic rule indicators** — links, OTP requests, prize claims, urgency,
   payment requests, authority pressure and similar patterns. These are not model output.
3. **Structural URL analysis** — host, registered domain, credentials, punycode, odd
   ports, shorteners and look-alikes. URLs are never fetched, so the app cannot be used
   for SSRF, and HTTPS is never treated as trust.
4. **Local-first OCR/QR** — bounded image validation. On Vercel the API has no
   Tesseract binary, OpenCV or pyzbar, so screenshots are read with Tesseract.js and QR
   codes with jsQR **inside the browser** using self-hosted assets; only the extracted
   text or decoded payload is sent for analysis. The Streamlit fallback still uses
   local Tesseract/OpenCV when installed. Images are never uploaded or retained.
5. **Curated awareness and incident guidance** — from `content/*.json` and the local
   knowledge base, independent of every model.

The classifier is **English SMS-only**. WhatsApp and e-mail text receive rules but no
model score and are marked `not_validated`; URLs, screenshots and QR images never
receive the SMS model's score. Kannada awareness content exists but is marked
`reviewed: false` until a Kannada speaker verifies it. The dataset assessment is in
`docs/kannada-assessment.md`.

---

## Quick start (Windows, CMD)

Requirements: Windows, [uv](https://docs.astral.sh/uv/), network access for the first
setup. Python 3.12.16 is installed and pinned by uv; Python 3.14 is rejected by the
test suite. Use `uv pip`, never bare `pip` (blocked on the development machine), and
launch Streamlit through `python -m streamlit` (the `.exe` launcher may be blocked by
Application Control).

```cmd
cd /d "%USERPROFILE%\CyberScamDetection"
uv venv --python 3.12.16 .venv
.venv\Scripts\activate
uv pip install -r requirements.txt -r requirements-dev.txt
uv pip install -e .
python -m pytest
python -m streamlit run app\streamlit_app.py
```

After setup, `run_v3.bat` is the one-click launcher: it skips busy ports, waits for
the app to be healthy and opens the browser. Add `--with-api` to start the FastAPI
service too, or `--no-browser` in scripts. The manual command above still works.

The trained artifact is committed, so the app runs immediately after setup. If you want
to reproduce training from the raw dataset:
```cmd
python scripts\get_data.py
python scripts\prepare_data.py
python scripts\train_model.py
python scripts\verify_artifact.py
```

`python -m pytest` runs the full suite (437 tests). The expected result is
`437 passed, 1 warning`; the warning is a third-party Starlette/httpx
deprecation note, not project code.

### Vercel web app (Next.js + FastAPI service)

V3.2's primary host is Vercel. One project declares two **Vercel Services** in the
root `vercel.json`: `frontend` (`web/`, Next.js) and `backend` (`api/`, FastAPI,
private via the `BACKEND_URL` service binding). `/api/*` is the public API prefix for
post-deploy Android/extension configuration; `/pyapi/*` is the Next.js server-side
bridge used by the browser. See `docs/vercel-deployment.md`.

```cmd
:: after changing Python code, regenerate the self-contained api/ service copy
python tools\sync_vercel_api.py

:: frontend checks and production build
cd web
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
cd ..

:: local production-style run (API terminal, then web terminal)
.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8001
set BACKEND_URL=http://127.0.0.1:8001
npm.cmd --prefix web start -- -p 3005
```

Server-side Tesseract/OpenCV/pyzbar are not installed in the Vercel function, so the
web app uses browser-side OCR (Tesseract.js) and QR decoding (jsQR) with self-hosted
assets in `web/public/tesseract`. The hosted deployment is live at
<https://cg-shield.vercel.app>; `docs/verification-v3.2.md` records the API, browser,
OCR/QR and mobile checks, and `docs/vercel-deployment.md` lists the known limits.

### Android app, browser extension and HTTP API

The same analysis service also backs a native Android **Share & Analyze** app, a
local-first Manifest V3 browser extension, and a versioned HTTP API:

```cmd
:: start the API used by the Android app
.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000

:: build the debug APK (Android SDK build tools + JDK)
powershell -ExecutionPolicy Bypass -File android\build_apk.ps1

:: run the browser-extension rule-engine tests (Node.js)
cd browser-extension
node --test tests
```

The Android app receives shared text, a URL or an image from any app's share sheet,
shows an editable preview, can redact visible long numbers and codes, and sends
nothing until the user acts. Local rules are the default; hosted analysis needs a
reviewed preview and a consent tick. SMS uses `/v3/scan` and may receive the English
SMS model; WhatsApp and e-mail are marked `not_validated` and receive rules only;
links go to `/v3/url` and are never opened; images go to `/v3/ocr` or `/v3/qr` with a
5 MB cap. It requests `INTERNET` and `POST_NOTIFICATIONS`, never reads the SMS inbox and never opens links.
"Local rules only" runs deterministic rules on-device and states that the model was not
run.

Android notification access is separate from sharing. Enable it in Settings, opt in
and select source apps to check new previews locally. Disable or pause in the app.

The browser extension adds right-click text and link checks, manual scans, and
optional page scripts for explicitly approved tabs or sites. Local rules are the
default. Hosted analysis is optional: the
panel shows the exact JSON body, requires a public HTTPS endpoint and a consent tick,
and asks for that one origin at send time. It is an unpacked developer build, not a
store release.

See `docs/api.md`, `docs/security-privacy.md`, `android/README.md` and
`browser-extension/README.md`.

---

## Results (measured, not estimated)

Trained on 4,115 messages, threshold chosen on a 514-message validation split, evaluated
**once** on a 515-message test split that no earlier step used.

| Metric (test split) | Value |
|---|---|
| Accuracy | 0.9845 |
| Precision (spam) | 0.8986 |
| Recall (spam) | 0.9841 |
| F1 (spam) | 0.9394 |
| ROC-AUC | 0.9981 |
| PR-AUC | 0.9889 |

Confusion matrix: 445 true ham, 7 false spam, 1 missed spam, 62 true spam.

| Model (same test split) | Precision | Recall | F1 |
|---|---|---|---|
| TF-IDF + Logistic Regression | 0.8986 | 0.9841 | **0.9394** |
| Majority class (always ham) | 0.0000 | 0.0000 | 0.0000 |
| Single-keyword rule | 0.5843 | 0.8254 | 0.6842 |

Full details are in `reports/metrics.json`, `reports/baseline_comparison.csv`,
`reports/confusion_matrix.csv` and `docs/model-card.md`.

The dataset is small, from 2011, and SMS-only. These numbers describe performance on
that dataset, not on modern WhatsApp, email or voice scams.

---

## Repository layout

```
CyberScamDetection/
├── .github/workflows/ci.yml       # tests, extension checks and artifact guards
├── app/
│   ├── streamlit_app.py           # the only Streamlit entry point
│   └── ui/                        # navigation, V3 pages, theme, components
├── android/
│   ├── app/src/main/              # Java client: text/image share, OCR/QR, offline rules
│   ├── tools/                     # desktop JVM smoke tests
│   ├── build_apk.ps1              # SDK-build-tools-only debug APK build
│   └── README.md
├── backend/
│   ├── Dockerfile                 # independent FastAPI HTTPS deployment
│   └── README.md
├── browser-extension/             # Manifest V3 popup, context menu and Node tests
├── content/                       # curated awareness and reporting data
├── data/                          # raw UCI corpus, generated splits (git-ignored)
├── docs/
│   ├── api.md                     # v1 and v3 endpoints
│   ├── architecture.md            # layers, data flow, module responsibilities
│   ├── security-privacy.md        # threat model and data handling
│   ├── verification.md            # test and runtime evidence
│   └── ...
├── models/                        # checksummed joblib artifact
├── reports/                       # metrics, baselines, conflict reports
├── scripts/                       # get_data, prepare_data, train_model, verify_artifact
├── src/scamdetector/              # domain package (no Streamlit imports)
│   ├── engine.py                  # universal six-channel analysis + serialiser
│   ├── indicators.py / urls.py    # deterministic rules and structural URL parsing
│   ├── images.py / ocr.py / qr.py # bounded images and optional local tools
│   ├── reputation.py              # consent-only provider adapter
│   ├── assistant.py / academy.py  # local knowledge base and lessons
│   ├── incident.py / advisories.py# incident plans and provenance-tagged guidance
│   ├── service.py                 # shared v1 SMS pipeline
│   └── ...                        # data, features, training, prediction, explanation
└── tests/                         # unit, integration, extension and Android guards
```

Training code never imports Streamlit. The app never trains: it loads
`models/scam_clf.joblib` only after verifying its SHA-256, and refuses artifacts whose
scikit-learn major/minor version differs from the installed one.

---

## Dataset

**UCI SMS Spam Collection** — Almeida, T. A., Gómez Hidalgo, J. M., and Yamakami, A.
(2011). *Contributions to the study of SMS spam filtering: new collection and results.*
Distributed by the UCI Machine Learning Repository under **CC BY 4.0**.

- 5,574 raw messages (4,827 ham, 747 spam), SHA-256 verified on download.
- 430 exact duplicate messages removed before splitting; 0 conflicting labels.
- 5,144 unique messages split 4,115 / 514 / 515 (train / validation / test), stratified.
- Zero overlap between splits, asserted by an automated leakage test.

Attribution and integrity details: `data/README.md`, `docs/dataset.md`,
`THIRD_PARTY_NOTICES.md`.

---

## Testing

```cmd
python -m pytest
python -m pytest -m "not slow"
```

The suite covers data parsing and integrity, canonical dataset bytes, dedupe and leakage,
threshold selection, artifact checksum and version checks, prediction validation, script
and mixed-script routing, whole-word rule matching, contextual topic selection, stale-
result invalidation, gauge conversion and its disclaimer, explanation direction,
presentation strings, content schema and review flags, the V3 channel engine, URL
structural analysis, OCR/QR fallbacks, reputation consent, the local assistant, academy
grading, incident checklists, advisories, all `/v3` endpoints, the five-section Streamlit
app through `streamlit.testing.v1.AppTest`, the browser-extension manifest, context-menu
and hosted-consent guards plus its Node rule-engine tests, and the Android
manifest/offline-rule smoke test.

The Node test runner is used only for the extension. It is not required to run the
Streamlit app.

### V3.3.0 runtime evidence

- Python suite: 437 passed. Web data/version/route tests: 8/8. Extension Node tests: 23/23.
- Local production build verified in real Chrome at 360, 390, 768, 1024, 1366 and 1920
  px: no horizontal overflow, six scanners, verified stats, advisories, videos, Sentry
  (open, local answer, read-aloud control, Escape, mobile sheet), language selection to
  Kannada filtering, scan deep links (`group` + `mode`), WhatsApp and URL scans, all
  anchors, emergency links.
- Hosted preview verified with 64/64 real-browser checks (temporarily disabling Vercel
  Authentication for the check, then restoring it). Production verified with the same
  64/64 checks, 0 console errors, 0 page errors, 0 failed requests and 0 unexpected
  external hosts; `/pyapi/health` and `/api/health` both report `3.3.0`.
- Additional production probes: video failure fallback shows the official page link;
  Sentry discloses English-only answers and uses an English voice when Kannada is
  selected; emergency links `tel:1930` and `cybercrime.gov.in` are present on every page.
- Exact results, screenshots, limitations and rollback: `docs/verification-v3.3.md`.
  APKs, keystores and screenshots are local build artifacts and are gitignored.

### V3.1 runtime evidence

- Website: 20 real-Chrome layout checks across five sections at 360/768/1366/1920 px,
  42 tab/scan screenshots, 0 horizontal overflow and 0 console errors.
- Extension: unpacked MV3 build loaded in real Chromium; service worker and
  `contextMenus` registered, selection handoff, local findings, HTTPS-only gate and
  exact-request consent preview exercised.
- Android: `3.1.0` APK installed on an API 30 emulator; shared text previewed and
  checked with offline rules, redaction applied, Gallery image share loaded, and
  consent-gated hosted analysis returned `POST /v3/scan 200 OK`.
- Exact results and screenshot names: `docs/verification-v3.1.md`. APKs, keystores
  and screenshots are local build artifacts and are gitignored.

---

## Privacy

The application's own code does not intentionally store submitted messages, links,
screenshots or QR payloads. Content is held in memory for the current session, used to
produce the result you see, and is not written to disk by this code. Default API
serialisation does not echo raw message text or the full submitted URL. Links, emails,
amounts and phone numbers are replaced with placeholders before text reaches the SMS
model. Rate-limited requests are counted without logging content.

What happens next depends on where the app runs:

- **Local execution** — text, URLs and images are processed by the Python process on
  your own machine. Inference uses the bundled model; OCR/QR use local optional tools
  when installed. There is no external AI service, no paid API and no analytics.
- **Streamlit Community Cloud** — content is sent to Streamlit's servers so the app can
  render a result. This project's code still does not persist content or call an
  external inference API, but Streamlit's infrastructure logging, retention and access
  controls are outside this codebase and have not been independently verified here.
- **Reputation** — an external reputation provider is contacted only when the user
  explicitly consents **and** the deployment has configured a provider and key. Otherwise
  the UI says "Structural analysis only — reputation not checked."
- **Assistant external AI** — off by default. Only if the deployment configures a
  server-side provider and a visitor explicitly consents can an unmatched,
  non-sensitive assistant question be sent to that provider; failures fall back to
  local guidance. The browser extension's hosted mode sends only the typed question
  and does not opt in to external AI.
- **Android** — the app sends approved text/images to the backend URL you configure. Local
  rules run without a network. It has no SMS-inbox permission, does not save content and
  does not log it.
- **Browser extension** — local by default; stores settings and session tab grants. The
  selection you right-click is passed to the extension popup for that check only. Hosted
  analysis is opt-in, shows the exact body and requests one HTTPS origin at send time.

Never submit a real OTP, PIN, card number or bank account number to any online tool.
Deployment notes are in `docs/deployment.md`; the full data-handling notes are in
`docs/security-privacy.md`.

---

## Limitations

- English SMS detection only; Kannada messages are recognised but deliberately not
  scored, and romanised Kannada is not supported at all. WhatsApp, e-mail, URL,
  screenshot and QR results are rule/structural layers, not a validated fraud model.
- Dataset from 2011; modern scam channels (WhatsApp, RCS, email, voice, deepfakes) are
  out of distribution.
- Binary ham/spam classification; it does not identify scam type and cannot confirm
  that a message is a crime.
- The score is uncalibrated. The 0-10 gauge is a linear display rescaling of raw model
  output — not a probability, not a percentage and not a risk band.
- 1 of 63 spam messages in the test split was missed; 7 ham messages were flagged.
- URL findings are structural only. No page is fetched, no reputation is checked unless
  explicitly consented and configured, and HTTPS is not treated as trust.
- OCR/QR use optional local tools. They were genuinely verified on 2026-12-12 with
  Tesseract 5.4.0 (`eng` only) and OpenCV 5.1.0; when a tool is absent the honest
  `unavailable`/`manual_required` fallback still applies. No OCR language beyond
  English is claimed.
- Kannada and Hindi family guidance are drafts and are labelled review-pending.
- The browser extension is an unpacked MV3 build, not published to a store.
- Screenshots for the V3 verification were captured with a real browser at 360, 768,
  1366 and 1920 px; they live under the git-ignored `verification/` directory and are
  referenced in the final report rather than shipped with the site.

---

## Licences

Original code: **MIT** (`LICENSE`). Dataset: **CC BY 4.0** (UCI), attributed separately
in `THIRD_PARTY_NOTICES.md`. The two licences are not interchangeable.

## Acknowledgements

Dataset authors and the UCI Machine Learning Repository; the Government of India
National Cyber Crime Reporting Portal, RBI Sachet and CERT-In for the public reporting
information referenced in `content/reporting.json`.
