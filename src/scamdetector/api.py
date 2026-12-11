"""HTTP API for the CyberScamDetection shared analysis service.

The Android client and any other non-Streamlit interface use this module. It is
a thin transport layer: validation, routing, prediction, rule indicators and
awareness guidance all live in :mod:`scamdetector.service`, so the website and
the app return the same analysis for the same message.

Security notes
--------------
* the request body is bounded before it reaches the model;
* the submitted message is never logged, echoed or written to disk;
* per-client rate limiting is applied in-process;
* the service does not enable browser CORS and does not open links;
* deploy behind HTTPS at a reverse proxy and enforce limits there as well.

Run locally::

    python -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

import os
import threading
import time
from collections import deque
from contextlib import asynccontextmanager
from typing import Any, Deque, Literal

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from . import __version__, config, present
from . import academy, advisories, assistant, engine, incident
from .images import MAX_IMAGE_BYTES
from .predict import ArtifactError, MessageValidationError, load_artifact
from .service import MODEL_LIMITATIONS, Analysis, analyze_message

__all__ = ["app", "create_app", "AnalyzeRequest", "analysis_payload"]

#: The API accepts at most this many bytes of request body. The message itself
#: is capped by :data:`scamdetector.config.MAX_MESSAGE_CHARS`; the extra room is
#: for JSON framing.
MAX_REQUEST_BYTES = 32 * 1024

#: Requests allowed per client in one window. Deliberately modest for a public
#: demo. A reverse proxy should apply its own limit as the first line of defence.
DEFAULT_RATE_LIMIT = 30
DEFAULT_RATE_WINDOW_SECONDS = 60.0

#: Do not keep an unbounded number of client keys in memory.
MAX_RATE_LIMIT_CLIENTS = 4096


class AnalyzeRequest(BaseModel):
    """The only accepted request body."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        max_length=config.MAX_MESSAGE_CHARS,
        description="SMS text to analyse. Never include a real OTP or PIN.",
    )


class V3ScanRequest(BaseModel):
    """Channel-aware scan request. Raw text is never echoed in the response."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["sms", "whatsapp", "email", "url"]
    text: str = Field(..., max_length=config.MAX_MESSAGE_CHARS)
    consent_reputation: bool = Field(
        default=False,
        description="Explicitly allow one external reputation request if a provider is configured.",
    )


class UrlRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str = Field(..., min_length=1, max_length=4096)
    consent_reputation: bool = Field(default=False)


class AssistantRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(..., min_length=1, max_length=1000)


class QuizRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lesson_id: str = Field(..., min_length=1, max_length=80)
    answers: dict[str, int] = Field(default_factory=dict)


class IncidentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_type: str = Field(..., min_length=1, max_length=40)
    money_lost: bool = False


class _RateLimiter:
    """Small in-process sliding-window limiter.

    This is not a distributed limiter. It protects a single process from casual
    abuse; production deployments should also limit at the reverse proxy.
    """

    def __init__(self, limit: int, window_seconds: float) -> None:
        self.limit = max(1, int(limit))
        self.window_seconds = max(1.0, float(window_seconds))
        self._hits: dict[str, Deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        cutoff = now - self.window_seconds
        with self._lock:
            hits = self._hits.get(key)
            if hits is None:
                if len(self._hits) >= MAX_RATE_LIMIT_CLIENTS:
                    # Evict the oldest key rather than grow without bound.
                    self._hits.pop(next(iter(self._hits)), None)
                hits = self._hits[key] = deque()
            while hits and hits[0] <= cutoff:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True

    def retry_after(self, key: str, now: float | None = None) -> int:
        now = time.monotonic() if now is None else now
        with self._lock:
            hits = self._hits.get(key)
            if not hits:
                return 1
            remaining = self.window_seconds - (now - hits[0])
            return max(1, int(remaining + 0.999))


def _client_key(request: Request) -> str:
    """Return the direct peer address.

    Forwarded headers are intentionally not trusted. Behind a reverse proxy,
    configure that proxy to do the rate limiting or to sanitise the peer
    address; trusting a client-supplied header would make the limiter trivial
    to bypass.
    """
    return request.client.host if request.client else "unknown"


def analysis_payload(result: Analysis) -> dict[str, Any]:
    """Serialise an :class:`Analysis` without echoing the submitted message."""
    prediction = result.prediction
    model: dict[str, Any] | None
    if prediction is None:
        model = None
    else:
        model = {
            "label": prediction.label,
            "flagged": prediction.flagged,
            "raw_score": prediction.raw_score,
            "threshold": prediction.threshold,
            "message_length": prediction.message_length,
            "gauge_score": present.gauge_score(prediction.raw_score),
            "gauge_threshold": present.gauge_threshold(prediction.threshold),
            "top_positive": [
                {"term": item.term, "weight": item.weight}
                for item in prediction.top_positive
            ],
            "top_negative": [
                {"term": item.term, "weight": item.weight}
                for item in prediction.top_negative
            ],
        }

    categories = [
        {
            "id": category.id,
            "title": category.title,
            "summary": category.summary,
            "example": category.example,
            "warning_signs": list(category.warning_signs),
            "prevention": list(category.prevention),
            "checklist": list(category.checklist),
        }
        for category in result.categories
    ]

    return {
        "status": result.status,
        "scored": result.scored,
        "script": result.script,
        "reason": result.reason,
        "non_english_warning": result.non_english_warning,
        "insufficient_vocabulary": result.insufficient_vocabulary,
        "model": model,
        "signals": [
            {"code": signal.code, "label": signal.label, "detail": signal.detail}
            for signal in result.signals
        ],
        "guidance": {
            "specific_topic_matched": bool(categories),
            "neutral_advice": (
                None
                if categories
                else (
                    "No specific awareness category matched this message. Never "
                    "share an OTP, PIN, CVV or password; verify links "
                    "independently; and report suspected fraud at "
                    "cybercrime.gov.in or by calling 1930."
                )
            ),
            "categories": categories,
        },
        "limitations": list(MODEL_LIMITATIONS),
        "disclaimer": present.disclaimer_text(),
        "privacy": present.privacy_note(),
        "version": __version__,
    }


def create_app(
    *,
    rate_limit: int | None = None,
    rate_window_seconds: float | None = None,
    preload_model: bool = True,
) -> FastAPI:
    """Create the ASGI application.

    The arguments exist for tests and deployments; production defaults are
    read from ``SCAMDETECTOR_RATE_LIMIT`` and
    ``SCAMDETECTOR_RATE_WINDOW_SECONDS`` when not supplied.
    """
    if rate_limit is None:
        rate_limit = int(os.environ.get("SCAMDETECTOR_RATE_LIMIT", DEFAULT_RATE_LIMIT))
    if rate_window_seconds is None:
        rate_window_seconds = float(
            os.environ.get(
                "SCAMDETECTOR_RATE_WINDOW_SECONDS", DEFAULT_RATE_WINDOW_SECONDS
            )
        )

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if preload_model:
            try:
                load_artifact()
                _app.state.model_ready = True
            except Exception as exc:  # keep /health available; /ready reports failure
                _app.state.model_error = type(exc).__name__
                _app.state.model_ready = False
        yield

    application = FastAPI(
        title="CyberScamDetection API",
        version=__version__,
        description=(
            "Shared analysis service for the CyberScamDetection website and "
            "Android app. Messages are processed in memory and are not stored."
        ),
        docs_url="/docs",
        redoc_url=None,
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    application.state.rate_limiter = _RateLimiter(rate_limit, rate_window_seconds)
    application.state.model_ready = False
    application.state.model_error: str | None = None

    @application.middleware("http")
    async def security_and_size(request: Request, call_next):
        is_upload = request.url.path in {"/v3/ocr", "/v3/qr"}
        max_bytes = MAX_IMAGE_BYTES + 64 * 1024 if is_upload else MAX_REQUEST_BYTES
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                declared = int(content_length)
            except ValueError:
                return JSONResponse(
                    {"detail": "Invalid Content-Length header."}, status_code=400
                )
            if declared > max_bytes:
                return JSONResponse(
                    {"detail": "Request body is too large."}, status_code=413
                )

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        return response

    def enforce_rate(request: Request) -> None:
        key = _client_key(request)
        limiter: _RateLimiter = application.state.rate_limiter
        if not limiter.allow(key):
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Wait a moment and try again.",
                headers={"Retry-After": str(limiter.retry_after(key))},
            )

    async def read_upload(file: UploadFile | None) -> bytes:
        if file is None:
            raise HTTPException(status_code=400, detail="Upload an image file.")
        data = await file.read(MAX_IMAGE_BYTES + 1)
        if len(data) > MAX_IMAGE_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"Image exceeds the {MAX_IMAGE_BYTES // (1024 * 1024)} MB limit.",
            )
        return data


    @application.get("/health", tags=["system"])
    def health() -> dict[str, Any]:
        """Liveness check; does not require the model."""
        return {"status": "ok", "version": __version__}

    @application.get("/ready", tags=["system"])
    def ready() -> JSONResponse:
        """Readiness check that reports whether the checksummed model loaded."""
        if not application.state.model_ready:
            return JSONResponse(
                {
                    "status": "not_ready",
                    "model_loaded": False,
                    "error": application.state.model_error or "not initialised",
                },
                status_code=503,
            )
        return JSONResponse({"status": "ready", "model_loaded": True})

    @application.get("/v1/limitations", tags=["analysis"])
    def limitations() -> dict[str, Any]:
        """Return the project-level model limitations and privacy statement."""
        return {
            "limitations": list(MODEL_LIMITATIONS),
            "disclaimer": present.disclaimer_text(),
            "privacy": present.privacy_note(),
            "version": __version__,
        }

    @application.post("/v1/analyze", tags=["analysis"])
    def analyze(payload: AnalyzeRequest, request: Request) -> dict[str, Any]:
        """Analyse one message with the same service the website uses."""
        enforce_rate(request)

        try:
            result = analyze_message(payload.text)
        except MessageValidationError as exc:
            # The message is not echoed back in the error.
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except ArtifactError:
            raise HTTPException(
                status_code=503,
                detail="The model is not available on this server.",
            ) from None
        except Exception:
            # Never leak a stack trace or message content to the client.
            raise HTTPException(
                status_code=500,
                detail="The message could not be analysed.",
            ) from None

        return analysis_payload(result)

    # ------------------------------------------------------------------
    # V3 channel-aware endpoints
    # ------------------------------------------------------------------

    @application.post("/v3/scan", tags=["v3"])
    def v3_scan(payload: V3ScanRequest, request: Request) -> dict[str, Any]:
        """Analyse SMS, WhatsApp, email text or a URL/URLs."""
        enforce_rate(request)
        try:
            result = engine.analyze_input(
                payload.kind,
                text=payload.text,
                consent_reputation=payload.consent_reputation,
            )
        except engine.InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except ArtifactError:
            raise HTTPException(
                status_code=503,
                detail="The SMS model is not available on this server.",
            ) from None
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="The input could not be analysed.",
            ) from None
        return engine.serialize_analysis(result)

    @application.post("/v3/url", tags=["v3"])
    def v3_url(payload: UrlRequest, request: Request) -> dict[str, Any]:
        """Structural URL analysis only. Never fetches the submitted URL."""
        enforce_rate(request)
        try:
            result = engine.analyze_input(
                "url",
                text=payload.url,
                consent_reputation=payload.consent_reputation,
            )
        except engine.InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except Exception:
            raise HTTPException(status_code=500, detail="The URL could not be analysed.") from None
        return engine.serialize_analysis(result)

    @application.post("/v3/ocr", tags=["v3"])
    async def v3_ocr(
        request: Request,
        file: UploadFile = File(...),
        assume_sms: bool = Form(False),
    ) -> dict[str, Any]:
        """Extract text locally from an image and analyse it. Nothing is stored."""
        enforce_rate(request)
        data = await read_upload(file)
        try:
            result = engine.analyze_input("screenshot", image=data, assume_sms=assume_sms)
        except engine.InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except Exception:
            raise HTTPException(status_code=500, detail="The image could not be analysed.") from None
        return engine.serialize_analysis(result, include_text=True)

    @application.post("/v3/qr", tags=["v3"])
    async def v3_qr(
        request: Request,
        file: UploadFile = File(...),
        consent_reputation: bool = Form(False),
    ) -> dict[str, Any]:
        """Decode a QR image locally; never open the payload or pay."""
        enforce_rate(request)
        data = await read_upload(file)
        try:
            result = engine.analyze_input(
                "qr", image=data, consent_reputation=consent_reputation
            )
        except engine.InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except Exception:
            raise HTTPException(status_code=500, detail="The QR image could not be analysed.") from None
        return engine.serialize_analysis(result)

    @application.post("/v3/assistant", tags=["v3"])
    def v3_assistant(payload: AssistantRequest, request: Request) -> dict[str, Any]:
        """Answer from the bundled local knowledge base. No LLM is used."""
        enforce_rate(request)
        reply = assistant.ask(payload.question)
        return {
            "answer": reply.answer,
            "steps": list(reply.steps),
            "sources": [
                {"name": source.name, "url": source.url, "note": source.note}
                for source in reply.sources
            ],
            "matched_topic": reply.matched_topic,
            "match_quality": reply.match_quality,
            "note": reply.note,
            "injection_detected": reply.injection_detected,
            "external_ai_used": reply.external_ai_used,
            "knowledge_version": reply.knowledge_version,
        }

    @application.get("/v3/academy/lessons", tags=["v3"])
    def v3_lessons(mode: str = "Beginner") -> dict[str, Any]:
        try:
            lessons = academy.lessons_for(mode)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return {
            "mode": mode,
            "lessons": [
                {
                    "id": lesson.id,
                    "title": lesson.title,
                    "mode": lesson.mode,
                    "summary": lesson.summary,
                    "minutes": lesson.minutes,
                    "quiz_count": len(lesson.quiz),
                }
                for lesson in lessons
            ],
            "note": "Educational content only; no credential is collected.",
        }

    @application.post("/v3/academy/grade", tags=["v3"])
    def v3_grade(payload: QuizRequest, request: Request) -> dict[str, Any]:
        enforce_rate(request)
        try:
            result = academy.grade_quiz(payload.lesson_id, payload.answers)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return {
            "lesson_id": result.lesson_id,
            "score": result.score,
            "total": result.total,
            "percent": result.percent,
            "passed": result.passed,
            "results": [
                {
                    "question_id": item.question_id,
                    "chosen": item.chosen,
                    "correct_index": item.correct_index,
                    "correct": item.correct,
                    "explanation": item.explanation,
                }
                for item in result.results
            ],
            "note": result.note,
        }

    @application.post("/v3/incident/checklist", tags=["v3"])
    def v3_incident(payload: IncidentRequest, request: Request) -> dict[str, Any]:
        enforce_rate(request)
        try:
            plan = incident.build_plan(payload.incident_type, money_lost=payload.money_lost)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        return {
            "incident_type": plan.incident_type,
            "title": plan.title,
            "urgency": plan.urgency,
            "money_lost": plan.money_lost,
            "steps": list(plan.steps),
            "resources": [
                {
                    "name": resource.name,
                    "url": resource.url,
                    "phone": resource.phone,
                    "note": resource.note,
                }
                for resource in plan.resources
            ],
            "generated_at": plan.generated_at,
            "disclaimer": plan.disclaimer,
            "checklist_text": incident.checklist_text(plan),
        }

    @application.get("/v3/advisories", tags=["v3"])
    def v3_advisories() -> dict[str, Any]:
        return {
            "snapshot_date": advisories.SNAPSHOT_DATE,
            "note": (
                "Curated evergreen guidance with provenance, not a live threat feed. "
                "Check the source URLs for current information."
            ),
            "advisories": [
                {
                    "id": item.id,
                    "title": item.title,
                    "topic": item.topic,
                    "summary": item.summary,
                    "actions": list(item.actions),
                    "source_name": item.source_name,
                    "source_url": item.source_url,
                    "published": item.published,
                    "last_checked": item.last_checked,
                    "check_status": item.check_status,
                    "freshness": advisories.advisory_status(item),
                    "note": item.note,
                }
                for item in advisories.advisories()
            ],
        }

    @application.get("/v3/model", tags=["v3"])
    def v3_model() -> dict[str, Any]:
        """Versioned model metadata. Never exposes raw training data."""
        try:
            artifact = load_artifact()
            return {
                "version": __version__,
                "model_family": "TF-IDF + Logistic Regression",
                "trained_on": "English SMS (UCI SMS Spam Collection 2011)",
                "threshold": float(artifact["threshold"]),
                "sklearn_version": str(artifact["sklearn_version"]),
                "trained_at": str(artifact["trained_at"]),
                "dataset_sha256": str(artifact["dataset_hash"]),
                "validated_channels": ["sms"],
                "not_validated_channels": ["whatsapp", "email", "screenshot", "qr", "url"],
                "limitations": list(MODEL_LIMITATIONS),
            }
        except ArtifactError:
            raise HTTPException(status_code=503, detail="The model artifact is unavailable.") from None

    return application


app = create_app()
