# Vercel deployment — CG Smart Shield V3.2

Status of this document: **deployed to production and verified on 2026-12-15.**
The owner approved a public Vercel deployment of the V3.2 branch. This document
records the actual project, URLs, configuration, verification results and rollback
procedure.

| Item | Value |
|---|---|
| Website | <https://cg-shield.vercel.app> |
| Public API base | <https://cg-shield.vercel.app/api> |
| Vercel project | `ekatva/cg-shield` (account `charan-am`, team `ekatva`) |
| Plan | Hobby (free). No paid add-ons or external data stores |
| Release branch | `release/v3.2.0` |
| Release tag | `v3.2.0` (annotated; created only after hosted verification) |
| Deployed source commit | `f911823ec8426e8513ba261969281cfb9b2ab190` |
| Production deployment | `dpl_3XswhRQ8i2UinGKReFr7omudW2jn` |

The deployment-specific URL (`cg-shield-koe12yv4t-ekatva.vercel.app`) sits behind
Vercel Authentication, so use the production alias above. The tag and release
branch also contain later documentation-only edits; the web and API bundle is the
one from `f911823`. See `docs/verification-v3.2.md`.

The existing V3.0 Streamlit app stays live at
<https://charan-cyber-scam-detection.streamlit.app/> as a fallback throughout.

## Architecture: one Vercel project, two services

Vercel Services (Beta, available on all plans, including Hobby) lets a single
project deploy a Next.js frontend and a Python FastAPI backend from one repository.
The repository root holds the single `vercel.json`.

```text
Browser (same origin)
   │  GET /, /scan, /protection, /resources, static assets
   ▼
frontend service  (root: web/, Next.js 16 App Router, React 19, TypeScript, Tailwind 4)
   │  POST /pyapi/v3/scan  → app/pyapi/[...path]/route.ts  (server-side allowlisted proxy)
   │  uses environment BACKEND_URL injected by the service binding
   ▼
backend service   (root: api/, FastAPI + unchanged sklearn model)   ← private
   ▲
   │  optional public path: /api/*  (rewrite in vercel.json, no CORS by default)
   │
Android app (backend URL https://cg-shield.vercel.app/api)
CG Shield extension (endpoint https://cg-shield.vercel.app/api/v3/scan)
```

- `/pyapi/*` is served by a Next.js Route Handler, so the browser never sees the
  API origin and the backend does not need public CORS for the website.
- `/api/*` is a top-level rewrite to the backend so the Android app and the
  browser extension can be configured after deployment. The backend accepts both
  `/v3/...` (private binding) and `/api/v3/...` (public prefix) on Vercel by
  stripping the `/api` prefix in `create_app` when `VERCEL` is set.
- The model artifact, scoring domain and "no universal probability" rules are
  unchanged from V3.0.

### Why `api/` is a self-contained service root

Vercel builds each Python service from its own root directory; files outside
that root are not reliably available at build time. Vercel also installs the
dependencies declared in that root's `requirements.txt`.

- The repository's root `requirements.txt` is the **Streamlit** runtime and must
  stay complete for the live fallback (about 550 MB installed), which risks the
  standard 500 MB function bundle limit.
- `api/` therefore carries a slim `requirements.txt` (FastAPI, Pydantic,
  Starlette, python-multipart, scikit-learn 1.9.1, SciPy, NumPy, joblib, Pillow,
  requests) and a byte-for-byte copy of `src/scamdetector`,
  `models/scam_clf.joblib(.sha256)`, `reports/metrics.json` and `content/*.json`.
- On the actual Vercel build the Python function was **48.27 MB**, well below the
  standard limit. The install log reported a 238.29 MB dependency tree before
  optimization; Vercel optimized it automatically.

**After changing anything under `src/scamdetector`, `models/`, `reports/metrics.json`
or `content/`, run:**

```cmd
python tools\sync_vercel_api.py
```

`tests/integration/test_vercel_bundle.py` fails when the copy drifts from the
canonical source, so a forgotten sync is caught before a push.

## Files that make up the deployment

| Path | Purpose |
|---|---|
| `vercel.json` | Services, private `BACKEND_URL` binding, `/api/*` and catch-all rewrites, security headers |
| `api/index.py` | FastAPI entrypoint (`index:app`) adding `api/src` to `sys.path` |
| `api/requirements.txt` | Slim runtime dependencies for the Vercel Python function |
| `api/.python-version` | `3.12` (Vercel default is also 3.12) |
| `api/src`, `api/models`, `api/reports`, `api/content` | Generated service copy (do not edit by hand) |
| `web/` | Next.js frontend; `package.json` + `package-lock.json` pin dependencies |
| `web/next.config.ts` | Security headers and CSP (no rewrites; the proxy is a route handler) |
| `web/app/pyapi/[...path]/route.ts` | Allowlisted, timeout-bounded, non-cached bridge to `BACKEND_URL` |
| `web/public/tesseract/` | Self-hosted Tesseract.js worker, three LSTM core builds and `eng` language data (~34 MB) |
| `.vercelignore` | Keeps tests, data, docs, Android, extension, verification, `.venv`, `web/node_modules` and `web/.next` out of the upload. Patterns are anchored (`/app/`, `/tests/`, …) so they cannot exclude `web/app/` |
| `.env.example` | Optional environment variables; no secrets committed |

`web/public/tesseract` is required at runtime and is served from the frontend's
CDN; it is intentionally not ignored.

## Environment variables

No variable is required for the website.

| Variable | Where | Required | Meaning |
|---|---|---|---|
| `BACKEND_URL` | frontend service, injected by `bindings` | automatic | Private URL of the backend service. Do not set it in the dashboard |
| `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | backend | optional | Distributed fixed-window rate limiting across instances via Upstash REST. Without them the limiter is per instance and `/health` reports `rate_limit: "per_instance"` |
| `SCAMDETECTOR_RATE_LIMIT`, `SCAMDETECTOR_RATE_WINDOW_SECONDS` | backend | optional | Defaults 30 requests / 60 s per client |
| `SCAMDETECTOR_ALLOWED_ORIGINS` | backend | optional | Comma-separated CORS origins, only if a browser client calls `/api/*` directly. The extension's granted host permission does not need CORS |
| `SCAMDETECTOR_REPUTATION_PROVIDER`, `SCAMDETECTOR_REPUTATION_API_KEY` | backend | optional | External reputation checks; still off unless a request sets `consent_reputation: true` |
| `AI_ENABLED`, `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`, `AI_TIMEOUT_SECONDS`, `AI_MAX_TOKENS` | backend | optional | Optional external AI for unmatched `/v3/assistant` questions. Off by default; requires `AI_ENABLED=true`, a supported provider (`openai`, `anthropic`, `gemini`), key and model, plus `external_ai_consent: true` on the request. Never provision a paid provider without approval; failures fall back to local guidance |

Commit no `.env*` file except `.env.example`. Vercel supplies `VERCEL=1`, which
the API uses only to trust Vercel's forwarded client IP for rate limiting and to
accept the `/api` prefix.

## Build and local verification commands

```cmd
:: 1. Regenerate the API service copy after Python edits
.venv\Scripts\python.exe tools\sync_vercel_api.py

:: 2. Full Python suite (currently 437 tests)
.venv\Scripts\python.exe -m pytest -q

:: 3. Frontend checks and production build
cd web
npm.cmd ci
npm.cmd run typecheck
npm.cmd run build
cd ..

:: 4. Extension tests (Node)
cd browser-extension
node --test tests
cd ..
```

Local production-style run:

```cmd
:: terminal 1 — API on 8001 (port 8000 is used by an unrelated local project on this machine)
.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8001

:: terminal 2 — Next.js production server
cd web
set BACKEND_URL=http://127.0.0.1:8001
npm.cmd start -- -p 3005
```

`verification/v32_web_check.py` drives Chrome through Playwright against
`http://127.0.0.1:3005` with the API on `:8001`. It checks all four pages, the
SMS model path, the WhatsApp no-model boundary, URL structure, genuine Tesseract.js
OCR extraction and feeding, genuine jsQR payload decoding and `/v3/qr-text`
analysis, accessibility toggles, the `/pyapi` bridge and 404 blocking. Evidence
and screenshots are written to `verification/` (git-ignored).

## What runs on Vercel and what does not

| Capability | Vercel deployment |
|---|---|
| SMS model (TF-IDF + logistic regression) | Runs in the Python service; artifact checksum and sklearn version still checked |
| Rules for SMS, WhatsApp, email, other chat text | Python service, unchanged |
| URL structural analysis | Python service, unchanged; URLs are never fetched |
| QR payload analysis (UPI fields, rules) | Python service via `POST /v3/qr-text`; payload is inert text |
| QR image decoding | **Browser-side** jsQR in the scan page; `/v3/qr` (image upload) is unavailable because pyzbar/OpenCV are not installed |
| Screenshot OCR | **Browser-side** Tesseract.js in the scan page; `/v3/ocr` (image upload) is unavailable because the tesseract binary is not installed |
| `/health` capabilities | Reports `server_ocr`/`server_qr` honestly per environment |
| Assistant, Academy, advisories, incident checklist, metrics | Python service, unchanged |
| Legacy Streamlit UI | Not part of the Vercel deployment; remains on Streamlit Cloud as fallback |

Native Tesseract, OpenCV and pyzbar need system libraries or large wheels that do
not belong in a Vercel function bundle. The browser path was chosen instead of
shipping broken endpoints, and the image never leaves the device. The OCR text is
reviewed/editable before it is sent as chat text (never scored by the SMS model);
the QR payload is shown before it is sent for UPI/rules analysis.

## Security and privacy posture in this deployment

- **Security headers** (root `vercel.json` and `web/next.config.ts`):
  `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: strict-origin-when-cross-origin`, HSTS, `Permissions-Policy`
  (camera, microphone, geolocation disabled) and a Content-Security-Policy that
  allows only same-origin scripts/styles/connections plus `blob:` workers and
  `'wasm-unsafe-eval'` for the local OCR engine.
- **No third-party requests from the page**: OCR assets are self-hosted. External
  links are normal anchor navigations chosen by the user and open in a new tab
  with `rel="noopener noreferrer"`.
- **API bridge**: forwards only an explicit allowlist of routes and methods,
  caps JSON bodies at 32 KB, aborts upstream calls after 20 s, never follows
  redirects, sets `Cache-Control: no-store`, and returns generic JSON on failure.
- **Rate limiting**: fixed-window per client (30/min default); trusting
  `x-forwarded-for` only on Vercel. Optional Upstash makes it distributed; without
  it the mode is disclosed by `/health`. Upstash has a free tier, but do not create
  any resource or paid add-on without the owner's approval.
- **Errors**: analysis failures return safe messages; no raw text is echoed in
  errors, headers or responses; the API has no request-body logging.
- **Privacy**: message text is sent to the API only when the user presses a
  check button and is processed in memory. Images and QR screenshots are not
  uploaded. No analytics or telemetry are installed. `/health` and `/v3/metrics`
  return metadata only.
- **Excluded from the upload**: tests, fixtures, datasets, docs, notebooks, the
  Android project and APK artifacts, the extension, `verification/`, `.venv`.

## Deployment performed

The owner approved the public deployment on 2026-12-15. Commands used from the
repository root (Vercel CLI 69.1.0, already signed in as `charan-am`):

```cmd
vercel.cmd deploy --prod --project cg-shield --create-if-missing --yes --logs
```

The project uses the root `vercel.json` Services configuration. No environment
variables were added in the dashboard and no Vercel add-on was purchased.

### First attempt and the fix

The first production deployment (`dpl_AUh8yFrkZTY55BXAUHdZcLG2eS95`) served a
404 from `/` even though the build succeeded. Cause: the unanchored
`.vercelignore` pattern `app/` also excluded `web/app/`, so the Next.js App Router
directory was missing from the upload. The fix anchors every directory pattern
(`/app/`, `/tests/`, …) and adds a regression test in
`tests/integration/test_vercel_bundle.py`. A dry-run now uploads
`web/app/page.tsx`, `web/app/pyapi/...`, the Tesseract assets and `api/index.py`.

### Post-deployment checks (all performed against the real URLs)

- `GET /` returns 200 with the expected "Stay alert" hero, all four navigation
  sections, CSP/HSTS/frame/content-type headers, and the CG loading animation.
- `GET /api/health` reports `version: 3.2.0`, `rate_limit: "per_instance"`,
  `server_ocr: false`, `server_qr: false`, `browser_ocr: true`, `browser_qr: true`.
- `GET /api/ready` reports `model_loaded: true`; `/api/v3/metrics` matches
  `reports/metrics.json` (515 rows, accuracy 0.984466…, F1 0.939393…).
- SMS/WhatsApp/email/URL scans, `/api/v3/qr-text` and `/api/v3/assistant` return
  the documented shapes; WhatsApp, email, URL and QR never receive a model score.
- Validation, 32 KB JSON limit, CORS refusal, unknown routes and method errors
  behave as documented. Rate limiting returned 429 with `Retry-After` after the
  per-instance window filled (30 requests / 60 s).
- Browser OCR downloaded the self-hosted `eng.traineddata.gz` (10,923,060 bytes,
  matching SHA-256), extracted the synthetic OTP `482913`, and analysed it.
  jsQR decoded the UPI payload without opening it.
- Desktop and 390 px mobile layouts render all four sections without horizontal
  overflow; accessibility toggles persist across reload.
- No console errors, page errors, third-party requests or bad responses in the
  hosted browser run.

The exact evidence, timings and limitations are in `docs/verification-v3.2.md`.

## Rollback

The V3.0 Streamlit app remains available and is unaffected by Vercel. To roll
back the Vercel site without rewriting history:

1. **Instant rollback (recommended):** open the `cg-shield` project in Vercel →
   **Deployments** → select the last known-good production deployment →
   **Promote to Production**. The alias `https://cg-shield.vercel.app` moves to
   that build. Alternatively `vercel.cmd rollback <deployment-url-or-id>` from
   the CLI, or `vercel.cmd rollback status cg-shield` to inspect a pending rollback.
2. **Redeploy an older commit:** create a temporary worktree at the desired
   commit/tag and run `vercel.cmd deploy --prod --project cg-shield --yes`.
   Do not force-push or delete tags/branches.
3. **Remove the public site entirely (if requested):** delete the `cg-shield`
   project in the Vercel dashboard or run `vercel.cmd project remove cg-shield`.
   This does not touch GitHub or the Streamlit fallback.
4. **Restore the V3.0 public app:** use Streamlit Cloud's commit selector as
   described in `docs/VERSION_RECOVERY.md`.

## Known limitations of this deployment

- **Rate limiting is per instance, not global.** `/api/health` reports
  `per_instance`. Across scaled function instances the effective limit is higher
  than 30 requests / 60 s. A true global limit needs an external store (Upstash
  or similar), which was **not** provisioned because it requires separate owner
  approval and an account.
- **Server-side OCR and QR image upload are unavailable on Vercel.** `/api/v3/ocr`
  and `/api/v3/qr` answer honestly (`manual_required`) instead of pretending to
  decode. The website performs OCR/QR in the browser; Android image analysis
  therefore needs the website or a future device-side decoder.
- **Uploads above Vercel's edge body limit** (about 4.5 MB) are refused by the
  platform before the Python function runs; the app's own 8 MB multipart limit is
  not reachable through the public URL. A 9 MB test upload ended with a connection
  reset from the edge, not a JSON error. Nothing was processed in that case.
- **Cold starts:** the first request after idle can take several seconds. The
  first Tesseract language download timed out at 60 s after 3.5 MB in one cold
  run and completed in 4.3 s on retry; the file is then cached by the browser/CDN.
- **Interactive API docs are public** at `/api/docs` and `/api/openapi.json`.
  They expose only the documented schema, not data or secrets. Disable them with
  a code change if the owner prefers a smaller public surface.
- **No custom domain** and no Vercel Git integration were configured. Deployment
  is CLI-driven from an approved commit.
- **Android notification-listener behaviour** on a physical device remains
  unverified. The APK was rebuilt with the hosted URL but was not installed on a
  device or emulator in this cycle.
- **Extension hosted-analysis consent/network flow** was not re-clicked in a real
  browser in this cycle; the popup's local flow and the hosted guards are covered
  by Chromium and Node tests.
