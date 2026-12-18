# Deployment readiness — V3.2 on Vercel, Streamlit fallback

Date: 2026-12-12 (V3.0 notes); updated 2026-12-15 for V3.2

**V3.2 hosting decision: Vercel only.** The primary `CG Smart Shield` V3.2 site is
the Next.js frontend in `web/` with the FastAPI engine in `api/`, deployed as two
Vercel Services in one project from the root `vercel.json`. See
`docs/vercel-deployment.md` for the architecture, environment variables, commands,
verification checklist and current blockers (no hosted Vercel deployment exists yet).

The Streamlit app documented below is **retained as the live V3.0 fallback** until a
hosted Vercel deployment is verified and approved. The old independent Docker backend
deployment is no longer a target; treat any references to it below as historical
V3.0/V3.1 notes.

Original V3.0 targets (fallback only):

- Streamlit Community Cloud, Python 3.12 or 3.14, single entry point
  `app/streamlit_app.py`.

No paid APIs, no external inference service, no credentials are required by the
code. No hosting account or credential is assumed in these instructions.

## Application facts the platform depends on

| Requirement | Status in this repository |
|---|---|
| Entry point | `app/streamlit_app.py` |
| Python | Local tests and CI run on `3.12` (`.python-version` pins 3.12.16). The existing Cloud app is configured for Python `3.14` in the dashboard, so the code and all 41 pins are verified on both 3.12 and 3.14 |
| Dependencies | `requirements.txt`, 41 pinned runtime packages including `streamlit==1.67.0` |
| System packages | `packages.txt` installs `tesseract-ocr` and `tesseract-ocr-eng`. It contains package names only: the Cloud builder feeds the file to `apt-get`, so comments are kept out and no GUI libraries are listed (the `opencv-python-headless` wheel does not need `libglib`) |
| Model artifact | `models/scam_clf.joblib` (194 KB) committed with `models/scam_clf.joblib.sha256` |
| Content | `content/*.json` committed |
| Metrics | `reports/metrics.json` committed; Model Performance page reads it |
| Paths | Resolved from `config.PROJECT_ROOT` via `__file__`, not from the shell's directory |
| Case sensitivity | All imports, module names and content paths are lowercase and match their files |
| `src/` imports | `app/streamlit_app.py` inserts `<repo>/src` into `sys.path`, so no `pip install -e .` is needed at runtime |
| Secrets | None required. Optional reputation provider key and Android backend URL only if you opt in |
| Telemetry | `.streamlit/config.toml` sets `gatherUsageStats = false` |
| Theme | `.streamlit/config.toml` applies the dark theme on any host |

## Deploy steps (already performed by the owner)

The repository is public at `https://github.com/charan-am/CyberScamDetection` and the app
is live at `https://charan-cyber-scam-detection.streamlit.app/` (V3.0.0 rebuilt from
`master` and browser-verified on 2026-12-12). The steps below document how it was
deployed and how to redeploy:

1. Sign in to Streamlit Community Cloud and choose **New app**.
2. Repository: `charan-am/CyberScamDetection`; branch: `master`.
3. Main file path: `app/streamlit_app.py`.
4. Advanced settings: Python version **3.12** for a new app. The existing
   `charan-cyber-scam-detection` app was created with **3.14**; Streamlit Cloud
   does not allow changing that in place, so the release is verified on both.
5. Deploy. No secrets need to be added.

Resource note: the model is 194 KB, so the default Community Cloud memory is ample. The
first page load reads and checksums the artifact, which takes well under a second on a
warm process.

## Rebuild and reboot

A push to `master` normally triggers a rebuild on its own. Check the result with:

```cmd
curl -s -o NUL -w "%{http_code}" https://charan-cyber-scam-detection.streamlit.app/_stcore/health
```

`200` means the container is up. If the app still shows "Error running app" or keeps
an older build:

1. Open `https://share.streamlit.io` and sign in as `charan-am`.
2. Open the workspace app `charan-cyber-scam-detection`.
3. Use the ⋮ menu → **Reboot**, or **Manage app → Reboot**.
4. Read the build log in **Manage app**; a failing apt line is the usual cause.

Never delete and recreate the app to change Python or environment settings: the public
URL changes. `packages.txt` must list one apt package per line with no comment lines,
because the Cloud builder passes the file to `apt-get`.

## Post-deploy checks (V3.1)

| Check | Expected |
|---|---|
| App loads | Five sections: Home, Scan, Protection, Learn, About |
| Legacy links | `?page=assistant`, `?page=academy`, `?page=incident`, `?page=analytics`, `?page=mobile`, `?page=extension` all resolve to a section |
| Scan | Six modes: SMS, WhatsApp, Email, URL, Screenshot, QR; result starts with the outcome |
| Example SMS | "Likely spam", model detail inside an expander, rule indicators separately labelled |
| WhatsApp / email | Rules shown, no model score, not-validated note visible |
| URL | Host and registered domain only, findings list, "reputation not checked" note |
| Ham message | "No spam pattern detected" plus the safety caveat |
| Kannada message | Keyword-hint label and a warning that no multilingual model is claimed |
| Protection | Five tabs: Android app, Browser extension, Privacy, Install & usage, Family & accessibility |
| Learn | Five tabs: assistant, Academy, awareness, advisories, incident response |
| About | Five tabs: overview, attribution, performance, architecture, limitations |
| Performance | F1 0.9394, precision 0.8986, recall 0.9841 from the committed metrics file |
| Credit | "Developed by Charan A M" at the bottom and in the footer |
| Mobile | 360 px has no horizontal overflow; all cards stay inside the viewport |

## Hosted privacy wording

The About page states the following, and it should stay in sync with
`present.hosted_privacy_note()`:

> When this app runs on Streamlit Community Cloud, the message you submit is sent to
> Streamlit's servers so that the app can render a result. The application code does not
> write messages to disk and does not send message content to an external AI inference
> API. Streamlit's own infrastructure logging, retention and access controls are outside
> this project's code and have not been independently verified here. If that matters for
> your situation, run the app locally instead.

Do not replace this with "runs entirely on your machine" or a blanket "no data is ever
stored" claim: the first is false on Cloud, and the second would be a guarantee about
infrastructure this project does not control.

## Optional assistant external AI

The default deployment has no external AI provider. The website Sentry widget sends
its question to the same `/v3/assistant` endpoint and can also show an external-AI
consent checkbox only when the server reports `external_ai_configured: true`. The
server must set `AI_ENABLED=true`, `AI_PROVIDER` (`openai`, `anthropic` or `gemini`),
`AI_API_KEY` and `AI_MODEL`; optional bounds are `AI_TIMEOUT_SECONDS` (default 8) and
`AI_MAX_TOKENS` (default 320). Even then, external AI is used only for an unmatched,
non-sensitive question with `external_ai_consent: true` and no injection markers, and
any failure falls back to local curated guidance. Never commit keys to `.env.example`
or the repository; set them only in the hosting provider's environment settings.

## Known platform limitations

- Community Cloud apps sleep after inactivity; the first request after sleep is slower.
- The hosting provider's Python version is 3.12 or 3.14 with an arbitrary patch
  release. The pinned scikit-learn 1.9.1 artifact refuses to load if the installed
  major/minor version differs; rebuild the artifact with
  `python scripts\train_model.py` if Cloud ever installs a different scikit-learn
  minor version.
- Kannada content is still `reviewed: false`; hosting does not change that.
- OCR/QR on a host depend on optional local tools. Locally they were verified with
  Tesseract 5.4.0 (English `eng` only) and OpenCV 5.1.0; a hosted deployment has
  not been verified. When the tools are absent the app reports
  `unavailable`/`manual_required` and never fakes text or payloads.
- The reputation adapter stays `not_checked` unless both a provider and a key are
  configured, and the user consents in the UI.

## FastAPI backend for Android

The Android app needs a publicly reachable HTTPS origin. Streamlit Community
Cloud does **not** serve this API; deploy the backend separately.

Build and run locally:

```powershell
docker build -f backend/Dockerfile -t cyberscamdetection-api .
docker run --rm -p 8000:8000 cyberscamdetection-api
```

Or without Docker:

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
```

The one-click launcher starts this service together with the app:

```cmd
run_v3.bat --with-api
```

### Local runtime evidence (2026-12-12)

The API was started under uvicorn on this machine and exercised with real HTTP
requests (`verification/test_api_runtime.py`):

| Check | Result |
|---|---|
| `GET /health`, `GET /ready` | 200; version 3.0.0; checksummed model loaded |
| `POST /v3/scan` (SMS) | complete; model layer applies only to SMS |
| `POST /v3/scan` (e-mail) | rules only; no SMS score |
| `POST /v3/url` | structural analysis; a listening sink confirmed the URL was never fetched |
| `POST /v3/ocr` | genuine Tesseract extraction (`eng`), engine `tesseract` |
| `POST /v3/qr` | genuine OpenCV decode; UPI fields parsed; decoded URL never opened |
| Invalid/no-code images | handled with an explicit state or a clean 400, no crash |
| Oversized text / extra fields | 422 |
| Upload over 8 MB | 413 |
| Rate limit | 429 with `Retry-After` (verified with a 3-request test window) |
| Access log | submitted sentinel text did not appear |
| TLS | uvicorn served HTTPS with a local self-signed certificate |
| Dockerfile | statically checked (Tesseract packages, OCR/QR deps, non-root user, health check) |

Docker is not installed on this machine, so `docker build` and a container run
were **not** performed. The static checks do not replace a real image build.

### Recommended host (not created, no account used)

**Render — Free web service (Docker).** It builds `backend/Dockerfile`, gives a
free HTTPS `onrender.com` hostname, supports a `/ready` health check, and needs
no database or paid add-on. Its free instance has 512 MB RAM and sleeps after
inactivity, so the first request after sleep is slow and OCR/QR burst usage may
be tight. If the image is rejected for memory, **Hugging Face Spaces (Docker,
CPU basic)** is the fallback; it also terminates TLS and is free for public
demos. Both are recommendations only — nothing was deployed in this cycle.

Steps for either host: build context = repository root, Dockerfile =
`backend/Dockerfile`, container port `8000`, health path `/ready`, public HTTPS
only. Then run the post-deploy checks below.

Generic deployment procedure (replace the provider-specific UI steps with your
host's instructions):

1. After approval, push the branch and merge it to the branch the host builds.
2. Create a web service with build context = repository root and Dockerfile =
   `backend/Dockerfile`.
3. Container port: `8000`. Health-check path: `/ready`.
4. Expose HTTPS only. The container listens on plain HTTP internally; the host's
   TLS-terminating proxy must be the public endpoint.
5. Optional environment variables:
   - `SCAMDETECTOR_RATE_LIMIT` (default `30`)
   - `SCAMDETECTOR_RATE_WINDOW_SECONDS` (default `60`)
   - `SCAMDETECTOR_REPUTATION_PROVIDER` and `SCAMDETECTOR_REPUTATION_API_KEY`
     only if you deliberately enable consent-based reputation lookups
6. Verify from a machine outside the host:
   - `curl https://YOUR-HOST/health`
   - `curl https://YOUR-HOST/ready`
   - a `POST /v1/analyze` request using the schema in `docs/api.md`
   - a `POST /v3/scan` request, and `GET /v3/model`
7. Set the `https://...` base URL in the Android app. Never use a public
   `http://` URL; the app rejects cleartext for non-local hosts.

There is no database, persistent disk, GPU, secret or paid API dependency. The
app container is stateless apart from the in-process rate-limit counters.

### Backend security posture

- Only bounded text, URL and image inputs are accepted; extra fields are
  rejected and images are size/pixel limited.
- Body capped at 32 KiB, text at 5,000 characters.
- `/v1` remains SMS-only; `/v3` adds channel-aware text, structural URL, OCR, QR,
  assistant, academy, incident, advisory and model-metadata endpoints.
- Rate limit is in-process and per direct peer; use the hosting proxy's limit as
  the primary abuse control.
- No CORS middleware, no content logging, no persistence, generic 500 errors.
- HSTS and no-store headers are sent. TLS certificate verification in the
  Android client uses the platform trust store and is not disabled.
- The model checksum is verified before joblib deserialisation.

## FastAPI HTTPS hosting options (investigated, not purchased)

No account was created and no payment method was used. Pricing and free-tier
terms change frequently, so treat the notes below as a shortlist to verify at
signup, not as a quote.

| Option | Availability / cost shape | TLS | Privacy and operational notes |
|---|---|---|---|
| Oracle Cloud Always Free VM | Free-tier VM/ARM capacity, subject to region capacity and idle-reclaim rules | Terminate TLS with Caddy or nginx and a Let's Encrypt certificate | You control the host and can keep access logs off, but you also own patching, firewall and uptime. Oracle's platform telemetry still applies. |
| Google Cloud Run | Pay-per-use with a monthly free allowance; needs a billing account even when the bill is zero | Managed HTTPS on the service URL or a mapped domain | Scales to zero; Cloud Logging is on by default, so disable request logging or keep the app's no-content logging guarantee explicit. |
| Render | Free web-service tier with cold starts; paid instance for always-on | Managed TLS | Simple Docker deploy; platform access logs are outside this repository's control. Free instances sleep. |
| Fly.io | Usage-based small machines; no permanent free guarantee | Managed certificates | Global regions; logs are platform-managed. Requires a card and a billing relationship. |
| Railway | Usage/trial-based; paid plan for predictable uptime | Managed TLS | Docker deploy; platform logs and metrics apply. |

Common requirements for any choice: run `backend/Dockerfile`, expose `/health`
and `/ready`, put HTTPS in front (never cleartext), keep the in-process rate
limit plus a proxy limit, do not enable CORS, do not turn on request-body
logging, and set the Android/extension endpoint to the final HTTPS URL. The
extension will ask for that exact origin only when the user opts into hosted
analysis. The Android client accepts only a configured URL and uses the platform
trust store; TLS verification is never disabled.



### What was not done

No hosting account or credential was available, so no public backend was
deployed during this cycle. The Streamlit deployment and its URL were verified
independently; the API deployment steps above remain a manual action.

The Android app was nevertheless exercised on an API 30 emulator against the
real FastAPI service on `http://10.0.2.2:8011`: consent-ticked text analysis
returned `POST /v3/scan 200 OK` and an unticked consent box produced no request.
That proves the client-server path over the emulator loopback, not a public
HTTPS deployment.

## One-click local launcher

`run_v3.bat` starts the Streamlit app, skips ports already in use, waits for the
real health endpoint and opens the browser. It never enumerates or stops
processes it did not start.

```cmd
run_v3.bat                    :: app only
run_v3.bat --with-api         :: app plus the FastAPI service
run_v3.bat --no-browser       :: do not open a browser
run_v3.bat --port 8510        :: prefer a specific Streamlit port
run_v3.bat --api-port 8010    :: prefer a specific API port
```

It uses `.venv\Scripts\python.exe` when present, then `py -3.12`, then `python`,
and prints the exact setup commands if Streamlit/FastAPI is missing. Logs go to
`%TEMP%\cyberguardian-v3\`. With no `--port`/`--api-port`, the next free port is
chosen automatically (for example, API port 8000 is in use locally, so it picks
8001). An explicitly requested port that is busy stops with a clear error
instead of silently using another. The launcher was tested with a dummy
listener on
8501 and an unrelated server on 8502: it skipped both, started on 8503, waited
for `/health` and `/ready`, then stopped only its own children on Ctrl+C. The
existing launch command (`python -m streamlit run app\streamlit_app.py`) still
works unchanged.
