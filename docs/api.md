# HTTP API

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
{"status": "ok", "version": "0.1.1"}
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
  "version": "0.1.1"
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

## Consistency test

`tests/integration/test_api.py` compares the API response with a direct call to
`service.analyze_message` for the same message: label, flagged state, raw
score, threshold, gauge conversion, rule codes and guidance categories. The
Android client is a thin HTTP caller of this endpoint.

## Limits of the built-in protection

- Rate limiting is per process and keyed by the direct peer address. Do not
  trust client-supplied `X-Forwarded-For` unless a trusted proxy strips it.
- A reverse proxy should enforce its own request-size and rate limits.
- The service intentionally has no CORS middleware; native clients do not need
  it. Add explicit origins only if a browser client is introduced.
- Use HTTPS. The container itself serves HTTP on a private network behind a
  TLS-terminating proxy.
