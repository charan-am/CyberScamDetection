# Vercel deployment — CG Smart Shield V3.2

Status of this document: **prepared and locally verified, not deployed.**
No Vercel account, token or team was available during development, and no public
deployment was authorised. Nothing here claims a hosted Vercel URL works until the
owner completes the verification checklist below.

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
Android app (backend URL https://<project>.vercel.app/api)
CG Shield extension (endpoint https://<project>.vercel.app/api/v3/scan)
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
  requests; estimated ~220 MB installed, not measured on Vercel) and a byte-for-byte
  copy of `src/scamdetector`, `models/scam_clf.joblib(.sha256)`,
  `reports/metrics.json` and `content/*.json`.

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
| `.vercelignore` | Keeps tests, data, docs, Android, extension, verification, `.venv`, `web/node_modules` and `web/.next` out of the upload |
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

## Deployment steps (owner approval required)

The first deployment is a Production deployment by default on Vercel, so do not
run it until release is approved.

1. Confirm Vercel plan choices (Hobby, no paid resources) and that the account
   has access to the repository.
2. From the repository root, with the Vercel CLI signed in:
   `vercel link` (new project; keep **Root Directory** at the repository root;
   framework preset **Services** — do not point Root Directory at `web/`).
3. If preview testing is approved without production: deploy and inspect the
   Preview URL. Preview deployments on Hobby are protected by Vercel
   authentication unless changed in project settings.
4. After deployment, verify with the exact URLs Vercel prints:
   - `GET https://<project>.vercel.app/` renders all four sections.
   - `GET https://<project>.vercel.app/api/health` returns
     `"version": "3.2.0"` and the actual `rate_limit` mode.
   - `GET https://<project>.vercel.app/api/ready` reports `model_loaded: true`.
   - A scan in the browser returns a result through `/pyapi`, and the network tab
     shows no request to the backend host.
   - Browser OCR and QR extraction still work from the deployed static assets.
   - `GET https://<project>.vercel.app/api/v3/metrics` matches `reports/metrics.json`.
   - Open the site in a private window and confirm no cookies or storage beyond
     the two accessibility flags.
5. Only then update the hosted endpoint references:
   - Android: users enter `https://<project>.vercel.app/api` as the backend URL
     (HTTPS is enforced for non-loopback hosts; `/v3/scan`, `/v3/qr-text` and
     `/v3/url` are appended). Image endpoints `/v3/ocr` and `/v3/qr` are not
     available on Vercel; use the website for screenshots/QR until a phone-side
     decoder exists.
   - CG Shield extension: enter `https://<project>.vercel.app/api/v3/scan` in the
     hosted panel and grant that origin when prompted.
6. Record the verified URLs, date, deployment ID and `rate_limit` mode in
   `docs/verification-v3.2.md`, then and only then treat Vercel as the primary
   host. Keep the Streamlit fallback until that record exists.

## Current blockers and unverified items

- **No hosted Vercel deployment exists yet.** The configuration was validated
  locally (JSON structure, local build, local production server, local browser
  test with a local FastAPI service, simulated `/api` prefix handling). Vercel
  build/runtime behaviour — Python package install inside the service root,
  function bundle size, service binding, CDN headers, Fluid compute cold start —
  is **not yet observed**.
- **Estimated, not measured, bundle sizes**: slim Python install ~220 MB against
  the 500 MB standard limit. If Vercel reports a larger bundle or install problem,
  the fix is a slimmer dependency set, not dropping the model.
- **Rate limiting is per instance by default.** Across scaled instances this is
  weaker than a global limit; configure Upstash only with owner approval.
- **Android and the extension are not yet pointed at a real URL**, because no URL
  exists. Both already accept an HTTPS endpoint without code changes.
- **Server image endpoints are unavailable on Vercel by design**; the browser
  handles OCR/QR instead. Android image sharing with hosted analysis would need
  a device-side decoder or a compatible runtime, which is not implemented.
- Android notification-listener behaviour still needs a physical-device check;
  the emulator verified share/PROCESS_TEXT reception only.
