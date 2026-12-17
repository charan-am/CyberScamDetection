# Verification record â€” V3.1

Recorded on 2026-12-14 from the `feature/v3.1-smart-protection` branch on
Windows 11 (Python 3.12.16, Node 26.12.1, JDK 26, Android emulator API 30).
Every result below is copied from a run in this cycle. Where a check needs
hardware or a deployment that is not present, the table says so instead of
claiming success.

## Automated tests

```
python -m pytest -q
415 passed, 1 warning in 88.51s
```

The warning is the third-party Starlette/httpx deprecation note. 0 failed,
0 skipped.

```
cd browser-extension && node --test tests
tests 23
pass 23
fail 0
```

The Python JVM smoke test (`tests/integration/test_android.py`) compiles the
offline rule engine with `javac --release 17` and runs
`com.charanam.cyberscamdetection.LocalRulesSmoke`; it passes and prints
`LOCAL RULES SMOKE OK`.

## Model and dataset integrity

```
python scripts/verify_artifact.py
Artifact OK
  sha256:          e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d
  trained_at:      2026-11-18T08:48:38+00:00
  threshold:       0.2700
  sklearn (file):  1.9.1
  sklearn (local): 1.9.1
  dataset sha256:  7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d
  dataset match:   yes
```

## Website â€” real browser

`verification/capture_v31.py` ran against a live Streamlit server on
`127.0.0.1:8502` using real Chrome (Playwright, Chromium channel), with
`reduced_motion=reduce`.

- 20 page/width layout checks: five sections Ã— 360, 768, 1366 and 1920 px.
- 42 interaction screenshots: six scan modes and all five tabs in Protection,
  Learn and About at 768 and 1366 px.
- `CAPTURED 20 layout checks`
- `CONSOLE ERRORS 0`
- `NO HORIZONTAL OVERFLOW` (`overflow: 0` for every page at every width)
- Home assertions: `Think before you click.` present, exactly one
  `.cs-home-shield`, exactly two `.cs-protect-card`, at least eight buttons.
- Hero heights: 325 px at 360, 245 px at 768, 258 px at 1366 and 1920.
- Scan labels in order: SMS, WhatsApp, Email, URL, Screenshot, QR.

Full data: `verification/screenshots-v31/layout-report.json`.
Console log: `verification/screenshots-v31/console-errors.txt` (0 bytes).

Screenshots (all in `verification/screenshots-v31/`):

| Set | Files |
|---|---|
| Sections Ã— 4 widths | `home-{360,768,1366,1920}.png`, `scan-â€¦`, `protection-â€¦`, `learn-â€¦`, `about-â€¦` |
| Scan modes Ã— 2 widths | `scan-{sms,whatsapp,email,url,screenshot,qr}-{768,1366}.png` |
| Protection tabs | `protection-{android,browser,privacy,install,family}-{768,1366}.png` |
| Learn tabs | `learn-{ask,cyber,awareness,advisories,incident}-{768,1366}.png` |
| About tabs | `about-{overview,attribution,performance,architecture,limitations}-{768,1366}.png` |

The report's `offenders` arrays at 360 px list Streamlit's horizontally
scrollable tab strip, and at 768 px the scrollable code blocks inside the
Install tab. The document itself never exceeded the viewport: `overflow: 0`,
`scrollWidth == clientWidth` for all 20 checks.

## Browser extension â€” real Chromium

`verification/check_extension_v31.py` loaded the unpacked MV3 extension into
real Chrome with a fresh profile.

```
service worker: chrome-extension://<id>/background.js
contextMenus: object
permissions: ['activeTab', 'contextMenus']
background: {'service_worker': 'background.js'}
popup title: AI CyberGuardian Browser Check
EXTENSION CHECK OK
```

Verified in the popup:

- The MV3 service worker registers and `chrome.contextMenus` is available.
- A `#selection=` handoff (the handoff the context menu uses) fills the
  selection banner, runs local rules, and shows the OTP and advance-fee
  findings with â€œStrong warning signsâ€.
- The selection fragment is removed from the URL after the check.
- `http://api.example.com/v3/scan` is refused with â€œOnly HTTPSâ€.
- `https://api.example.com` is accepted, the exact JSON body is shown
  (including `"consent_reputation": false`), and Send is disabled until the
  consent box is ticked.
- No console errors.

Screenshot: `verification/screenshots-v31/extension-popup-v31.png`.

Not automatable: clicking Chrome's native context-menu surface. The menu item
itself is verified through the manifest, the registered service worker and the
same selection handoff exercised above.

## Android â€” real emulator runtime

Environment: AVD `CyberDemo`, Android API 30 x86_64 system image, hardware
acceleration through WHPX, 1080 Ã— 1920, no physical device.

APK: `android/build/outputs/apk/debug/CyberScamDetection-debug.apk`
(`versionCode 4`, `versionName 3.1.0`, only `INTERNET` permission),
SHA-256 `FD912103D8461330BBA73CB5F5CA6613BD6B6848D18319353D1BD846A28792C0`,
45,544 bytes.

| Check | Result |
|---|---|
| `adb install` after clean uninstall | Success; `dumpsys` reports `versionCode=4`, `versionName=3.1.0` |
| `ACTION_SEND` `text/plain` (SBI KYC/OTP sample) | Text previewed exactly; channel `SMS`; local mode on by default; â€œPreview: message text Â· 154 characters Â· nothing has been sentâ€ |
| Run local check | â€œOffline rule checkâ€ + â€œThe SMS model was not runâ€ + â€œStrong warning signs were foundâ€; findings: OTP request, urgency/deadline, KYC/reactivation, each with evidence |
| Redact visible numbers | Phone number `9876543210` replaced with `[redacted]` on-device; preview stayed at 154 characters |
| OCR with local mode on | Refused on the v3.1.0 build: â€œOCR and QR need the backend. Turn off â€˜Local rules onlyâ€™ to try them.â€ No request made. On the final APK the same button displayed the consent refusal below, and the local-mode branch ahead of it is unchanged (the rebuild only removed log calls; no camera, storage or network call exists in local mode) |
| OCR with local mode off and no consent | Refused: â€œThis image would be sent to the configured backend. Review the image note, tick the consent box, then choose OCR or QR again.â€ No request made |
| Image share from Gallery (`SEND image/*`, ClipData) | Gallery â†’ Share â†’ AI CyberGuardian opens the app with â€œImage preview: 282.1 KB. Held in memory only. Choose OCR or QR.â€ and OCR/QR buttons (screenshot `android-image-share.png`) |
| Hosted analysis against local FastAPI | Backend set to `http://10.0.2.2:8011`, local mode off, consent ticked, Check with backend â†’ â€œModel flaggedâ€, score `0.94` vs threshold `0.27`, plus separate rule indicators (OTP, parcel, urgent payment). Server log: `POST /v3/scan HTTP/1.1 200 OK` |
| Consent gate | Consent unticked, Check with backend â†’ â€œHosted analysis needs explicit consentâ€¦â€, and the server POST count stayed at 1 |
| Results ordering | Outcome (â€œModel flaggedâ€) â†’ model detail â†’ â€œWhat was checkedâ€ â†’ rule indicators â†’ uncertainty |

Screenshots:

- `verification/screenshots-v31/android-share-text.png`
- `verification/screenshots-v31/android-local-result.png`
- `verification/screenshots-v31/android-image-share.png`
- `verification/screenshots-v31/android-hosted-result.png`
- `verification/screenshots-v31/android-consent-gate.png`

Bug found and fixed during this verification: Gallery delivered the image only
in `Intent.getClipData()`, not `EXTRA_STREAM`, so the image preview stayed
empty. `MainActivity.loadSharedImage` now falls back to the first ClipData item
(and reports â€œfirst image onlyâ€ for multi-image shares). The final APK above
was rebuilt and re-tested after the fix.

The final archive (hash above) is the build after a log-only cleanup. Text
share, local findings, redaction, Gallery image share, hosted analysis
(`POST /v3/scan 200 OK`, â€œModel flaggedâ€) and the unticked-consent refusal were
re-run on that exact install; its screenshots are the `android-*.png` files
listed above.

## Not verified in this environment

- WhatsApp, Gmail, Telegram, Instagram and Facebook are not installed on the
  AOSP emulator; their in-app share sheets were not exercised. Android's
  share contract (`ACTION_SEND` + `SEND_MULTIPLE`, `text/*` and `image/*`) and
  Gallery were exercised instead.
- No physical Android device was attached.
- Chrome's native context-menu click (see the extension section).
- A public HTTPS FastAPI host does not exist, so the extension and Android
  hosted paths were verified against a local API only.
- Docker is not installed, so `backend/Dockerfile` was not built.
- Hindi/Kannada Tesseract data is not installed.
