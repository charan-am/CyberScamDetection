# V3.2 verification record — CG Smart Shield

Date: 2026-12-15
Branch: `feature/v3.2-smart-shield`, release branch `release/v3.2.0`, tag `v3.2.0`
Hosting: Vercel only (Next.js frontend + FastAPI service in one Vercel Services
project, `ekatva/cg-shield`, Hobby plan). The V3.0 Streamlit app remains live as a
fallback and `master` was not merged or rewritten.

## Public endpoints

| What | URL |
|---|---|
| Website | <https://cg-shield.vercel.app> |
| Public API base | <https://cg-shield.vercel.app/api> |
| Health | <https://cg-shield.vercel.app/api/health> |
| Interactive API docs (public) | <https://cg-shield.vercel.app/api/docs> |
| V3.0 Streamlit fallback | <https://charan-cyber-scam-detection.streamlit.app/> |

## Local verification

| Check | Result |
|---|---|
| Python suite (`pytest -q`, `PYTHONPATH=app;src`) | **437 passed**, 1 third-party Starlette/httpx deprecation warning |
| Browser-extension Node tests (`node --test tests`) | **23 passed** |
| Next.js type check (`npm run typecheck`, TypeScript 5.9.3) | passed |
| Next.js production build (`next build`, Next 16.5.1, Turbopack) | passed; routes `/`, `/scan`, `/protection`, `/resources`, `/pyapi/[...path]` |
| Self-contained API bundle (`api/`) | imported from `api/index.py`; `scamdetector` resolved to `api/src`, model loaded from `api/models`, `/ready` returned 200, `/v3/scan`, `/v3/qr-text`, `/v3/metrics` returned 200 |
| Simulated Vercel `/api` prefix | `VERCEL=1` + `GET /api/health`, `POST /api/v3/scan`, `POST /api/v3/qr-text`, `GET /api/v3/metrics` all returned 200 |
| Vercel bundle regression tests (`tests/integration/test_vercel_bundle.py`) | **18 passed** after anchoring `.vercelignore` patterns |
| Local real-browser E2E (`verification/v32_web_check.py`, Chrome, production `next start` on :3005, FastAPI on :8001) | passed; no console errors before the deliberate 404 probe |
| Browser OCR (Tesseract.js 7.0.0, self-hosted worker/core/`eng`) | extracted the synthetic screenshot text including OTP `482913`; checked as chat text → "Possible scam" |
| Browser QR (jsQR 1.4.0) | decoded `upi://pay?pa=reward.desk@upi&pn=Reward%20Department&am=4999&cu=INR`; `/v3/qr-text` returned UPI fields and warnings |
| SMS model path | flagged example; outcome shown first, findings list rendered; WhatsApp/email/URL/QR never expose an SMS model score |
| URL scan | structural findings returned; no fetch |
| Accessibility toggles | large type and high contrast applied and persisted across reload |
| `/pyapi` bridge | `/pyapi/health` → 200; `/pyapi/v3/not-a-route` → 404 |
| Extension in real Chromium (`verification/ext_check.py`) | popup loads with "Protection is on"; SMS check shows "Strong warning signs were found", badge "Rule-based only", 3 findings; Pause switches state to "Protection is paused"; no page errors |

## Hosted API verification

Script: `verification/v32_hosted_api_check.py` against
`https://cg-shield.vercel.app/api`. Result: **71 of 72 checks passed**. The one
failure was the deliberately oversized 9 MB multipart upload, which Vercel's edge
rejected with a connection reset before the Python function ran (see limitations).
A normal screenshot upload reached the function and returned an honest
`status: "manual_required"` response.

| Area | Observed result |
|---|---|
| Health | 200, `version: 3.2.0`, `rate_limit: "per_instance"`, `server_ocr: false`, `server_qr: false`, `browser_ocr: true`, `browser_qr: true`, `qr_payload_analysis: true` |
| Readiness and model | `/ready` 200 `model_loaded: true`; `/v3/model` threshold `0.27`, sklearn `1.9.1`, validated channels `["sms"]`, dataset SHA-256 `7d039a24…`, artifact integrity unchanged |
| Metrics | 515 test rows, accuracy `0.9844660194174757`, precision `0.8985507246376812`, recall `0.9841269841269841`, F1 `0.9393939393939394` |
| SMS | 200, model flagged, raw score `0.9585172067792068` vs threshold `0.27`, rule indicators present; response did not echo the message or OTP |
| WhatsApp / email / other chat | 200, `model: null`, `model_applicability: "not_validated"`, rules only |
| URL | 200, `model: null`, `model_applicability: "not_applicable"`, structural findings only; URL never fetched |
| QR text | 200, UPI parsed (`reward.desk@upi`, amount `4999`), warning indicator; no model |
| Assistant | 200, local knowledge base, `external_ai_used: false`, steps and official sources returned |
| Validation | invalid kind `422`, empty text `400`, missing/oversized/extra fields `422`, empty QR `422`, missing URL `422`, empty question `422`, unknown route `404`, wrong method `405` |
| Body limit | 40 KB JSON rejected with `413 {"detail":"Request body is too large."}`; marker text not echoed |
| Image endpoints | missing file `422`; a real screenshot returns `200` with `status: "manual_required"` and `model: null`, not a fabricated decode |
| CORS | no `Access-Control-Allow-Origin` for an arbitrary origin; preflight not permissive |
| Security headers | HSTS, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cache-Control: no-store` on health |
| Rate limiting | per-instance window; the 29th request in the sampled window returned `429` with `Retry-After: 47` and a safe JSON body. This is **not** a global limit |
| API docs | `/api/docs` 200 and `/api/openapi.json` 200; schema only, no data or secrets |

## Hosted browser verification

Script: `verification/v32_hosted_web_check.py` (real Chrome via Playwright) against
the public site. Result: **68 of 68 checks passed**, with **no console errors, page
errors, bad responses or third-party requests**. Two `ERR_ABORTED` entries for
`/cg-shield.svg` were benign duplicate/cancelled image loads, not failures.

| Area | Observed result |
|---|---|
| Four sections | Home, Scan, Protection, Resources all render via the header; each has the expected heading |
| Six scan channels | SMS, WhatsApp, Email, Other text, URL, Screenshot/QR all return a result |
| Outcome wording | every result leads with a warning or "still verify"; never asserts that a message is safe |
| WhatsApp/email/other text | rules-only outcome; SMS model detail never appears |
| URL | structural findings and "registered domain" shown; link is not opened |
| Browser OCR | downloaded the self-hosted `eng.traineddata.gz` from Vercel (10,923,060 bytes, SHA-256 `ED350F37…` matching local), extracted OTP `482913`, and analysed the text |
| Browser QR | decoded the UPI payload locally with jsQR, showed the payee/amount, analysed via `/api/v3/qr-text`; no extra tab opened |
| Assistant | answered an OTP question from the local knowledge base with steps and official sources; no external AI |
| Resources | citations (UCI SMS Spam Collection, DOI paper), measured accuracy/F1 and the "no universal fraud probability" explanation present |
| Emergency help | 1930 and cybercrime.gov.in links present |
| Accessibility | large type and high contrast applied and persisted after reload |
| Desktop layout | 1280×900, no horizontal overflow |
| Mobile layout | 390×844, all four sections, navigation visible, no horizontal overflow; SMS scan works |
| Bridge | `/pyapi/health` 200 from the page; page makes no request to the private backend host |

Selected timings (warm runs, milliseconds): home DOMContentLoaded 2212; client
navigation 94–532; SMS scan 950; WhatsApp 936; email 914; other text 903; URL 911;
QR decode 1545; QR analysis 920; assistant 1655; OCR extraction 9843 and OCR
analysis 11684. Cold starts are slower and the first Tesseract language download
can take much longer (see limitations).

## Deployment facts

- Deployed source commit: `f911823ec8426e8513ba261969281cfb9b2ab190`.
- Production deployment: `dpl_3XswhRQ8i2UinGKReFr7omudW2jn`, ready on 2026-12-15,
  aliased to the public production URL <https://cg-shield.vercel.app>. The
  deployment-specific URL is protected by Vercel Authentication and is not the
  public link.
- First production deployment `dpl_AUh8yFrkZTY55BXAUHdZcLG2eS95` returned 404
  because `.vercelignore`'s unanchored `app/` pattern excluded `web/app/`.
- Fix commit `055741e` anchors the patterns and adds a regression test.
- The release tag `v3.2.0` includes documentation-only commits after `f911823`;
  the deployed web/API bundle is unchanged.
- Python function bundle observed at **48.27 MB**; install log showed a 238.29 MB
  dependency tree before Vercel optimization.
- No Vercel environment variables, add-ons, Upstash store or paid resources.

## Android build

- `android/build/outputs/apk/debug/CyberScamDetection-debug.apk`
- package `com.charanam.cyberscamdetection`, versionCode `5`, versionName `3.2.0`
- application label `CG Smart Shield`
- permissions: `INTERNET`, `POST_NOTIFICATIONS`
- size: 202,527 bytes
- SHA-256: `E67D3BC97752B5786801BD596B221F9905F28867DB8DA78560D207DA0C4AA125`
- Default backend URL is now `https://cg-shield.vercel.app/api`; local analysis is
  still the default and hosted transmission still requires the consent tick.
- Debug-signed only; not for distribution. The debug keystore is git-ignored.

Earlier emulator work verified launch and `ACTION_PROCESS_TEXT` reception for a
previous V3.2 debug build. This rebuilt APK was **not** installed on a device or
emulator after the URL change.

## Not verified — do not claim as done

- **Global/distributed rate limiting.** Only the per-instance limiter is active.
  Upstash was not provisioned or tested.
- **Android on a physical device.** Notification-listener behaviour, real
  WhatsApp/Gmail/Telegram share flows and the hosted scan from the rebuilt APK
  remain unverified.
- **Android hosted OCR/QR.** The public Vercel service does not provide server
  image decoding; Android image analysis needs the website or a future device-side
  decoder.
- **Extension hosted-analysis flow in a real browser.** The popup, local SMS
  check, rule badge and pause state were exercised in Chromium. The hosted
  consent/network path, the native right-click context-menu entry and the
  current-URL page check were not re-clicked this cycle; Node tests cover their
  guards.
- **Uploads above Vercel's edge body limit.** The platform resets the connection
  before the app's 8 MB multipart check can produce a JSON error.
- **Custom domain, Vercel Git integration, analytics, uptime monitoring.** None
  were configured.

## Owner actions remaining

1. Optionally configure an Upstash free-tier store for a true global rate limit
   (owner approval required before creating any resource).
2. Install the rebuilt APK on a physical device and test the notification listener
   and real share flows.
3. Re-test the extension's hosted consent flow in a normal Chrome profile.
4. Decide whether to keep or disable the public `/api/docs` endpoint.
5. Merge `release/v3.2.0` into `master` only if and when the owner wants V3.2 to
   replace the V3.0 Streamlit deployment.
