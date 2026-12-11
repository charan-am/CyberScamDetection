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
from typing import Any, Deque

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from . import __version__, config, present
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
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                declared = int(content_length)
            except ValueError:
                return JSONResponse(
                    {"detail": "Invalid Content-Length header."}, status_code=400
                )
            if declared > MAX_REQUEST_BYTES:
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
        key = _client_key(request)
        limiter: _RateLimiter = application.state.rate_limiter
        if not limiter.allow(key):
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Wait a moment and try again.",
                headers={"Retry-After": str(limiter.retry_after(key))},
            )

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

    return application


app = create_app()
