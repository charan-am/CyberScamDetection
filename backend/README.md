# FastAPI backend

The backend wraps the same `scamdetector.service.analyze_message` function used
by the Streamlit website. It performs no training and loads the checksummed
artifact at `models/scam_clf.joblib`.

## Local run

From the repository root, with the project virtual environment active:

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
```

Check it:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/ready
Invoke-RestMethod http://127.0.0.1:8000/v1/analyze `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"text":"Congratulations, you won a free prize. Claim now at http://example.invalid"}'
```

Interactive documentation is available at `http://127.0.0.1:8000/docs`.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Process liveness, no model required |
| `GET` | `/ready` | Returns 200 only when the checksummed model loaded |
| `GET` | `/v1/limitations` | Model limits, disclaimer and privacy text |
| `POST` | `/v1/analyze` | Analysis for the website/Android shared service |
| `GET` | `/openapi.json` | OpenAPI schema |

`POST /v1/analyze` accepts exactly one field:

```json
{"text": "Your SMS text, at most 5000 characters"}
```

It returns the model label and raw score, the exact linear explanation, rule
indicators, curated awareness categories, limitations and privacy text. The
submitted message is never echoed in the response.

## Security controls in this service

- request body capped at 32 KiB and `text` capped at 5,000 characters;
- one required JSON field, extra fields rejected;
- in-process sliding-window rate limit, 30 requests/minute per direct peer by
  default (`SCAMDETECTOR_RATE_LIMIT`, `SCAMDETECTOR_RATE_WINDOW_SECONDS`);
- no CORS middleware, because native clients do not need it;
- no message logging or persistence;
- generic 500 responses, no stack traces;
- `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, HSTS;
- the checksum is verified before the joblib artifact is unpickled;
- no credentials or secrets are read or stored by the application.

The in-process limiter is not a substitute for a reverse-proxy limit. Configure
your hosting provider to enforce a request limit and a maximum body size as
well.

## Docker

```powershell
docker build -f backend/Dockerfile -t cyberscamdetection-api .
docker run --rm -p 8000:8000 cyberscamdetection-api
```

## HTTPS deployment outline

Any container host that supplies a TLS-terminating reverse proxy works. These
steps are generic because no hosting account or credential is assumed:

1. Push the branch to GitHub after approval.
2. Create a web service from the repository and point it at
   `backend/Dockerfile` with the repository root as build context.
3. Set the health check path to `/ready` and the container port to `8000`.
4. Expose only HTTPS publicly. Do not map a public plain-HTTP port.
5. Verify:
   `curl https://YOUR-HOST/ready` and an `/v1/analyze` request.
6. Put the HTTPS base URL into the Android app and test over mobile data.
7. If the provider does not terminate TLS, add a managed HTTPS proxy; do not
   disable certificate verification in the app.

The model is small and CPU-only; no GPU, database, environment secret or
persistent disk is required.
