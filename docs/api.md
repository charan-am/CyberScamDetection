# HTTP API

V4: `GET https://cg-shield.vercel.app/api/health`. The site uses `/pyapi`
for its restricted JSON bridge. `POST /api/v3/scan` with
`{"kind":"sms","text":"Please share your OTP now"}` returns separate model
and rule evidence. `POST /api/v3/assistant` takes `{"question":"How do I report fraud?"}`.
Do not send real credentials. The Next bridge limits JSON to 32 KiB, has a
20-second upstream timeout, refuses redirects and returns 413, 415 or 422
for oversized, wrong media type or invalid input. On 429 respect Retry-After.
Browser OCR and QR stay client-side in production.

The FastAPI service in `src/scamdetector/api.py` is a transport wrapper around
`scamdetector.service.analyze_message`. The Streamlit app calls the same service
directly, so both interfaces use identical validation, routing, prediction,
explanation and guidance code.

## Run

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
```

Interactive schema: `http://127.0.0.1:8000/docs`.

## Endpoints

### `GET /health`

Liveness only. Does not load the model.

```json
{"status": "ok", "version": "3.0.0"}
```

### `GET /ready`

Returns HTTP 200 only after the checksummed model has loaded.

```json
{"status": "ready", "model_loaded": true}
```

Failure returns HTTP 503 with `model_loaded: false` and an error type.

### `GET /v1/limitations`

Returns the model limitations, disclaimer, privacy statement and application
version. Useful for an app's About screen.

### `POST /v1/analyze`

Request:

```json
{"text": "Congratulations! You won a free prize. Claim at http://example.invalid"}
```

The only accepted field is `text` (string, 1-5,000 characters after trimming).
Extra fields are rejected.

Success response (abbreviated):

```json
{
  "status": "scored",
  "scored": true,
  "script": "en",
  "reason": null,
  "non_english_warning": false,
  "insufficient_vocabulary": false,
  "model": {
    "label": "spam",
    "flagged": true,
    "raw_score": 0.97,
    "threshold": 0.27,
    "message_length": 68,
    "gauge_score": 9.7,
    "gauge_threshold": 2.7,
    "top_positive": [{"term": "claim", "weight": 1.92}],
    "top_negative": [{"term": "the", "weight": -0.13}]
  },
  "signals": [
    {"code": "url", "label": "Contains a web link", "detail": "1 link(s) found; check the domain before opening."},
    {"code": "prize", "label": "Mentions a prize or lottery", "detail": "Terms: prize."}
  ],
  "guidance": {
    "specific_topic_matched": true,
    "neutral_advice": null,
    "categories": [
      {
        "id": "lottery",
        "title": "Lottery and prize scams",
        "summary": "...",
        "example": "...",
        "warning_signs": ["..."],
        "prevention": ["..."],
        "checklist": ["..."]
      }
    ]
  },
  "limitations": ["..."],
  "disclaimer": "...",
  "privacy": "...",
  "version": "3.0.0"
}
```

`status` is `scored` or `not_scored`. For `not_scored`, `model` is `null`,
`script` is one of `kn`, `mixed`, `other`, `unknown`, and `reason` explains that
the English classifier was not applied. `signals` and `guidance` remain
available.

The submitted message is not included in the response and is not logged or
persisted by the service.

### Errors

| Status | Meaning |
|---|---|
| `400` | Empty or whitespace-only message; detail is safe to display |
| `413` | Body over 32 KiB |
| `422` | Wrong schema, extra field, non-string text or text over 5,000 chars |
| `429` | In-process rate limit exceeded; `Retry-After` header present |
| `500` | Unexpected analysis failure; generic detail, no stack trace |
| `503` | Model artifact unavailable or failed verification |

## V3 endpoints

All V3 endpoints share the rate limiter, upload limits and security headers described
below. Request models forbid extra fields. Responses never include a universal fraud
probability.

### `POST /v3/scan`

Channel-aware text analysis.

```json
{"kind": "sms", "text": "...", "consent_reputation": false}
```

`kind` is one of `sms`, `whatsapp`, `email` or `url`. Only `sms` may return a model
result (`model_applicability: "sms_model_applies"`). WhatsApp and e-mail return
`model: null` and `model_applicability: "not_validated"`; URL text is analysed
structurally. Raw text is not echoed.

Key response fields: `status`, `source_label`, `model`, `model_note`, `indicators`,
`signals`, `urls`, `reputation`, `uncertainty`, `safety_actions`, `awareness_links`,
`limitations`, `note`, `official_resources`.

### `POST /v3/url`

```json
{"url": "https://example.com/login", "consent_reputation": false}
```

Structural analysis only. The URL is parsed, never fetched. The response includes
`host`, `registered_domain`, `findings`, `is_shortened`, `has_credentials` and a
`reputation` entry. Without explicit consent/configuration the reputation status is
`not_checked` and the note says "Structural analysis only — reputation not checked".

### `POST /v3/ocr`

`multipart/form-data` with `file` (image) and optional `assume_sms=false`. The image is
validated, optionally OCR'd locally and analysed. OCR text is returned so the user can
correct it. When OCR is unavailable the status is `unavailable` or `manual_required`
with a paste-it-yourself fallback. Verified on 2026-12-12 with Tesseract 5.4.0
(`eng` only) and a real screenshot upload.

### `POST /v3/qr`

`multipart/form-data` with `file` (image) and optional `consent_reputation=false`.
Returns the decoded payload as inert data and, for UPI, the parsed fields plus warnings.
It never opens the payload, never initiates a payment and never certifies the payee.
Verified on 2026-12-12 with OpenCV 5.1.0 on real URL, text and UPI QR images.

### `POST /v3/assistant`

```json
{"question": "Someone asked for my OTP", "session_id": "optional-opaque-id"}
```

`question` is optional only when `reset` is `true`; otherwise a non-empty string
up to 1,000 characters is required. Optional fields are `session_id` (8-64 safe
characters for bounded in-memory follow-up context), `reset` (clear that session's
routing context) and `external_ai_consent` (default `false`). Unknown fields are
rejected. The session stores only routing state (last topic/intent, language,
turn count), never raw question text, URLs, OTPs or credentials, and is isolated
per `session_id`.

Returns `answer`, `steps`, `sources`, `matched_topic`, `match_quality`, `note`,
`injection_detected`, `external_ai_used`, `external_ai_configured`,
`knowledge_version`, `language`, `session_id`, `actions`, `quick_replies` and
`context`. Replies cover greetings, appreciation, follow-ups (for example
"Explain simply", "Give an example", "What should I do?", language requests) and
curated cyber-safety topics with official reporting links. Kannada and Hindi
drafts are machine-drafted and marked unreviewed; the English SMS model is not
extended to other languages.

External AI is disabled by default. It is called only when the server sets
`AI_ENABLED=true`, `AI_PROVIDER` (`openai`, `anthropic` or `gemini`),
`AI_API_KEY` and `AI_MODEL`, the request sets `external_ai_consent: true`, the
local knowledge base did not match, and the question is non-sensitive with no
detected injection. Failures fall back to local guidance. Secrets are read from
the server environment only; no provider is configured in the default deployment.

### `GET /v3/academy/lessons?mode=Beginner|Senior`

Returns lessons, quizzes and exercises. Mode is validated; unknown modes return 400.

### `POST /v3/academy/grade`

```json
{"lesson_id": "phishing-basics", "answers": {"q1": 1}}
```

Returns score, percent, pass state and per-question explanations.

### `POST /v3/incident/checklist`

```json
{"incident_type": "upi_fraud", "money_lost": true}
```

Returns urgency, immediate flag, steps, official resources, disclaimer and a locally
generated sanitised checklist text. It makes no recovery guarantee.

### `GET /v3/advisories`

Returns curated advisories with source name/URL, snapshot date, last-checked date and
freshness (`current`, `aging`, `stale`, `unavailable`, `unknown`). Unreachable sources
are never labelled as current.

### `GET /v3/model`

Returns the application version, validated channels (`["sms"]`), not-validated
channels, artifact checksum/threshold metadata and limitations.

### V3 errors

| Status | Meaning |
|---|---|
| `400` | Invalid URL/incident/mode or an input the engine rejects |
| `413` | Upload over the image limit |
| `422` | Schema violation, unknown channel, empty field or over-length value |
| `429` | Rate limit exceeded; `Retry-After` present |
| `500` | Generic analysis failure; no content echoed |
| `503` | The SMS model is unavailable for a request that requires it |

## Consistency test

`tests/integration/test_api.py` compares the API response with a direct call to
`service.analyze_message` for the same message: label, flagged state, raw
score, threshold, gauge conversion, rule codes and guidance categories.
`tests/integration/test_api_v3.py` exercises the V3 endpoints, schema rejection,
rate limiting, upload validation and the absence of raw-content echo. The
Android client is a thin HTTP caller of `/v3/scan`, `/v3/url`, `/v3/ocr` and
`/v3/qr`; `/v1/analyze` remains available for SMS-only clients.

## Limits of the built-in protection

- Rate limiting is per process and keyed by the direct peer address. Do not
  trust client-supplied `X-Forwarded-For` unless a trusted proxy strips it.
- A reverse proxy should enforce its own request-size and rate limits.
- The service intentionally has no CORS middleware; native clients do not need
  it. Add explicit origins only if a browser client is introduced.
- Use HTTPS. The container itself serves HTTP on a private network behind a
  TLS-terminating proxy.
