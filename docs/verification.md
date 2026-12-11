# Verification record

Commands were run from the project root on Windows with the project virtual
environment (Python 3.12.16). Outputs below are copied from real runs.

## Automated tests

```
python -m pytest
........................................................................ [ 37%]
........................................................................ [ 74%]
..................................................                       [100%]
194 passed, 1 warning in 37.48s
```

The single warning is a third-party Starlette note about `httpx` in
`TestClient`; it is not raised by project code.

Coverage by area:

| Area | Tests |
|---|---|
| Environment and interpreter guard | 3 |
| Data parsing, dedupe, splitting, leakage | 15 + 4 leakage |
| Features and masking | 7 |
| Training, threshold selection, config | 7 |
| Prediction validation and artifact checksum | 13 + 6 checksum |
| Explanation contributions and signals | 17 |
| Script detection and language routing | 13 |
| Awareness-topic selection | 15 |
| Presentation strings and gauge rescaling | 17 |
| Awareness content and reporting channels | 10 |
| Metric regression and pipeline round trip | 6 + 2 |
| Shared analysis service (`service.py`) | 11 |
| HTTP API (`api.py`, FastAPI TestClient) | 18 |
| Streamlit interface (AppTest) | 30 |

Package metadata matches the version:

```
uv pip install -e .
 - scamdetector==0.1.0
 + scamdetector==0.1.1
```

## Application starts

```
python -m streamlit run app\streamlit_app.py --server.headless=true --server.port=8611 --server.address=127.0.0.1
GET http://127.0.0.1:8611/  ->  HTTP 200
```

The process was stopped after the check. The deployed app at
`https://charan-cyber-scam-detection.streamlit.app/` also returned HTTP 200 on 2026-12-09.

## Interface behaviour (AppTest)

- The six-page navigation reaches Home, Message Detection, Cyber Awareness, Mobile
  Protection, Model Performance and About; each page renders its expected heading.
- Homepage shows "Think Before / You Click.", the real 98.45% / 5,144 / 7 figures, the
  test count, four feature cards and the held-out-measurement caveat.
- Hero and feature calls to action open the intended page.
- Prize/OTP message → "Likely spam", three labelled layers, gauge, and a caption that
  contains "linear rescaling" and no `%`.
- Gauge renders "Model Spam Signal", both end labels, and the threshold marker at
  `2.7/10` for the stored 0.27.
- Ordinary message → "No spam pattern detected" plus "not a guarantee".
- Editing the message after a result removes the stale prediction until Analyze is pressed
  again; clearing the box does the same. Two consecutive messages never show a stale
  label.
- Empty and whitespace-only input → validation warning, no exception.
- Clear button resets the text box and removes the previous result.
- Awareness page renders seven interactive category cards plus an emergency reporting
  card; Kannada selection → seven Kannada category cards and the unreviewed-translation
  warning in Kannada.
- Kannada-script message → "Kannada message detection is not available yet", English
  named as supported, no gauge and no spam label.
- Mixed Kannada/Latin or Devanagari/Latin message → warning that the writing systems are
  mixed, message not scored.
- Digits-only or emoji-only message → warning that no language could be identified,
  message not scored.
- Tamil message → script not supported, message not scored.
- Performance page shows the six real metrics, all four confusion-matrix cells, both
  baselines, the dataset split, artifact and dataset checksums, and the held-out /
  real-world distinction.
- Mobile page names the real workflow, labels the phone graphic "Illustration · not a
  screenshot", states no inbox access/background scanning, an emulator-only physical
  test, and no public HTTPS deployment.
- About page names Charan A M, links the GitHub repository, attributes the UCI SMS Spam
  Collection (CC BY 4.0), states the MIT code licence, and repeats the hosted-privacy
  caveat without claiming the app "runs entirely on the local machine".
- Footer credit "Developed by Charan A M", the 1930 helpline and cybercrime.gov.in render.

## Gauge rescaling

Measured raw outputs on the test split: 0.000781 to 0.999516, all inside [0, 1].

| Raw output | Gauge | Decision at 0.27 |
|---|---|---|
| 0.2700 | 2.7/10 (threshold) | boundary |
| 0.93 | 9.3/10 | spam |
| 0.00 | 0.0/10 | ham |

`present.gauge_score` multiplies by ten and rounds to one decimal; values outside the
model's range are clamped. No model file was changed for the gauge.

## Artifact integrity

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

The app refuses to load the artifact if the checksum, required metadata, or the
scikit-learn major/minor version does not match. A regression test also checks that the
raw corpus bytes hash to `config.DATASET_SHA256`, so a CRLF checkout fails loudly instead
of silently breaking reproducibility.

## Reproducibility

- `.gitattributes` marks the raw UCI corpus as binary (`-text`), so a Windows checkout
  with `core.autocrlf=true` keeps the canonical LF bytes and the recorded SHA-256 holds.
- `scripts/prepare_data.py` run twice produced byte-identical split CSVs.
- Leakage tests build their splits in a temporary directory and do not rewrite tracked
  files under `data/processed` or `reports`.
- Leakage check reported 0 shared messages for every split pair.
- Training is deterministic for the configured seed and pinned library versions.
- The English model, its metrics and its threshold are unchanged from v0.1.0.

## HTTP API

Started with:

```
python -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
```

`GET /ready` returned `{"status": "ready", "model_loaded": true}`. The API
`TestClient` suite covers:

- `/health`, `/ready` and `/v1/limitations` shapes;
- `/v1/analyze` ordinary, lottery, OTP, UPI, KYC and phishing messages;
- Kannada, mixed-script, empty and over-length inputs;
- body over 32 KiB → 413, schema errors → 422, empty → 400;
- rate-limit exhaustion → 429 with `Retry-After`;
- security headers and absence of the submitted text in any response;
- equality with a direct `service.analyze_message` call for the same message
  (label, flagged, raw score, threshold, gauge, rule codes and guidance
  categories), proving the website and API stay consistent.

## Android app

The debug APK was built with only the Android SDK build tools, `javac`,
`d8`, `zipalign` and `apksigner` (no Gradle/Android Studio needed) and is
signed with a local debug keystore excluded from Git.

```
android\build\outputs\apk\debug\CyberScamDetection-debug.apk
```

`apksigner verify` passed and `aapt2 dump badging` reported:

```
package: com.charanam.cyberscamdetection versionCode='1' versionName='1.0.0'
targetSdkVersion:'35'
uses-permission: name='android.permission.INTERNET'
application-label:'Cyber Scam Detection'
launchable-activity: com.charanam.cyberscamdetection.MainActivity
```

The manifest sets `allowBackup=false`, `usesCleartextTraffic=false`, a
`networkSecurityConfig` whose `<base-config>` forbids cleartext, and cleartext
exceptions only for `10.0.2.2`, `127.0.0.1` and `localhost`. There is no
`READ_SMS`, `RECEIVE_SMS`, storage, contacts, location or camera permission.

The exact `BackendClient` and `Json` classes compiled into the APK were built on
a desktop JVM and run against the live API. Evidence:

```
Backend: http://127.0.0.1:8000
  JSON parser OK
  URL policy OK
  case 01: status=scored     script=en  label=ham  rules=0 topics=0 unknownVocab=false
  case 02: status=scored     script=en  label=spam rules=3 topics=2 unknownVocab=false
  case 03: status=scored     script=en  label=ham  rules=1 topics=2 unknownVocab=false
  case 04: status=scored     script=en  label=spam rules=1 topics=2 unknownVocab=false
  case 05: status=scored     script=en  label=spam rules=3 topics=2 unknownVocab=false
  case 06: status=scored     script=en  label=spam rules=3 topics=3 unknownVocab=false
  case 07: status=scored     script=en  label=spam rules=3 topics=3 unknownVocab=false
  case 08: status=not_scored script=kn  label=-    rules=1 topics=1 unknownVocab=false
  case 09: status=not_scored script=mixed label=-  rules=1 topics=2 unknownVocab=false
  case 10: status=scored     script=en  label=ham  rules=0 topics=0 unknownVocab=true
  empty input rejected: Enter a message to analyse.
  cleartext URL rejected: Plain HTTP is only allowed for a local emulator or adb-reversed backend...
  unreachable backend handled: Could not reach the analysis service...
SMOKE OK
```

Cases 1-10 are ordinary, lottery, benign and malicious OTP, UPI, KYC,
fake-bank, Kannada, mixed Kannada/Devanagari, and out-of-vocabulary messages.
The smoke test also repeated the lottery message three times and got a stable
`spam` result each time.

Timeout, retry and unreachable-backend handling were checked with a slow
loopback server and a closed port:

```
  timeout after 2428 ms: Could not reach the analysis service. Check the backend URL and your connection.
  unreachable after 224 ms: Could not reach the analysis service. Check the backend URL and your connection.
NETWORK FAILURE CHECKS OK
```

The client makes one retry on a transient failure and never displays a stale
result: `MainActivity` discards a response whose message or backend URL no
longer matches the current input.

### On-device run (Android emulator)

An Android 11 (API 30, x86_64) emulator was booted and the debug APK installed
with `adb install -r`. The app was driven through the real UI:

- A share intent (`ACTION_SEND`, `text/plain`) carrying a synthetic lottery
  message populated the review box (`am start ... --es android.intent.extra.TEXT`).
- Tapping **Analyze message** produced, on screen: **Likely spam**, **Model flag:
  FLAGGED**, the model signal, OTP/banking warning indicators, "What to do"
  recommendations and the limitations list, fetched from `http://10.0.2.2:8000`
  (the host machine) over the emulator's real network stack.
- Editing the message (appending a character) immediately removed the result;
  the on-screen dump then contained no result nodes, proving no stale result.
- Stopping the backend and tapping Analyze again showed only
  "Could not reach the analysis service. Check the backend URL and your
  connection." with no stale result and no crash.
- Restarting the backend and tapping Analyze recovered and showed the result
  again.

This is a real end-to-end device run of the APK, the network client, the
FastAPI backend and the trained model. It ran on an emulator, not a physical
phone.

The Mobile Protection page renders its download button only when
`android/build/outputs/apk/debug/CyberScamDetection-debug.apk` exists. The
button was exercised in Chrome: it returned `CyberScamDetection-debug.apk`
(25,064 bytes, SHA-256
`A6F1FAEF183EDDBBB8BB5BA4D2FA31558C1613C9A08FC9A1E2305F6A09938CC7`).
No public APK URL is shown, and a hosted copy without the file would not show
the button.

## Redesign browser verification

The redesigned interface was captured and measured in a real browser on
2026-12-09, not inferred from AppTest alone. The app was served locally and
driven with Playwright 1.65.3 through the installed Chrome. No browser binary
was downloaded. The temporary verification script, screenshots and layout
report are kept local and excluded from the public repository because they are
internal QA artifacts, not website assets.

The check visited all six pages at 360×800, 768×900, 1366×900 and 1920×1080
and asserted:

- no horizontal document overflow at any of the four widths;
- the primary navigation is visible, below the header, and has six readable
  choices at every width;
- Home's stat grid is 1 column at 360, 2 at 768 and 4 at 1366/1920; feature
  cards are a row on desktop and stacked on phones;
- every navigation choice changes the query parameter and shows the expected
  page heading;
- the hero call to action opens Message Detection;
- a spam message shows "Likely spam", the flagged badge, the 9.8/10 signal,
  threshold marker, rule cards, three layer headers and awareness cards;
- editing the message removes the stale prediction;
- the Kannada awareness switch replaces all seven English cards, keeps seven
  Kannada cards, and leaves the unreviewed-translation warning visible;
- palette contrast ratios meet WCAG AA for body text and status colours;
- the primary navigation is keyboard operable: arrow keys move focus between the
  six radio-style choices and Enter opens the focused page;
- heading anchor links are removed from the tab order so keyboard users reach the
  navigation and actions directly, and every keyboard focus stop shows a 2 px
  cyan focus ring;
- every inline SVG has an accessible name or is hidden from assistive technology,
  and no links are empty;
- no browser console errors occur.

The before/after composites were captured from the same machine and browser:
the "before" side was `git HEAD:app/streamlit_app.py` served separately with the
old theme, and the "after" side was the redesigned app. These captures are local
review evidence and are not shipped with the website.

## Not verified

- Kannada ML detection is not implemented. No open, expert-labelled Kannada SMS dataset
  was obtained; see `docs/kannada-assessment.md`. Nothing in the app claims otherwise.
- Kannada awareness content has not been reviewed by a native speaker; the app states this.
- Hosted privacy wording describes what the application code does. Streamlit Cloud's own
  logging and retention have not been independently verified here.
- The browser checks use headless Chrome on Windows. They verify layout, contrast,
  keyboard-focusable controls and real rendering, but are not a substitute for a
  screen-reader audit or testing on physical iOS/Android devices.
- The two emulator screenshots produced during the Android run were corrupt
  (PowerShell wrote UTF-16 text over the PNG bytes), so the mobile page uses a
  clearly labelled SVG illustration instead. The emulator evidence remains the
  text/UI-dump record above.
- The Android app was exercised on an **emulator**, driven with `adb` and
  `uiautomator`. It has not yet been installed on a physical phone, and the
  share-sheet handoff was triggered by an explicit `ACTION_SEND` intent rather
  than by tapping Share inside a real SMS app.
- No public HTTPS backend was deployed, so the app's on-device TLS path against
  a deployed certificate was not exercised. The client uses the platform trust
  store and never disables certificate verification; a desktop JVM run covered
  the HTTPS URL policy and request/response handling.
- The emulator needed ~7.4 GB free for its data partition; it was booted after
  pruning package caches. This is an environment note, not an app limitation.
- No evaluation on modern, romanised or non-SMS scam messages has been performed.
  Romanised Kannada is Latin script and is therefore routed to the English model; the
  interface warns that such a prediction may be unreliable.
