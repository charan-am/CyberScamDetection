# Architecture

## Smart Protection (4.0)

```mermaid
flowchart LR
  Web[Next.js] -->|JSON allowlist| API[FastAPI on Vercel]
  Web --> OCR[Browser OCR and QR]
  API -->|English SMS| ML[Original classifier]
  API --> Rules[Python rules and curated guidance]
  Extension --> Local[JS rules and curated guidance]
  Android --> Device[LocalRules and opt-in notification listener]
  Extension -->|review and consent| API
  Android -->|manual submission only| API
```

The versioned `shared/protection-rules.v1.json` contract and synthetic fixtures
connect Python indicators/URLs, the MV3 analyzer and Android LocalRules. They
are independent implementations, not a shared ML model. Canonical aliases
normalize legacy finding IDs; Python also emits service-specific details.

The Chrome action loads the manual popup. A module worker manages menus,
dynamic registrations and session state. An isolated top-frame guard verifies
its origin and approval with the worker before installing handlers. Ask CG
loads separately and retrieves curated entries locally. On Android a system-bound
listener filters packages, previews and duplicates before warning. Pending
intents carry rule IDs; the exported share activity never receives notification text.
See [runtime evidence](V4.md).

## Layers

```
┌──────────────────────────────────────────────────────────────┐
│ Presentation   app/streamlit_app.py   android/app/...        │
│  Streamlit eight-section UI; Android client; no training     │
└───────────────────────────┬──────────────────────────────────┘
                            │ Analysis / JSON
┌───────────────────────────▼──────────────────────────────────┐
│ Transport      src/scamdetector/api.py (FastAPI)             │
│  /health · /ready · /v1/limitations · /v1/analyze            │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│ Shared service  src/scamdetector/service.py                  │
│  validate → route → predict → explain → guidance             │
├──────────────────────────────────────────────────────────────┤
│ Domain              src/scamdetector/                        │
│  config · data · features · train · evaluate · predict       │
│  explain · present · awareness · language · guidance         │
│  textmatch                                                   │
└───────────────────────────┬──────────────────────────────────┘
                            │ joblib artifact + checksum, reports/
┌───────────────────────────▼──────────────────────────────────┐
│ Artifacts           models/, reports/, data/processed/       │
└──────────────────────────────────────────────────────────────┘
```

Rules enforced by the code layout and tests:

- `train.py` never imports Streamlit; `app/` never trains.
- Prediction requires a checksum match and a compatible scikit-learn version.
- `service.py` is the only place that assembles prediction, explanation, rule
  signals and guidance. The Streamlit app and FastAPI endpoint both call it, so
  the website and Android app return the same analysis for the same message.
- `present.py` contains every user-facing sentence and imports no Streamlit, so wording
  can be unit tested. `api.py` is the only module that imports FastAPI.
- Awareness content is data (`content/*.json`), validated on load, not code.
- `language.py` decides whether a message can be scored at all, so the app never sends
  text the model was not trained on through the classifier.
- `guidance.py` selects awareness topics from message characteristics and knows nothing
  about model scores, keeping the three layers independent.
- Android has local rules, no model, API key or SMS-inbox permission, and a
  consent-gated `/v3` HTTP client for manual checks.

## Module responsibilities

| Module | Responsibility |
|---|---|
| `config.py` | Paths, seed, split ratios, TF-IDF and model hyper-parameters, threshold search bounds, message limits, curated term lists |
| `data.py` | Parse the raw UCI file, normalise and dedupe, resolve conflicting labels, stratified splitting, leakage verification, CSV persistence |
| `features.py` | Sensitive-token masking, text normalisation, TF-IDF vectoriser construction |
| `train.py` | Pipeline construction, config fingerprint, cross-validated search, validation threshold selection, final refit, artifact and report writing |
| `evaluate.py` | Binary metrics, spam scores, majority and keyword baselines, report writers, metrics loader |
| `predict.py` | Checksum verification, artifact loading and caching, input validation, inference, non-English heuristic |
| `service.py` | Shared validate → route → predict → explain → guidance pipeline used by Streamlit and the API |
| `api.py` | FastAPI transport: request schema, body limit, rate limit, security headers, JSON serialisation, error mapping |
| `explain.py` | Exact linear-model term contributions and rule-based message signals |
| `textmatch.py` | Whole-word and phrase matching so rule cues are not found inside unrelated words |
| `language.py` | Script detection over Unicode ranges; decides whether the English model applies |
| `guidance.py` | Maps rule signals and wording cues to awareness-category ids, ordered by priority |
| `present.py` | Plain-language labels, gauge rescaling, honest score captions, table rows, disclaimer and privacy text |
| `awareness.py` | Schema validation and loading of bilingual content and reporting channels |

## Training flow

1. `scripts/get_data.py` downloads the UCI archive, verifies the SHA-256 and row count,
   and keeps `data/raw/SMSSpamCollection`.
2. `scripts/prepare_data.py` parses the file, removes exact duplicates (reported in
   `reports/conflict_report.json`), splits 80/10/10 with stratification and seed 42,
   asserts zero leakage, writes CSVs and `reports/split_summary.json`.
3. `scripts/train_model.py` runs a 5-fold cross-validated search over `C` and n-gram
   range, picks the threshold that maximises F2 on validation, refits on train +
   validation, scores the test split exactly once, and writes:
   - `models/scam_clf.joblib` and its `.sha256` checksum;
   - `reports/metrics.json`, `reports/baseline_comparison.csv`,
     `reports/confusion_matrix.csv`.
4. `scripts/verify_artifact.py` recomputes the checksum and checks the dataset hash.

## Inference flow

```
text ──► service.analyze_message ──► validate_message ──► detect_language
                                                          │
              ┌───────────────────────────────────────────┴──────────────┐
         "en" │                                                          │ "kn" / "mixed" /
              ▼                                                          │ "other" / "unknown"
  normalise + mask ──► TF-IDF ──► LogisticRegression                     ▼
              │                                              not scored: the interface explains
   raw spam score ──► compare with threshold 0.27            the writing system and shows
              │                                              language-independent rule signals
  PredictionResult(label, raw_score, threshold, contributions)
              │
  Analysis(status, script, prediction, signals, categories, limitations)
              │
  Streamlit: cards + gauge + explanations + guidance
  FastAPI:   JSON for the Android Share & Analyze client
```

The 0–10 gauge is a display-only linear rescaling (`gauge_score`), with the real
threshold drawn as a marker. It is never described as a probability or a risk band.
The API returns the same gauge values so the Android app cannot drift from the
website's presentation rules.

The application code does not intentionally persist the submitted message: it is held in
memory for the session, masked before vectorising, and never written to disk or logged.
Where the app runs still matters — on Streamlit Community Cloud the text travels to
Streamlit's servers to render the result, which `present.hosted_privacy_note()` states.

## Failure handling

| Failure | Behaviour |
|---|---|
| Empty or whitespace message | `MessageValidationError`, shown as a warning |
| Message over 5,000 characters | `MessageValidationError` |
| Artifact missing | `ArtifactError` with the training command to run |
| Checksum mismatch | `ArtifactError`; the file is not deserialised |
| scikit-learn major/minor mismatch | `ArtifactError` asking for retraining |
| Missing or invalid content file | `ContentError`, shown on the page instead of crashing |
| Missing metrics file | Model Performance page explains how to generate it |
| API body over 32 KiB | HTTP 413 before analysis |
| API schema error or text over 5,000 chars | HTTP 422 |
| API empty text | HTTP 400 with a safe detail message |
| API rate limit exceeded | HTTP 429 with `Retry-After` |
| Artifact unavailable in API | HTTP 503; `/ready` reports not ready |
| Android backend unreachable or timeout | One retry, then a friendly error; no stale result |
| Android message edited during a request | Response discarded; previous result already cleared |

## Reproducibility

- Fixed seed 42 for splitting and model training.
- Pinned dependencies in `requirements.txt` and `requirements-dev.txt`.
- `.gitattributes` keeps the raw corpus bytes LF on Windows checkouts, preserving the
  recorded dataset SHA-256.
- Artifact metadata stores dataset hash, config hash, scikit-learn version and timestamp.
- Re-running preparation produced byte-identical CSVs during development.
- Tests include a metric-regression floor (F1 ≥ 0.9194) so a silently degraded model
  fails the suite.
