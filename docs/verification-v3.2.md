# V3.2 verification record — CG Smart Shield

Date: 2026-12-15
Branch: `feature/v3.2-smart-shield` (from V3.1 tip `420c4e8`)
Hosting decision: Vercel only (Next.js frontend + FastAPI service in one Vercel Services
project). Streamlit V3.0 remains the live fallback until a hosted Vercel deployment is
verified and approved.

## What is verified locally

| Check | Result |
|---|---|
| Python suite (`pytest -q`, `PYTHONPATH=app;src`) | **437 passed**, 1 third-party Starlette/httpx deprecation warning |
| Browser-extension Node tests (`node --test tests`) | **23 passed** |
| Next.js type check (`npm run typecheck`, TypeScript 5.9.3) | passed |
| Next.js production build (`next build`, Next 16.5.1, Turbopack) | passed; routes `/`, `/scan`, `/protection`, `/resources`, `/pyapi/[...path]` |
| Self-contained API bundle (`api/`) | imported from `api/index.py`; `scamdetector` resolved to `api/src`, model loaded from `api/models`, `/ready` returned 200, `/v3/scan`, `/v3/qr-text`, `/v3/metrics` returned 200 |
| Simulated Vercel `/api` prefix | `VERCEL=1` + `GET /api/health`, `POST /api/v3/scan`, `POST /api/v3/qr-text`, `GET /api/v3/metrics` all returned 200 |
| Real-browser E2E (`verification/v32_web_check.py`, Chrome, production `next start` on :3005, FastAPI on :8001) | passed; no console errors before the deliberate 404 probe |
| Browser OCR (Tesseract.js 7.0.0, self-hosted worker/core/`eng`) | extracted the synthetic screenshot text, including OTP `482913`; checked as chat text → "Possible scam" |
| Browser QR (jsQR 1.4.0) | decoded `upi://pay?pa=reward.desk@upi&pn=Reward%20Department&am=4999&cu=INR`; `/v3/qr-text` returned UPI fields and the no-pattern-still-verify message |
| SMS model path | flagged example; outcome shown first, findings list rendered; WhatsApp tab did not expose SMS model detail |
| URL scan | structural findings returned; no fetch |
| Accessibility toggles | large type and high contrast applied and persisted across reload |
| `/pyapi` bridge | `/pyapi/health` → 200; `/pyapi/v3/not-a-route` → 404 |
| Extension in real Chromium (`verification/ext_check.py`, extension loaded in a persistent context) | popup loads with "Protection is on"; SMS check shows "Strong warning signs were found", badge "Rule-based only", 3 findings; Pause button switches state to "Protection is paused"; no page errors |

Screenshots and the JSON report are written by the E2E script to `verification/`
(git-ignored, not in the release or deployment bundle).

## Vercel-specific findings

- Vercel supports FastAPI ASGI apps and multi-service projects ("Vercel Services",
  Beta on all plans) from a root `vercel.json`; the docs describe a private service
  binding and a public rewrite as used here.
- Native Tesseract, OpenCV and pyzbar are not expected to be available in the Vercel
  Python function. The server image endpoints therefore report unavailable there, and
  the web app performs OCR and QR extraction in the browser with assets served from
  `web/public/tesseract` (no third-party CDN).
- The root `requirements.txt` is kept unchanged for the Streamlit fallback. The
  Vercel API service has a separate, slim `api/requirements.txt`; `api/` holds a
  generated copy of the package, model, content and metrics, guarded against drift by
  `tests/integration/test_vercel_bundle.py`.

## Android build

- `android/build/outputs/apk/debug/CyberScamDetection-debug.apk`
- package `com.charanam.cyberscamdetection`, versionCode `5`, versionName `3.2.0`
- application label `CG Smart Shield`
- permissions: `INTERNET`, `POST_NOTIFICATIONS`
- size: 202,527 bytes
- SHA-256: `35AAE15435A0ABA86C8B806F26A600103AF0152396A511FECCCF2988A3B243D7`
- Debug-signed only; not for distribution.

Earlier emulator work verified launch and `ACTION_PROCESS_TEXT` reception for a
previous V3.2 debug build. This rebuilt APK carries the final "CG Smart Shield" label;
a repeat emulator/device check was not completed after the rebuild.

## Not verified — do not claim as done

- **No hosted Vercel deployment exists.** Build, dependency install inside the
  service root, function bundle size, service binding, CDN headers and cold-start
  latency on Vercel are unobserved.
- **No verified Vercel URL**, so Android and the extension remain configurable but
  unconfigured for hosted analysis.
- **Upstash distributed rate limiting** was not provisioned or tested; default mode
  is `per_instance` and `/health` reports it.
- **Notification-listener behaviour** on a physical Android device and in real
  WhatsApp/Gmail/Telegram apps remains unverified.
- **Extension UI** was exercised in Chromium for popup load, SMS selection analysis,
  rule badge/findings and pause state. The right-click context-menu entry itself,
  current-URL page check, and the hosted-analysis consent/network flow were not
  re-clicked in a real browser this session; Node tests cover their logic and guards.

## Remaining owner actions

1. Review `docs/vercel-deployment.md`.
2. Approve and run the first Vercel deployment (Hobby, Services preset, root
   directory = repository root), then complete the verification checklist there.
3. Decide whether to configure an Upstash free-tier store for distributed rate
   limiting (owner approval required before creating any resource).
4. Only after hosted verification: record the URL here, configure Android
   (`https://<project>.vercel.app/api`) and the extension
   (`https://<project>.vercel.app/api/v3/scan`), and merge the development branch.
