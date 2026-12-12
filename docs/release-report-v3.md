# AI CyberGuardian V3.0 — release and verification report

Date: 2026-12-12
Status: **published and hosted-verified**
Public app: `https://charan-cyber-scam-detection.streamlit.app/`
Repository: `https://github.com/charan-am/CyberScamDetection`
Branch: `master`
Release merge: `88a5f12` (`release: AI CyberGuardian V3.0`, `--no-ff`)
Follow-up fix: `21e3281` (`fix(deploy): apt file with package names only, portable Node test invocation`)
Tag: `v3.0.0` (annotated, pushed)
CI: `https://github.com/charan-am/CyberScamDetection/actions/runs/48993571166` — success
Production model: unchanged English SMS classifier
(`e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d`,
dataset `7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d`,
F1 0.9394, threshold 0.27)

This report separates what was actually run from what is implemented but still
needs hardware, Docker or an approved deployment. Nothing below converts a
static check into a runtime claim.

## Classification

### VERIFIED WORKING

| Area | Evidence |
|---|---|
| English SMS model | `scripts/verify_artifact.py`: artifact OK, checksum and dataset hash match, sklearn 1.9.1 local/file match |
| Python regression suite | `384 passed, 1 warning in 17.06s` in CI (no skips); the warning is third-party Starlette/httpx |
| Browser-extension rule suite | `18 pass, 0 fail` in CI |
| CI | Python, Node, JVM and genuine-OCR steps green on `21e3281` |
| Genuine OCR (local) | Tesseract 5.4.0 (`eng` only) extracted synthetic SMS/WhatsApp/e-mail screenshots at ~0.94–0.95 confidence |
| Genuine QR (local) | OpenCV 5.1.0 decoded URL, text, `upi://pay` and `ftp://` payloads; blank → `no_code`, garbage → `invalid` |
| API runtime (local) | Live uvicorn: `/health`, `/ready`, V1/V3 endpoints, 422/413/429 limits, no submitted content in the access log |
| URL network safety | Submitted URL never fetched (counting listener saw zero connections) |
| Reputation honesty | No provider configured; structural analysis retained and `not_checked` shown |
| Streamlit Cloud V3 | Hosted app serves `V3.0.0`; browser run against the public URL: all eight sections, brand bar, "Developed by Charan A M" footer |
| Hosted SMS scan | "Likely spam", model layer 10.0/10, threshold 2.7/10, separate rule evidence |
| Hosted WhatsApp / e-mail | Rule evidence shown; no model score; validation caveat visible |
| Hosted URL analysis | Host shown, structural findings, "reputation not checked", never-fetched note |
| Hosted OCR | Real Tesseract on the Cloud image: 95% mean word confidence, extracted `URGENT`/`OTP`, editable corrected text, second "Analyze corrected text" run returned "Likely spam" with the model layer |
| Hosted QR | `upi://pay` decoded on the host: payee `merchant@example`, name `Example Store`, amount `125.00`, self-declared warning, "does not initiate" warning |
| Hosted assistant | Local curated answer returned; no language-model claim |
| Hosted academy / incident | Modules and exercise present; checklist built with 1930 and cybercrime.gov.in |
| Hosted analytics | F1 0.9394, threshold 0.27, 384 checks, "Artifact loaded and checksum-verified in this process … scikit-learn 1.9.1", both full hashes match |
| Hosted mobile layout | 360 px: 0 overflowing elements, 24/24 channel-matrix cards inside the viewport, no horizontal scroll |
| Hosted console | No app exceptions; only Streamlit Cloud platform calls (heap analytics CDN 404, `/api/v2/user/details` 404, CSRF 403 on `event/open`) |
| Visual pass (local) | 32 screenshots at 360/768/1366/1920; no horizontal overflow |
| Browser extension runtime | Loaded unpacked MV3 in isolated Chromium; popup, OTP finding, inert XSS payload, no external requests; manifest `activeTab` only |
| Launcher | `run_v3.bat` + `scripts/v3_launcher.py` picked a free port, waited for health, stopped only its own children |
| Dependency audit | `pip-audit` found no known vulnerabilities (point-in-time) |
| Android build | APK 41,448 bytes, SHA-256 `C1C84536857011DD9CCF039872F8A1FD3EBC7FFA0AEB491277CE91B645670F1F`, only `INTERNET` permission; not committed |
| Android code | `Json`, `BackendClient`, `LocalRules` compiled and run on a desktop JVM against the live API; CI repeats the smoke build |

### IMPLEMENTED BUT NOT RUNTIME VERIFIED

| Area | Why | How to close |
|---|---|---|
| Android on-device UI, share sheet, image picker | No emulator or physical device attached | Follow `docs/android-device-checklist.md` (15 scenarios) |
| Docker image build/run | Docker is not installed | Build `backend/Dockerfile`, run it, repeat the API checks in-container |
| Public API HTTPS host | No account/credential used; deployment not authorized | Deploy to the recommended host, then verify `/ready` and limits externally |
| Extension "current page" via a real toolbar click | Automation cannot perform Chrome's toolbar click that grants transient `activeTab` | Manual steps documented; the shipped manifest is unchanged |
| Hindi/Kannada OCR | Only `eng`/`osd` language data installed | Install and validate the language data before claiming either |
| Reputation provider lookup | No provider/key configured | Configure explicitly and test with consent; never fabricate |

### BLOCKED

- **Android device runtime** — blocked on hardware/emulator availability.
- **Docker build** — blocked on Docker not being installed on this machine.
- **Public API HTTPS host** — no hosting account was created or purchased.
- **Hosted OCR in other languages** — language data not installed.

## Publication record

1. `git fetch` confirmed the remote at `8389aa1` with no conflicting branches or
   `v3*` tags.
2. `feature/v3-cyberguardian` (`f0d59e8`) was pushed; `master` was merged with
   `--no-ff` and pushed as `88a5f12`. No force-push, no branch deletion and no
   unrelated history rewrite.
3. `v3.0.0` was created and pushed (`refs/tags/v3.0.0`).
4. The first Cloud build did not start the app ("Error running app", health 503).
   The only deployment-relevant addition was the new `packages.txt`, which
   combined comment lines with `libglib2.0-0`. The file now contains only
   `tesseract-ocr` and `tesseract-ocr-eng`, and `requires-python` was widened to
   `>=3.12,<3.15` to match the app's Cloud runtime (Python 3.14). The next build
   started normally; no manual dashboard action was needed.
5. CI on the follow-up commit: 384 Python tests, 18 extension tests, artifact
   checksum, Android JVM smoke and entry-point import all green.

Why the CI fix was also needed: the Python test that runs the extension suite
passed a bare directory to `node --test`, which Node 22 (the pinned CI version)
does not expand. The test now passes explicit `*.test.mjs` files and the workflow
uses the same glob; Node 26 locally behaved differently, which is why the local
run had passed.

## Manual actions still required

- **Streamlit Cloud**: none right now. The app rebuilt from `master` on push.
  If a later push does not rebuild, open `https://share.streamlit.io`, select the
  app, and use **Reboot** (or **Manage app → Reboot**) once. Do not recreate the
  app: that changes the public URL.
- **FastAPI for Android**: deploy `backend/Dockerfile` over HTTPS, then set the
  backend URL in the app and run the device checklist. Until then the Android app
  is an offline-rules demo and must not be described as reaching a public API.
- **Android release**: build/sign an APK on a machine with the SDK and test on a
  physical device. No APK or signing key is in this repository.

## Rollback

- Before merge (historical): `master` was `8389aa1`.
- After push: `git revert -m 1 88a5f12` (keep public history; do not rewrite).
- Streamlit Cloud: in the app's **Settings → …** choose the previous commit, or
  revert and let it rebuild. The app is stateless.
- API: redeploy the previous image/tag; the service is stateless.
- Android: keep the previous APK; no store release was made.

## Evidence locations (git-ignored QA)

`verification/` contains the runtime probes, screenshots and logs:
`hosted_verify_v3.py`, `hosted_ocr_flow.py`, `hosted_analytics_probe.py`,
`hosted-verification.json`, `hosted-*.png` (desktop and 360 px),
`test_streamlit_upload.py`, `test_extension_runtime.py`,
`test_api_runtime.py`, `test_launcher.py`, `check_scan_matrix.py`,
`pytest-full.txt`, `pip-audit.txt`, `runtime-ocr-result.png`,
`runtime-qr-result.png`, 32 local page screenshots and the extension probes.
APKs, keys, screenshots and local logs are not committed.

## Honest limitations

- The held-out F1 0.9394 is an English SMS research measurement (2011 dataset),
  not modern fraud accuracy and not a universal probability.
- WhatsApp, e-mail, URL, screenshot and QR inputs never receive the SMS model
  score; they receive labelled rules, structural analysis, OCR/QR output and
  guidance.
- Hosted OCR needs the Cloud image to install `packages.txt`; it worked during
  this verification (Tesseract on the host), but OCR remains an optional local
  tool, English-only, with a 20-second timeout and a manual fallback.
- Images are processed in the host process and are not written by this
  application code; platform infrastructure logging is outside this project's
  control.
- The browser extension is a developer build and is not published to any store.
- The public API and the Android app are not deployed together; the Android app
  must not be claimed to reach a public backend yet.
- Reputation stays `not_checked` (no provider/key).
- Hosted Python is 3.14 (Cloud dashboard setting, not changeable in place).
  Imports, the full test suite and an AppTest render were also verified on
  3.14.3 locally; the artifact itself pins scikit-learn 1.9.1.
- Streamlit Cloud sleeps idle apps; the first request after sleep is slower.
