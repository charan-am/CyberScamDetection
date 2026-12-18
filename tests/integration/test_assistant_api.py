"""Integration tests for the conversational /v3/assistant endpoint."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from scamdetector import assistant_llm, assistant_session
from scamdetector.api import create_app


@pytest.fixture(scope="module")
def client():
    # Isolated app with a high limit so this file never drains the shared
    # limiter used by test_api_v3.py (default is 30 requests/minute).
    isolated = create_app(rate_limit=1000, rate_window_seconds=60, preload_model=False)
    with TestClient(isolated) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def _clean_sessions(monkeypatch):
    assistant_session.clear_sessions()
    for name in ("AI_ENABLED", "AI_PROVIDER", "AI_API_KEY", "AI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    yield
    assistant_session.clear_sessions()


@pytest.mark.integration
def test_assistant_response_exposes_conversation_metadata(client):
    body = client.post("/v3/assistant", json={"question": "Someone asked for my OTP"}).json()
    assert body["matched_topic"] == "otp"
    assert body["match_quality"] == "strong"
    assert body["language"] == "en"
    assert body["external_ai_used"] is False
    assert body["external_ai_configured"] is False
    assert body["injection_detected"] is False
    assert body["session_id"] == ""
    assert isinstance(body["actions"], list) and body["actions"]
    assert all({"label", "href", "kind"} <= set(item) for item in body["actions"])
    assert any(item["href"] == "/scan?group=messages&mode=sms" for item in body["actions"])
    assert isinstance(body["quick_replies"], list) and body["quick_replies"]
    assert isinstance(body["context"], dict)
    assert "turns" in body["context"]
    assert "last_topic" in body["context"]
    assert body["sources"]


@pytest.mark.integration
def test_assistant_greeting_is_conversational_without_sources(client):
    body = client.post("/v3/assistant", json={"question": "Hi"}).json()
    assert body["match_quality"] == "conversational"
    assert body["matched_topic"] == ""
    assert body["steps"] == []
    assert body["sources"] == []
    assert body["actions"] == []
    assert body["context"]["last_intent"] == "greeting"


@pytest.mark.integration
def test_assistant_session_memory_and_reset_flag(client):
    sid = "api-session-0001"
    first = client.post(
        "/v3/assistant",
        json={"question": "My account is blocked by the bank", "session_id": sid},
    ).json()
    assert first["matched_topic"] == "banking"
    assert first["session_id"] == sid
    assert first["context"]["last_topic"] == "banking"
    second = client.post(
        "/v3/assistant",
        json={"question": "What should I do?", "session_id": sid},
    ).json()
    assert second["matched_topic"] == "banking"
    assert second["answer"].startswith("Here is what to do next")
    assert second["context"]["turns"] >= 2

    # Reset with an empty question succeeds only because reset=True.
    cleared = client.post(
        "/v3/assistant",
        json={"session_id": sid, "reset": True},
    )
    assert cleared.status_code == 200
    cleared_body = cleared.json()
    assert "cleared" in cleared_body["answer"].lower()
    assert cleared_body["context"]["turns"] == 0
    assert cleared_body["context"]["last_topic"] == ""

    after = client.post(
        "/v3/assistant",
        json={"question": "What should I do?", "session_id": sid},
    ).json()
    assert after["match_quality"] == "clarify"
    assert after["matched_topic"] == ""


@pytest.mark.integration
def test_assistant_sessions_are_isolated_over_http(client):
    a = "api-iso-aaaa-1"
    b = "api-iso-bbbb-2"
    client.post("/v3/assistant", json={"question": "My account is blocked by the bank", "session_id": a})
    follow_a = client.post("/v3/assistant", json={"question": "What should I do?", "session_id": a}).json()
    follow_b = client.post("/v3/assistant", json={"question": "What should I do?", "session_id": b}).json()
    assert follow_a["matched_topic"] == "banking"
    assert follow_b["match_quality"] == "clarify"


@pytest.mark.integration
@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "   "},
        {},
        {"question": "hi", "reset": False, "unknown": True},
        {"question": "x" * 1001},
        {"question": "hi", "session_id": "short"},
        {"question": "hi", "session_id": "bad session id"},
        {"question": "hi", "session_id": "x" * 65},
        {"question": "hi", "external_ai_consent": "maybe"},
    ],
)
def test_assistant_request_validation_stays_strict(client, payload):
    response = client.post("/v3/assistant", json=payload)
    assert response.status_code == 422, payload


@pytest.mark.integration
def test_assistant_reset_accepts_missing_question_and_bad_session_is_rejected(client):
    ok = client.post("/v3/assistant", json={"reset": True})
    assert ok.status_code == 200
    assert ok.json()["matched_topic"] == ""
    bad = client.post("/v3/assistant", json={"reset": True, "session_id": "no"})
    assert bad.status_code == 422


@pytest.mark.integration
def test_assistant_consent_without_provider_uses_local_fallback(client):
    body = client.post(
        "/v3/assistant",
        json={"question": "zxqv blorf quux", "external_ai_consent": True},
    ).json()
    assert body["match_quality"] == "fallback"
    assert body["external_ai_used"] is False
    assert body["external_ai_configured"] is False
    assert "not configured" in body["note"]
    assert body["steps"] and body["sources"]


@pytest.mark.integration
def test_assistant_reports_configured_external_ai_but_never_leaks_key(client, monkeypatch):
    monkeypatch.setenv("AI_ENABLED", "true")
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_API_KEY", "sk-api-secret-123")
    monkeypatch.setenv("AI_MODEL", "test-model-1")
    assert assistant_llm.is_configured() is True

    # Consent is off: a matched topic works and fallback stays local.
    local = client.post("/v3/assistant", json={"question": "zxqv blorf quux"}).json()
    assert local["external_ai_used"] is False
    assert local["external_ai_configured"] is True

    # Consent on with a mocked provider result: used once and redacted.
    def fake_complete(question):
        return assistant_llm.ExternalAnswer(text="Provider says call 1930.", provider="openai")

    monkeypatch.setattr(assistant_llm, "complete", fake_complete)
    used = client.post(
        "/v3/assistant",
        json={"question": "zxqv blorf quux", "external_ai_consent": True},
    )
    assert used.status_code == 200
    assert "sk-api-secret-123" not in used.text
    body = used.json()
    assert body["external_ai_used"] is True
    assert body["match_quality"] == "external_ai"
    assert "Provider says call 1930." in body["answer"]


@pytest.mark.integration
def test_assistant_kannada_and_hindi_drafts_are_labelled_unreviewed(client):
    kn = client.post("/v3/assistant", json={"question": "ನನ್ನ OTP ಬೇರೆಯವರಿಗೆ ಹೇಳಿದೆ"}).json()
    assert kn["language"] == "kn"
    assert "not reviewed by a native speaker" in kn["note"]
    assert "English SMS only" in kn["note"]
    hi = client.post("/v3/assistant", json={"question": "मेरा OTP किसी को बता दिया"}).json()
    assert hi["language"] == "hi"
    assert "not reviewed by a native speaker" in hi["note"]
    assert "English SMS only" in hi["note"]


@pytest.mark.integration
def test_assistant_does_not_echo_sensitive_question_text(client):
    sentinel = "ZXQ-API-SENTINEL-9931"
    response = client.post(
        "/v3/assistant",
        json={
            "question": f"My OTP {sentinel} was shared at https://evil.example/path",
            "session_id": "sentinel-sess-01",
        },
    )
    assert response.status_code == 200
    assert sentinel not in response.text
    assert "evil.example" not in response.text


@pytest.mark.integration
def test_assistant_endpoint_is_documented_in_openapi(client):
    schema = client.get("/openapi.json").json()
    assistant_schema = schema["components"]["schemas"]["AssistantRequest"]
    props = assistant_schema["properties"]
    assert {"question", "session_id", "reset", "external_ai_consent"} <= set(props)
    assert assistant_schema["additionalProperties"] is False
