# Verification record — V3.0

Recorded on 2026-12-11 from the `feature/v3-cyberguardian` branch on Windows 11
with the project virtual environment (Python 3.12.16), Node 26.12.1 and JDK 26
compiling with `--release 17`. Outputs below are copied from real runs. Where a
check could not be performed in this environment, the document says so instead
of claiming success.

## Automated tests

```
python -m pytest
........................................................................ [ 19%]
........................................................................ [ 38%]
........................................................................ [ 57%]
........................................................................ [ 76%]
........................................................................ [ 95%]
...................                                                      [100%]
375 passed, 1 warning in 16.10s
```

The single warning is a third-party Starlette note about `httpx` in
`TestClient`; it is not raised by project code.

Collection counts by file:

| Area | File | Tests |
|---|---|---|
| Environment and interpreter guard | `tests/test_environment.py` | 3 |
| Dataset loading, dedupe and splitting | `tests/unit/test_data.py` | 15 |
| Features and masking | `tests/unit/test_features.py` | 7 |
| Training and threshold selection | `tests/unit/test_train.py` | 7 |
| Prediction and artifact checks | `tests/unit/test_predict.py` | 13 |
| Artifact checksum | `tests/integration/test_artifact_checksum.py` | 6 |
| Explanation contributions and signals | `tests/unit/test_explain.py` | 17 |
| Script detection | `tests/unit/test_language.py` | 13 |
| Awareness-topic selection | `tests/unit/test_guidance.py` | 15 |
| Presentation strings and gauge | `tests/unit/test_present.py` | 17 |
| Awareness content and reporting | `tests/test_awareness.py` | 10 |
| Metric regression | `tests/integration/test_metric_regression.py` | 6 |
| Pipeline round trip | `tests/integration/test_pipeline_roundtrip.py` | 2 |
| Leakage checks | `tests/integration/test_leakage.py` | 4 |
| Shared v1 service | `tests/unit/test_service.py` | 11 |
| v1 HTTP API | `tests/integration/test_api.py` | 18 |
| **V3 HTTP API** | `tests/integration/test_api_v3.py` | 23 |
| **V3 unified engine** | `tests/integration/test_engine.py` | 20 |
| **V3 Streamlit app** | `tests/integration/test_app.py` | 23 |
| Deterministic indicators | `tests/unit/test_indicators.py` | 24 |
| Structural URL analysis | `tests/unit/test_urls.py` | 34 |
| Image validation | `tests/unit/test_images.py` | 9 |
| OCR fallbacks | `tests/unit/test_ocr.py` | 5 |
| QR decoding and UPI parsing | `tests/unit/test_qr.py` | 10 |
| Reputation consent adapter | `tests/unit/test_reputation.py` | 8 |
| Local assistant | `tests/unit/test_assistant.py` | 10 |
| Cyber Academy | `tests/unit/test_academy.py` | 11 |
| Incident response | `tests/unit/test_incident.py` | 11 |
| Advisories and freshness | `tests/unit/test_advisories.py` | 6 |
| Navigation and legacy links | `tests/unit/test_navigation.py` | 5 |
| Browser extension guards | `tests/integration/test_extension.py` | 5 |
| Android static and JVM guards | `tests/integration/test_android.py` | 7 |

Version metadata:

```
scamdetector 3.0.0
pyproject.toml 3.0.0
android versionName 3.0.0 / versionCode 3
```

## Model evidence (unchanged production model)

The V3 work did not retrain or replace the English SMS classifier. The
committed artifact is the same one evaluated before V3:

```
python scripts\verify_artifact.py
Artifact OK
  sha256:          e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d
  trained_at:      2026-11-18T08:48:38+00:00
  threshold:       0.2700
  sklearn (file):  1.9.1
  sklearn (local): 1.9.1
  dataset sha256:  7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d
  dataset match:   yes
```

Held-out test split (`reports/metrics.json`, 515 rows, 452 ham / 63 spam):

| Metric | Value |
|---|---|
| Accuracy | 0.9845 |
| Precision | 0.8986 |
| Recall | 0.9841 |
| F1 | 0.9394 |
| ROC-AUC | 0.9981 |
| PR-AUC | 0.9889 |
| Threshold | 0.2700 (chosen on validation for max F2) |
| Confusion matrix | TN 445, FP 7, FN 1, TP 62 |

These are 2011 English SMS research measurements, not modern fraud-detection
performance. V3 does not extrapolate them to WhatsApp, e-mail, URLs, OCR or QR.
Those channels receive deterministic rules or structural analysis and are
labelled as such in the engine and the UI.

## V3 engine and API runtime checks

The API was started locally with:

```
.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8011
```

`GET /health` and `GET /ready` returned 200 after the model loaded. The
following were exercised with real HTTP requests and with the desktop Android
client classes:

- `POST /v3/scan` for `sms`, `whatsapp` and `url` channels;
- `POST /v3/url` with look-alike, IP-literal, credential and encoded URLs;
- `POST /v3/assistant` with a guidance question and an injection-marker question;
- `POST /v3/incident/checklist` for a UPI-loss scenario;
- `GET /v3/advisories`, `GET /v3/academy/lessons` and `GET /v3/model`;
- `POST /v3/ocr` and `POST /v3/qr` with a valid PNG (fallback path, because
  Tesseract/pyzbar are not installed here);
- schema rejection (unknown channel, extra field, empty text), 413 on oversized
  upload, and 429 with `Retry-After` after the rate limit.

Observed invariants:

- An SMS response may contain a model score; WhatsApp and e-mail responses
  return `model: null` with `model_applicability: "not_validated"`.
- No response contains a single universal fraud probability.
- `/v3/url` returns the host and registered domain, never the full address, and
  reports `not_checked` reputation without consent plus
  "Structural analysis only — reputation not checked".
- Error bodies do not echo submitted text, URLs or image bytes.
- `/v1/analyze` remains available and unchanged for SMS-only clients.

## Streamlit interface

The eight-section app was started locally and exercised through
`streamlit.testing.v1.AppTest` and a real Chrome browser.

AppTest covers:

- all eight sections and the legacy `?page=` mappings;
- the Scan Centre tabs for SMS, WhatsApp, e-mail, URL, screenshot and QR;
- an SMS scan showing the model layer, rule indicators and safety actions;
- a WhatsApp scan showing rules but no model score;
- URL structural analysis with the reputation-not-checked note;
- Assistant answers, Academy grading, Incident checklist generation and
  Analytics metrics;
- the Android and browser-extension status panels.

Real-browser capture used Playwright 1.65.x driving the installed Chrome
(no browser binary was downloaded). All eight pages were captured at
**360, 768, 1366 and 1920 px** — 32 screenshots. The layout probe asserted no
horizontal document overflow at any width; the final run reported
`CAPTURED 32 screenshots` and `NO HORIZONTAL OVERFLOW`.

Screenshots and the JSON layout report are local QA evidence under the
git-ignored `verification/screenshots/` directory:

```
verification/screenshots/home-360.png
verification/screenshots/scan-360.png
verification/screenshots/assistant-360.png
verification/screenshots/protection-360.png
verification/screenshots/academy-360.png
verification/screenshots/incident-360.png
verification/screenshots/analytics-360.png
verification/screenshots/about-360.png
... and the same eight at 768, 1366 and 1920
verification/screenshots/layout-report.json
```

Visual review found the layout readable at 360 px: the navigation wraps into a
grid, hero text stacks above the shield art, scanner result cards stack, and no
control overlaps or clips.

## Browser extension

```
cd browser-extension
node --test tests
18 pass, 0 fail
```

The Python integration guard also checks the manifest and source:

- Manifest V3;
- `permissions: ["activeTab"]` only;
- no `host_permissions`, `content_scripts`, `background`, `storage`, `cookies`
  or `history`;
- no `fetch`, `XMLHttpRequest`, `WebSocket` or remote URL in extension code;
- findings rendered with `textContent`;
- the documented unpacked-install path exists.

The extension is a developer build and has not been submitted to any store.

## Android app

Built with the checked-in SDK-only script:

```
powershell -ExecutionPolicy Bypass -File android\build_apk.ps1
1/7 Compiling Android resources
2/7 Linking resources and generating R.java
3/7 Compiling Java sources
4/7 Converting bytecode to DEX
5/7 Aligning APK
6/7 Signing with a local debug key
7/7 Done
```

Artifact:

```
android\build\outputs\apk\debug\CyberScamDetection-debug.apk
size:     41,448 bytes
sha256:   C1C84536857011DD9CCF039872F8A1FD3EBC7FFA0AEB491277CE91B645670F1F
```

`apksigner verify` exited 0. `aapt2 dump badging` reported:

```
package: name='com.charanam.cyberscamdetection' versionCode='3' versionName='3.0.0'
minSdkVersion:'24'
targetSdkVersion:'35'
uses-permission: name='android.permission.INTERNET'
application-label:'AI CyberGuardian'
launchable-activity: name='com.charanam.cyberscamdetection.MainActivity'
```

The manifest declares only `INTERNET`. It has no SMS-inbox, notification,
accessibility, camera, contacts, location or broad storage permission. It
accepts `ACTION_SEND` for `text/plain` and `image/*`, and reads only the URI
granted by the sending app.

The exact `Json`, `BackendClient` and `LocalRules` classes compiled into the APK
were compiled on a desktop JVM and run against the live local API:

```
Backend: http://127.0.0.1:8011
  JSON parser OK
  URL policy OK
  v3 scan/url/ocr/qr OK
  case 01: status=scored     script=en      label=ham  rules=0 topics=0
  ...
  case 10: status=scored     script=en      label=ham  rules=0 topics=0 unknownVocab=true
  empty input rejected: Enter a message to analyse.
  cleartext URL rejected: Plain HTTP is only allowed for a local emulator or adb-reversed backend...
  unreachable backend handled: Could not reach the analysis service...
```

`LocalRulesSmoke` separately passed:

```
  text rules OK
  URL rules OK
  honest wording OK
LOCAL RULES SMOKE OK
```

The offline rule engine keeps link evidence host-only, strips control
characters, rejects empty input, never claims a URL is safe, and states that the
SMS model was not run.

### Not runtime-verified on Android

There is no emulator or physical device attached in this environment. The V3
screen flow, share-sheet handoff and image picker were therefore **not** driven
on-device. The desktop JVM checks exercise the exact networking and rule code,
and `tests/integration/test_android.py` checks the manifest, permissions and
activity source, but they are not a substitute for a device UI run. The V3 UI
should be treated as **implemented, compiled and statically verified; device
runtime is pending**.

## Advisories and external integrations

- The advisory cards carry source name, source URL, snapshot date and
  last-checked date. Freshness is computed from those dates. No live threat feed
  is claimed, and an unreachable source is shown as stale/unavailable, never as
  current.
- No external reputation provider is configured in this environment. The UI and
  API therefore show the honest `not_checked` path.
- No paid LLM key is configured. The assistant is the curated local knowledge
  base and reports `external_ai_used: false`.
- No public HTTPS backend was deployed for this branch. The Android client's
  deployed-TLS path is untested; the code uses the platform trust store and never
  disables certificate verification.

## OCR and QR

Tesseract and pyzbar/OpenCV are not installed in this environment. Real OCR
text extraction and real QR decoding are therefore **not runtime-verified**.
What was verified:

- image validation rejects oversized, malformed and unsupported bytes;
- decompression-bomb warnings are treated as errors;
- the OCR endpoint returns `unavailable` / `manual_required` and asks for manual
  correction when the tool is absent;
- the QR endpoint returns an explicit unavailable/manual state rather than
  inventing a payload;
- the UPI parser is unit-tested for `upi://pay` fields and warns that the payee
  name is self-declared and that no payment is initiated.

Only English OCR (`eng`) is claimed, and only when the local tool is present.

## Hosted deployment

`master` and the public Streamlit deployment were deliberately left untouched
during V3 development. The hosted app therefore serves the pre-V3 commit until
the branch is reviewed, merged and the app is rebooted. Hosted V3 behaviour is
**not** claimed as verified.
