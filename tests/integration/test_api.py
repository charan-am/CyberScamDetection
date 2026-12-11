"""Integration tests for the FastAPI transport around the shared service."""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from scamdetector.api import app, create_app
from scamdetector.service import analyze_message as service_analyze

SPAM_TEXT = (
    "Congratulations! Your number won Rs 25,00,000 in the lucky draw. "
    "Pay Rs 6,500 processing fee and share your OTP on WhatsApp within 24 hours."
)
HAM_TEXT = "I will be late tonight, please start dinner without me."
SENTINEL = "ZXQ-SENTINEL-7731"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.integration
def test_health_and_readiness(client):
    assert client.get("/health").json()["status"] == "ok"
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json() == {"status": "ready", "model_loaded": True}


@pytest.mark.integration
def test_limitations_endpoint(client):
    body = client.get("/v1/limitations").json()
    assert body["limitations"]
    assert "not a probability" in body["disclaimer"] or "ham or spam" in body["disclaimer"]
    assert "does not intentionally store" in body["privacy"]


@pytest.mark.integration
def test_spam_analysis_matches_the_shared_service(client):
    direct = service_analyze(SPAM_TEXT)
    response = client.post("/v1/analyze", json={"text": SPAM_TEXT})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "scored"
    assert body["scored"] is True
    assert body["script"] == "en"
    assert body["reason"] is None
    assert body["model"]["label"] == direct.prediction.label
    assert body["model"]["flagged"] is direct.prediction.flagged
    assert body["model"]["raw_score"] == pytest.approx(direct.prediction.raw_score)
    assert body["model"]["threshold"] == pytest.approx(direct.prediction.threshold)
    assert body["model"]["gauge_score"] == pytest.approx(
        round(direct.prediction.raw_score * 10.0, 1)
    )
    assert [item["code"] for item in body["signals"]] == [
        item.code for item in direct.signals
    ]
    assert [item["id"] for item in body["guidance"]["categories"]] == [
        item.id for item in direct.categories
    ]
    assert body["guidance"]["categories"]
    assert body["limitations"]
    assert body["disclaimer"]


@pytest.mark.integration
def test_ham_analysis_matches_the_shared_service(client):
    direct = service_analyze(HAM_TEXT)
    body = client.post("/v1/analyze", json={"text": HAM_TEXT}).json()

    assert body["status"] == "scored"
    assert body["model"]["label"] == direct.prediction.label
    assert body["model"]["flagged"] is False
    assert body["guidance"]["specific_topic_matched"] is False
    assert body["guidance"]["neutral_advice"]


@pytest.mark.integration
@pytest.mark.parametrize(
    ("text", "script"),
    [
        ("ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗಿದೆ, ಈ ಲಿಂಕ್ ಒತ್ತಿ OTP ಕಳುಹಿಸಿ", "kn"),
        ("Your KYC is pending call now आपका खाता बंद हो जाएगा", "mixed"),
        ("12345 67890", "unknown"),
        ("உங்கள் கணக்கு முடக்கப்பட்டது", "other"),
    ],
)
def test_unscored_routes_return_a_reason_without_a_prediction(client, text, script):
    body = client.post("/v1/analyze", json={"text": text}).json()

    assert body["status"] == "not_scored"
    assert body["scored"] is False
    assert body["script"] == script
    assert body["model"] is None
    assert body["reason"]


@pytest.mark.integration
def test_insufficient_vocabulary_is_explicit(client):
    body = client.post("/v1/analyze", json={"text": "zzzzqqq xxyyzz qqqzzz"}).json()
    assert body["status"] == "scored"
    assert body["insufficient_vocabulary"] is True


@pytest.mark.integration
def test_message_is_not_echoed_or_stored_in_the_response(client):
    text = f"win a free prize {SENTINEL}"
    response = client.post("/v1/analyze", json={"text": text})
    assert response.status_code == 200
    assert SENTINEL not in response.text
    assert text not in response.text


@pytest.mark.integration
@pytest.mark.parametrize("text", ["", "   \n  "])
def test_empty_message_is_a_client_error(client, text):
    response = client.post("/v1/analyze", json={"text": text})
    assert response.status_code == 400
    assert "Enter a message" in response.json()["detail"]


@pytest.mark.integration
def test_invalid_schema_is_rejected(client):
    assert client.post("/v1/analyze", json={}).status_code == 422
    assert client.post("/v1/analyze", json={"text": 42}).status_code == 422
    assert client.post("/v1/analyze", json={"text": "hi", "extra": 1}).status_code == 422
    assert client.post("/v1/analyze", json={"text": "a" * 5001}).status_code == 422


@pytest.mark.integration
def test_oversized_body_is_rejected_before_parsing(client):
    payload = json.dumps({"text": "a" * 40_000})
    response = client.post(
        "/v1/analyze",
        content=payload,
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 413


@pytest.mark.integration
def test_security_headers_are_present(client):
    response = client.get("/health")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Cache-Control"] == "no-store"
    assert "Strict-Transport-Security" in response.headers


@pytest.mark.integration
def test_rate_limiter_returns_retry_after():
    limited = create_app(rate_limit=2, rate_window_seconds=60, preload_model=False)
    with TestClient(limited) as client:
        assert client.post("/v1/analyze", json={"text": HAM_TEXT}).status_code == 200
        assert client.post("/v1/analyze", json={"text": HAM_TEXT}).status_code == 200
        response = client.post("/v1/analyze", json={"text": HAM_TEXT})
        assert response.status_code == 429
        assert int(response.headers["Retry-After"]) >= 1


@pytest.mark.integration
def test_openapi_documents_the_endpoint(client):
    schema = client.get("/openapi.json").json()
    assert "/v1/analyze" in schema["paths"]
    assert schema["paths"]["/v1/analyze"]["post"]["summary"] == "Analyze"


@pytest.mark.integration
def test_unknown_route_is_404(client):
    assert client.get("/does-not-exist").status_code == 404
