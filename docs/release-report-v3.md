# AI CyberGuardian V3.0 — final delivery report

Date: 2026-12-12
Branch: `feature/v3-cyberguardian`
Base: `master` at `8389aa1` (unchanged; no merge, push or deployment performed)
Production model: unchanged English SMS classifier
(`e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d`,
F1 0.9394, threshold 0.27)

This report separates what was actually run from what is implemented but still
needs hardware, Docker or an approved deployment. Nothing below converts a
static check into a runtime claim.

## Classification

### VERIFIED WORKING

| Area | Evidence |
|---|---|
| English SMS model | `scripts/verify_artifact.py`: artifact OK, checksum and dataset hash match, sklearn 1.9.1 local/file match |
| Python regression suite | `384 passed, 1 warning in 18.75s`; no skips; the warning is third-party Starlette/httpx |
| Browser-extension rule suite | `18 pass, 0 fail` (`node --test tests`) |
| Genuine OCR | Real Tesseract 5.4.0 (`eng` only) extracted synthetic SMS/WhatsApp/e-mail screenshots at ~0.94–0.95 confidence |
| OCR end to end | `engine.analyze_input`, live `POST /v3/ocr`, and a real Chrome upload through Streamlit all returned the visible text; the corrected text box is editable and drives a second analysis |
| Genuine QR | Real OpenCV 5.1.0 decoded URL, plain text, `upi://pay` and `ftp://` payloads; blank → `no_code`, garbage → `invalid`/clean 400 |
| QR safety | Decoded URL never opened (local counting listener saw zero hits); UPI fields parsed, payee marked self-declared, no payment initiated |
| API runtime | Live uvicorn: `/health`, `/ready`, V1/V3 endpoints, 422 limits, 413 upload limit, 429 + `Retry-After`, no submitted content in the access log |
| Local TLS | uvicorn served HTTPS with a self-signed certificate; test request returned 200 |
| URL network safety | Submitted URL never fetched (counting listener verified zero connections) |
| Reputation honesty | No provider configured; UI/API retain structural analysis and `not_checked`; no invented keys or results |
| Streamlit interface | 8 sections; AppTest plus real Chrome; OCR/QR uploads; corrected-text analysis |
| Visual pass | 32 screenshots (360/768/1366/1920); no horizontal document overflow; one mobile clip found and fixed (channel matrix now stacks below 660 px); targeted 360/480/768 probe: 24 cells, 0 outside, 0 clipped |
| Browser extension runtime | Loaded unpacked MV3 in an isolated Chromium profile; real action popup via `chrome.action.openPopup()`; message path, OTP finding, inert XSS payload, Clear, no console errors, no external requests; manifest still `activeTab` only |
| Launcher | `run_v3.bat` skipped occupied 8501/8502, started on 8503 + API 8000, waited for real health, stopped only its own children on Ctrl+Break |
| Dependency audit | `uvx pip-audit -r requirements.txt -r requirements-api.txt` → no known vulnerabilities (point-in-time) |
| Android build | APK 41,448 bytes, SHA-256 `C1C84536857011DD9CCF039872F8A1FD3EBC7FFA0AEB491277CE91B645670F1F`, apksigner OK, only `INTERNET` permission |
| Android code | Exact `Json`, `BackendClient`, `LocalRules` compiled and run on a desktop JVM against the live API; offline rule smoke passed |

### IMPLEMENTED BUT NOT RUNTIME VERIFIED

| Area | Why | How to close |
|---|---|---|
| Android on-device UI, share sheet, image picker | No emulator or physical device attached (`adb devices` empty) | Follow `docs/android-device-checklist.md` (15 scenarios) |
| Docker image build/run | Docker is not installed | Build `backend/Dockerfile`, run it, repeat the API checks in-container |
| Public API HTTPS host | No account/credential used and no deployment allowed yet | Deploy to the recommended host after approval; verify `/ready` and limits externally |
| Streamlit Cloud V3 | Branch not merged; hosted app still serves the pre-V3 commit | Merge after approval, reboot the app, re-run post-deploy checks |
| Extension “current page” via a real toolbar click | Automation cannot perform Chrome’s toolbar click that grants transient `activeTab` | Manual steps are documented; the rendering path was exercised with a test-only `tabs` grant and the shipped manifest is unchanged |
| Hindi/Kannada OCR | Only `eng` and `osd` language data installed | Install and validate the language data before claiming either |
| Reputation provider lookup | No provider/key configured | Configure explicitly and test with consent; never fabricate |

### BLOCKED

- **Push, merge or deploy of V3.0** — requires explicit approval. Nothing was
  pushed, merged or deployed.
- **Android device runtime** — blocked on hardware/emulator availability.
- **Docker build** — blocked on Docker not being installed on this machine.
- **Hosted V3 verification** — blocked on the approved merge/reboot.

## What changed in this verification cycle

- OCR: Tesseract discovery (`TESSERACT_CMD` → PATH → standard Windows paths),
  installed-language reporting, 20-second timeout, genuine extraction tests;
  Streamlit screenshot flow now shows extracted text for review and lets the
  user correct it before choosing SMS/WhatsApp/e-mail. The corrected-text box is
  keyed by the image digest, so a second upload never reuses the first image's
  edits.
- QR: OpenCV headless decoder confirmed; non-web schemes classified as `other`;
  genuine decode tests; UPI warnings retained.
- API: real-upload OCR/QR tests, live runtime probe, TLS and log checks.
- Visual: mobile channel matrix stacked as labelled cards; 32 screenshots
  re-captured with no document overflow.
- Extension: isolated-profile runtime probe and screenshots.
- Android: physical-device checklist added; APK preserved and checksum
  re-verified.
- Deployment: local API evidence, Docker limitation and host recommendation
  documented.
- Launcher: `run_v3.bat` + `scripts/v3_launcher.py` with port detection, health
  waits, clear errors and child-only shutdown.
- CI: installs `tesseract-ocr`/`tesseract-ocr-eng` so genuine OCR tests run on
  Ubuntu; `qrcode` is already in `requirements-dev.txt`.

## Release commit and merge plan (not executed)

The feature work is on `feature/v3-cyberguardian`; this cycle’s verification
changes are committed on the same branch after `5bc2020` (see
`git log --oneline master..feature/v3-cyberguardian`).

1. Review `git log --oneline master..feature/v3-cyberguardian` and
   `git diff --stat master...feature/v3-cyberguardian`.
2. Confirm CI is green on the branch (Python, Node, JVM and genuine OCR).
3. Merge with history preserved:
   ```cmd
   git switch master
   git merge --no-ff feature/v3-cyberguardian -m "release: AI CyberGuardian V3.0"
   ```
4. Push `master` **only after release approval**.
5. Streamlit Cloud: point the app at `master`, reboot and run the post-deploy
   checks in `docs/deployment.md`.
6. API: deploy `backend/Dockerfile` to the chosen host, verify `/ready` over
   HTTPS, then set the Android backend URL and build a signed release APK.
7. Keep the V3 feature branch until hosted verification is complete.

## Rollback

- Before merging: `git switch master` (master is untouched at `8389aa1`).
- After merging but before pushing: `git reset --hard 8389aa1`.
- After pushing: `git revert -m 1 <merge-commit>` (do not rewrite public
  history).
- Streamlit Cloud: select the previous commit/branch in the dashboard and
  reboot the app.
- API: redeploy the previous image/tag; the service is stateless.
- Android: keep the previous APK; no store release was made.
- Local: no data migration exists, so rollback has no database step.

## Evidence locations (git-ignored QA)

`verification/` contains the runtime probes, screenshots and logs:
`test_streamlit_upload.py`, `test_extension_runtime.py`,
`test_api_runtime.py`, `test_launcher.py`, `check_scan_matrix.py`,
`pytest-full.txt`, `pip-audit.txt`, `runtime-ocr-result.png`,
`runtime-qr-result.png`, `scan-matrix-360.png`, extension and 32 page
screenshots. APKs, keys, screenshots and local logs are not committed.

## Honest limitations

- The held-out F1 0.9394 is an English SMS research measurement (2011 dataset),
  not modern fraud accuracy and not a universal probability.
- WhatsApp, e-mail, URL, screenshot and QR inputs never receive the SMS model
  score; they receive labelled rules, structural analysis, OCR/QR output and
  guidance.
- OCR is English-only in this environment. Images are processed locally and are
  not uploaded or retained; the OCR library uses a short-lived temporary file and
  deletes it. Hosted infrastructure logging remains outside this project’s control.
- The browser extension is a developer build and is not published to any store.
- No public HTTPS API or hosted V3 deployment was verified in this cycle.
