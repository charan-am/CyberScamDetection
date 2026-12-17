# Verification record

See [V3.4 Smart Protection](verification-v3.4.md) for current platform checks,
fixture scope, benchmarks and limitations. The record below covers V3.0.

> V3.1 supersedes this record. The current evidence for the five-section site,
> Android Share & Analyze and the context-menu extension is in
> `docs/verification-v3.1.md`. The V3.0 results below are kept as history.

Recorded on 2026-12-12 from the `feature/v3-cyberguardian` branch on Windows 11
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
....................                                                     [100%]
384 passed, 1 warning in 18.75s
```

The single warning is a third-party Starlette note about `httpx` in
`TestClient`; it is not raised by project code. Result: **384 passed, 0 failed,
0 skipped, 0 errors**.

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
| **V3 HTTP API** | `tests/integration/test_api_v3.py` | 25 |
| **V3 unified engine** | `tests/integration/test_engine.py` | 20 |
| **V3 Streamlit app** | `tests/integration/test_app.py` | 23 |
| Deterministic indicators | `tests/unit/test_indicators.py` | 24 |
| Structural URL analysis | `tests/unit/test_urls.py` | 34 |
| Image validation | `tests/unit/test_images.py` | 9 |
| OCR fallbacks and genuine extraction | `tests/unit/test_ocr.py` | 7 |
| QR decoding and UPI parsing | `tests/unit/test_qr.py` | 15 |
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

The API was started locally on a free port with:

```
.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port <free>
```

`verification/test_api_runtime.py` then ran real HTTP requests against that
process (not only the in-process TestClient). `GET /health` and `GET /ready`
returned 200 after the model loaded. The following were exercised:

- `POST /v1/analyze` and `POST /v3/scan` for `sms` and `email` channels;
- `POST /v3/url` with an address pointing at a local counting listener;
- `POST /v3/ocr` with a real rendered SMS screenshot;
- `POST /v3/qr` with real URL, plain-text and UPI QR images, a blank image
  and a non-image payload;
- schema rejection (extra field, 5,001-character text → 422);
- a body over the 8 MB image limit (→ 413);
- a 3-request rate-limit window (→ 429 with `Retry-After`);
- HTTPS with a local self-signed certificate (→ 200);
- the access log, checked for a sentinel string placed in submitted text.

Observed invariants:

- An SMS response may contain a model score; e-mail responses return
  `model_applicability` other than `sms_model_applies`.
- No response contains a single universal fraud probability.
- The URL endpoint returned structural results and the local counting listener
  received **zero** connections; a decoded QR URL was also never opened.
- OCR returned `status: ok`, `engine: tesseract`, `languages: ["eng"]` and the
  visible OTP text; QR returned the exact UPI payload and parsed payee fields.
- Error bodies do not echo submitted text, URLs or image bytes.
- The sentinel string did not appear in the uvicorn access log.
- `/v1/analyze` remains available and unchanged for SMS-only clients.

Docker is not installed on this machine. `backend/Dockerfile` was checked
statically (Tesseract packages, `pytesseract`, OpenCV headless,
`python-multipart`, non-root `appuser`, `/ready` health check), but the image was
**not built** and no container was run here. See
`docs/deployment.md` for the host recommendation and this limitation.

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

One confirmed defect was found and fixed: at 360 px the Scan Centre channel
matrix kept its 620 px minimum width inside a horizontal scroller, so the
"Honest limit" and "Status" columns were cut off with no visible hint. The table
now stacks into labelled cards below 660 px. A targeted probe loaded the page at
360, 480 and 768 px and reported 24 cells with `outside: 0`, `clipped: 0` and no
document overflow at every width. The full capture was then repeated:
`CAPTURED 32 screenshots`, `NO HORIZONTAL OVERFLOW`.

### Real upload flow in Chrome

Playwright drove the running Streamlit app through real file uploads
(`verification/test_streamlit_upload.py`):

- uploaded a rendered SMS screenshot, pressed **Extract text**, and confirmed
  the panel showed the exact visible text (`URGENT`, `OTP`), the `tesseract`
  engine label and the OCR confidence;
- the **Corrected text** box was populated and editable; the test appended a
  sentence, pressed **Analyze corrected text**, and saw the separate model
  layer and a spam result;
- uploaded a UPI QR image, pressed **Decode QR**, and confirmed the exact
  payload, parsed payee/name/amount and the self-declared-payee and
  no-payment warnings;
- uploaded a second screenshot after editing the first one and confirmed the
  corrected-text box was rebuilt from the new image, with no stale edits reused
  (the box key includes the image digest);
- screenshots: `verification/runtime-ocr-result.png`,
  `verification/runtime-qr-result.png`.

This proves the Streamlit upload path, not only the engine functions.

## Browser extension

```
cd browser-extension
node --test tests
18 pass, 0 fail, 0 skipped
```

The Python integration guard also checks the manifest and source:

- Manifest V3;
- `permissions: ["activeTab"]` only;
- no `host_permissions`, `content_scripts`, `background`, `storage`, `cookies`
  or `history`;
- no `fetch`, `XMLHttpRequest`, `WebSocket` or remote URL in extension code;
- findings rendered with `textContent`;
- the documented unpacked-install path exists.

### Isolated-profile runtime check

`verification/test_extension_runtime.py` loaded the unpacked package into
Chromium with a temporary profile. `chrome://extensions-internals` reported:

```
"manifest_version": 3
"permissions": {"active": {"api": ["activeTab"], "explicit_hosts": [], "manifest": []},
                "optional": {"api": []}}
```

The real action popup was opened with `chrome.action.openPopup()` (Playwright
cannot click the browser toolbar) and driven over CDP:

- the popup title, message box and result card rendered;
- a spam message produced a summary and an OTP finding;
- the result note said the English SMS model was **not** used and that no
  probability is claimed;
- an `<img onerror=alert(1)>` payload stayed inert text, created no image node
  and fired no alert;
- **Clear** emptied the message and hid the result;
- no console errors and no request to any origin other than `chrome-extension://`,
  `chrome://` and the local harmless test page were observed.

The current-page path needs Chrome's transient `activeTab` grant, which only a
real toolbar click provides; automation cannot perform that click. A temporary
copy with a test-only `tabs` grant exercised the same popup code and showed the
active tab URL plus a structural result with "not checked" reputation wording.
The shipped `manifest.json` was never modified and still declares `activeTab`
only. Screenshots: `verification/extension-popup-runtime.png`,
`verification/extension-url-runtime.png`.

Manual confirmation of the toolbar path: load `browser-extension/` via
**chrome://extensions → Developer mode → Load unpacked**, open any `http(s)`
page, click the extension icon, press **Check current page URL**, and confirm
the shown address matches the page and the result says reputation is not
checked.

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
on-device. `adb devices` on 2026-12-12 again listed no attached devices. The
desktop JVM checks exercise the exact networking and rule code, and
`tests/integration/test_android.py` checks the manifest, permissions and
activity source, but they are not a substitute for a device UI run. The V3 UI
should be treated as **implemented, compiled and statically verified; device
runtime is pending**. A 15-scenario physical-phone procedure, including the
exact `adb` commands and the expected result for each case, is in
`docs/android-device-checklist.md`. The built APK was preserved and its
checksum re-verified on 2026-12-12
(`C1C84536857011DD9CCF039872F8A1FD3EBC7FFA0AEB491277CE91B645670F1F`).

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

Both are now **genuinely runtime-verified** on this machine, not just fallback
states.

Installed for this verification:

```
Tesseract 5.4.0.20240606  (winget: UB-Mannheim.TesseractOCR)
  executable: C:\Program Files\Tesseract-OCR\tesseract.exe
  languages:  eng, osd          (no Hindi or Kannada language data)
pytesseract 0.3.13
opencv-python-headless 5.1.0.95  (cv2 5.1.0)
qrcode 8.2                       (development-only, used to create test images)
```

Evidence:

- Synthetic SMS, WhatsApp and e-mail screenshots were rendered and read with
  the real Tesseract binary. Each returned `status: ok`, `engine: tesseract`,
  confidence about **0.939–0.954**, and the exact visible wording, including
  phone numbers and URLs.
- `tests/unit/test_ocr.py` and `tests/unit/test_qr.py` run the genuine binary
  and decoder when available. The full suite reports **384 passed with no
  skips** in this environment.
- The same genuine images passed through `engine.analyze_input`, the live
  `/v3/ocr` and `/v3/qr` endpoints, and the Streamlit upload flow (see above).
  The extracted text is shown for review and is editable before analysis.
- QR decoding in this environment used OpenCV's `QRCodeDetector` (pyzbar with
  the zbar library remains an optional fallback; neither calls an external
  service). A harmless URL, plain text, a synthetic `upi://pay` URI and an
  `ftp://` URI all decoded. The non-web `ftp://` URI is classified as `other`,
  not as a web URL.
- A blank image returns `no_code`; garbage bytes return `invalid` (or a clean
  400 over HTTP). No payload is invented.
- The UPI parser showed payee address, name and amount, and warned that the
  payee details are self-declared and that no payment is initiated. The payload
  is inert text; the project never opens the URL or starts a payment.
- Fallbacks are still tested and retained: if Tesseract or OpenCV is absent,
  OCR reports `unavailable`/manual review and QR reports an explicit
  unavailable state instead of guessing.

Only English OCR (`eng`) is claimed. No Hindi or Kannada OCR claim is made,
because those language files are not installed and were not tested.

Reproduction helpers are kept outside Git in `verification/`:
`ocr_probe.py`, `qr_probe.py`, `make_runtime_images.py`, and the Playwright
flow `test_streamlit_upload.py`.

## One-click launcher

`run_v3.bat` (with `scripts/v3_launcher.py`) was tested end to end on
2026-12-12, with a dummy HTTP server deliberately occupying port 8501 and an
unrelated Streamlit server on 8502:

- it skipped both busy ports and started on **8503**, with the API on **8000**;
- it waited for real `/health` and `/ready` responses before reporting ready;
- it started no duplicate on an occupied port;
- after `Ctrl+Break`, it stopped **only its own two children**; the dummy
  listener and the unrelated 8502 server were still answering afterwards;
- `run_v3.bat --help` printed the usage without side effects.

The pre-existing launch command
(`python -m streamlit run app\streamlit_app.py`) is unchanged and still works.

## Dependencies and vulnerability check

The pinned versions in `requirements.txt` and `requirements-api.txt` match the
installed environment (FastAPI 0.165.2, Pydantic 2.14.4, uvicorn 0.54.0,
scikit-learn 1.9.1, joblib 1.6.0, NumPy 2.5.5, Pillow 13.0.0, pytesseract
0.3.13, OpenCV headless 5.1.0.95, python-multipart 0.0.34).

```
uvx pip-audit -r requirements.txt -r requirements-api.txt
No known vulnerabilities found
```

This is a point-in-time check against the advisory database on 2026-12-12, not
a guarantee about future disclosures. Docker is not installed, so the image and
its OS packages were not scanned.

## Hosted deployment (published 2026-12-12)

The V3 release is live. The public app is
`https://charan-cyber-scam-detection.streamlit.app/`, built from `master`
(merge `88a5f12`, follow-up `21e3281`) with the app settings repository
`charan-am/CyberScamDetection`, branch `master`, main file
`app/streamlit_app.py`.

The app's Cloud runtime reports **Python 3.14**, not 3.12: the public app
configuration (`/api/v2/app/disambiguate`) returns `pythonVersion` 3.14, and
Streamlit Cloud does not allow changing that in place. The code, all 41 pins and
an AppTest render were therefore also verified locally on Python 3.14.3
(`uv pip install -r requirements.txt` + imports + `streamlit.testing` AppTest
with no exceptions), and `requires-python` was widened to `>=3.12,<3.15`.
`.python-version` still pins 3.12.16 for local development and CI.

The first build after the merge failed to start ("Error running app", health
503). The deployment-relevant change was the new `packages.txt`, which contained
comment lines and `libglib2.0-0`. It now contains package names only:

```
tesseract-ocr
tesseract-ocr-eng
```

`opencv-python-headless` does not need glib, so no GUI library is requested. The
next push rebuilt automatically; no dashboard action was needed.

### Hosted browser verification

Run with Playwright/Chromium (headless, 1366×1000 desktop and 360×780 mobile)
against the public URL. Full JSON and screenshots are in the git-ignored
`verification/` (`hosted-verification.json`, `hosted-*.png`).

| Check | Result |
|---|---|
| App title / badge | `AI CyberGuardian — CyberScamDetection V3 · Streamlit`; `V3.0.0` badge visible |
| Author credit | "Developed by Charan A M" in the footer |
| Eight sections | Home, Scan Centre, AI Assistant, Protection, Cyber Academy, Incident Response, Analytics, About all switch and render |
| SMS | Example lottery/OTP SMS → "Likely spam", English SMS model layer 10.0/10, threshold 2.7/10, rule evidence, separate layers |
| WhatsApp text | Rules and indicators shown, **no** model score, validation caveat present |
| E-mail text | Rules shown, **no** model score |
| URL | `sbi-kyc-verify.example`-style address: host shown, structural findings, "reputation not checked", never-fetched note |
| Screenshot OCR | Tesseract on the host: 95% mean word confidence, `URGENT` and `OTP` extracted, editable corrected text; corrected-text run returned "Likely spam" with the model layer |
| QR | `upi://pay` decoded on the host: `merchant@example`, `Example Store`, `125.00`; self-declared payee warning and "does not initiate" note |
| Assistant | Curated local answer for a courier-fee question; "no language model" caveat |
| Cyber Academy | Modules and exercise present |
| Incident Response | Checklist built; helpline 1930 and cybercrime.gov.in shown |
| Analytics | F1 0.9394, threshold 0.27, 384 checks, "Artifact loaded and checksum-verified in this process. Threshold 0.27; scikit-learn 1.9.1" |
| Model integrity on host | Full artifact SHA-256 `e0b3ee1b…8987a3d` and dataset SHA-256 `7d039a24…96c239d` match; "Dataset match: yes" |
| Desktop overflow | None (`scrollWidth ≤ clientWidth`) |
| Mobile 360 px | 0 elements outside the viewport, 24/24 channel-matrix cards inside, no horizontal scroll |
| Console | No application exceptions; only platform calls — heap analytics CDN 404, `/api/v2/user/details` 404 and a CSRF 403 on `event/open` |

OCR is still English-only and still degrades honestly: if the host ever lacks
Tesseract, the page returns the explicit "No local OCR engine is installed"
message and keeps the manual text path. No hosted OCR result is claimed for
Hindi or Kannada.

### CI on the published commit

CI run `48993571166` on `21e3281`:

- `scripts/verify_artifact.py` → `Artifact OK`;
- `pytest -q` → `384 passed, 1 warning in 17.06s`;
- `node --test tests/*.test.mjs` → `18 pass, 0 fail`;
- Android JVM smoke → `LOCAL RULES SMOKE OK`;
- Streamlit entry-point import → `3.0.0`.

The extension test now passes explicit `*.test.mjs` paths because Node 22 (the
pinned CI version) does not expand a bare directory argument; Node 26 locally
did, which is why the local run had passed while CI failed.

