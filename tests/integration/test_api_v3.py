"""Integration tests for the versioned V3 endpoints.

These complement the existing ``/v1/analyze`` tests without changing them.
"""

from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from scamdetector import academy, ocr, qr
from scamdetector.api import app, create_app

SENTINEL = "ZXQ-V3-SENTINEL-5521"
SPAM_TEXT = "Congratulations! You won Rs 25,00,000. Share your OTP at https://bit.ly/x now."


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (60, 40), "white").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.integration
def test_health_reports_v3(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["version"] == "3.0.0"


@pytest.mark.integration
def test_v3_scan_sms_returns_a_model(client):
    body = client.post("/v3/scan", json={"kind": "sms", "text": SPAM_TEXT}).json()
    assert body["status"] == "complete"
    assert body["model"] is not None
    assert body["model_applicability"] == "sms_model_applies"


@pytest.mark.integration
def test_v3_scan_whatsapp_returns_rules_but_no_model(client):
    body = client.post(
        "/v3/scan",
        json={"kind": "whatsapp", "text": "Please share your OTP to verify your account."},
    ).json()
    assert body["model"] is None
    assert body["model_applicability"] == "not_validated"
    assert any(item["code"] == "otp_request" for item in body["indicators"])


@pytest.mark.integration
def test_v3_scan_does_not_echo_the_message(client):
    response = client.post(
        "/v3/scan", json={"kind": "whatsapp", "text": "OTP " + SENTINEL}
    )
    assert response.status_code == 200
    assert SENTINEL not in response.text


@pytest.mark.integration
def test_v3_scan_rejects_unknown_kind(client):
    response = client.post("/v3/scan", json={"kind": "telepathy", "text": "hi"})
    assert response.status_code == 422


@pytest.mark.integration
def test_v3_scan_rejects_extra_fields(client):
    response = client.post(
        "/v3/scan", json={"kind": "sms", "text": "hi", "unexpected": True}
    )
    assert response.status_code == 422


@pytest.mark.integration
def test_v3_url_is_structural_and_does_not_echo_the_address(client):
    response = client.post(
        "/v3/url", json={"url": "https://sbi-kyc-verify.example/login?token=" + SENTINEL}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["urls"][0]["host"] == "sbi-kyc-verify.example"
    assert body["reputation"][0]["status"] == "not_checked"
    assert SENTINEL not in response.text


@pytest.mark.integration
def test_v3_url_requires_a_value(client):
    assert client.post("/v3/url", json={"url": ""}).status_code == 422


@pytest.mark.integration
def test_v3_url_consent_without_configuration_is_honest(client, monkeypatch):
    monkeypatch.delenv("SCAMDETECTOR_REPUTATION_PROVIDER", raising=False)
    monkeypatch.delenv("SCAMDETECTOR_REPUTATION_API_KEY", raising=False)
    body = client.post(
        "/v3/url",
        json={"url": "https://example.com", "consent_reputation": True},
    ).json()
    assert body["reputation"][0]["status"] == "not_configured"


@pytest.mark.integration
def test_v3_assistant_uses_local_knowledge(client):
    body = client.post("/v3/assistant", json={"question": "Someone asked for my OTP"}).json()
    assert body["matched_topic"] == "otp"
    assert body["external_ai_used"] is False
    assert body["sources"]


@pytest.mark.integration
def test_v3_assistant_rejects_empty_question(client):
    assert client.post("/v3/assistant", json={"question": ""}).status_code == 422


@pytest.mark.integration
def test_v3_lessons_respects_mode(client):
    beginner = client.get("/v3/academy/lessons", params={"mode": "Beginner"}).json()
    senior = client.get("/v3/academy/lessons", params={"mode": "Senior"}).json()
    assert len(beginner["lessons"]) <= len(senior["lessons"])
    assert beginner["lessons"]


@pytest.mark.integration
def test_v3_lessons_rejects_unknown_mode(client):
    assert client.get("/v3/academy/lessons", params={"mode": "Expert"}).status_code == 400


@pytest.mark.integration
def test_v3_grade_returns_explanations(client):
    lesson = academy.get_lesson("phishing-basics")
    answers = {question.id: question.correct_index for question in lesson.quiz}
    body = client.post(
        "/v3/academy/grade",
        json={"lesson_id": lesson.id, "answers": answers},
    ).json()
    assert body["percent"] == 100.0
    assert body["passed"] is True
    assert all(item["explanation"] for item in body["results"])


@pytest.mark.integration
def test_v3_incident_returns_a_sanitised_checklist(client):
    body = client.post(
        "/v3/incident/checklist",
        json={"incident_type": "upi_fraud", "money_lost": True},
    ).json()
    assert body["urgency"] == "immediate"
    assert "1930" in body["checklist_text"]
    assert body["resources"]


@pytest.mark.integration
def test_v3_incident_rejects_unknown_type(client):
    assert (
        client.post(
            "/v3/incident/checklist", json={"incident_type": "made_up"}
        ).status_code
        == 400
    )


@pytest.mark.integration
def test_v3_advisories_have_provenance_and_freshness(client):
    body = client.get("/v3/advisories").json()
    assert body["snapshot_date"]
    assert body["advisories"]
    for item in body["advisories"]:
        assert item["source_url"].startswith("https://")
        assert item["freshness"] in {"current", "aging", "stale", "unavailable", "unknown"}


@pytest.mark.integration
def test_v3_model_metadata_is_versioned_and_honest(client):
    body = client.get("/v3/model").json()
    assert body["version"] == "3.0.0"
    assert body["validated_channels"] == ["sms"]
    assert set(body["not_validated_channels"]) == {
        "whatsapp",
        "email",
        "screenshot",
        "qr",
        "url",
    }
    assert body["limitations"]


@pytest.mark.integration
def test_v3_ocr_accepts_a_valid_image_or_offers_manual_fallback(client):
    response = client.post(
        "/v3/ocr", files={"file": ("shot.png", _png(), "image/png")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "screenshot"
    assert body["ocr"]["status"] in {"ok", "no_text", "unavailable"}


@pytest.mark.integration
def test_v3_ocr_rejects_a_non_image(client):
    response = client.post(
        "/v3/ocr", files={"file": ("x.txt", b"not an image", "text/plain")}
    )
    assert response.status_code == 400


@pytest.mark.integration
def test_v3_qr_reports_its_decoder_status(client):
    response = client.post(
        "/v3/qr", files={"file": ("qr.png", _png(), "image/png")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "qr"
    assert body["qr"]["status"] in {"ok", "no_code", "unavailable"}


@pytest.mark.integration
def test_v3_endpoints_are_in_openapi(client):
    schema = client.get("/openapi.json").json()
    for path in ("/v3/scan", "/v3/url", "/v3/ocr", "/v3/qr", "/v3/assistant"):
        assert path in schema["paths"]


@pytest.mark.integration
def test_v3_endpoints_share_the_rate_limiter():
    limited = create_app(rate_limit=2, rate_window_seconds=60, preload_model=False)
    with TestClient(limited) as client:
        payload = {"question": "What is 1930?"}
        assert client.post("/v3/assistant", json=payload).status_code == 200
        assert client.post("/v3/assistant", json=payload).status_code == 200
        response = client.post("/v3/assistant", json=payload)
        assert response.status_code == 429
        assert int(response.headers["Retry-After"]) >= 1

# --- genuine OCR and QR endpoint tests --------------------------------------

def _text_png(text: str) -> bytes:
    from PIL import ImageDraw, ImageFont

    font = None
    for name in (
        "DejaVuSans.ttf",
        "arial.ttf",
        "Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        try:
            font = ImageFont.truetype(name, 30)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default(size=30)
    image = Image.new("RGB", (900, 240), "white")
    draw = ImageDraw.Draw(image)
    y = 30
    for line in text.splitlines():
        draw.text((30, y), line, fill="black", font=font)
        y += 55
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def _qr_png(payload: str) -> bytes:
    qrcode = pytest.importorskip("qrcode")
    image = qrcode.make(payload, box_size=10, border=4)
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.integration
@pytest.mark.skipif(not ocr.ocr_engine_available(), reason="Tesseract is not installed")
def test_v3_ocr_extracts_real_sms_screenshot_text(client):
    image = _text_png(
        "SMS from +91 98765 43210\n"
        "URGENT: You won Rs 25,00,000.\n"
        "Share your OTP within 24 hours."
    )
    response = client.post(
        "/v3/ocr",
        files={"file": ("sms.png", image, "image/png")},
        data={"assume_sms": "true"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["kind"] == "screenshot"
    assert body["status"] == "complete"
    assert body["ocr"]["status"] == "ok"
    assert body["ocr"]["engine"] == "tesseract"
    assert body["ocr"]["languages"] == ["eng"]
    assert "OTP" in body["ocr"]["text"]
    assert any(item["code"] == "otp_request" for item in body["indicators"])
    assert body["model"] is not None
    assert body["model_applicability"] == "sms_model_applies"
    assert "probability" not in body
    assert "universal_probability" not in body


@pytest.mark.integration
@pytest.mark.skipif(not qr.decoder_available(), reason="No local QR decoder is installed")
def test_v3_qr_decodes_real_url_and_upi_images(client):
    url_payload = "https://example.com/safe"
    url_response = client.post(
        "/v3/qr",
        files={"file": ("url.png", _qr_png(url_payload), "image/png")},
    )
    assert url_response.status_code == 200, url_response.text
    url_body = url_response.json()
    assert url_body["qr"]["status"] == "ok"
    assert url_body["qr"]["payload"] == url_payload
    assert url_body["qr"]["payload_kind"] == "url"
    assert url_body["qr"]["decoder"] in {"opencv", "pyzbar"}

    upi_payload = (
        "upi://pay?pa=merchant@example&pn=Example%20Store&am=125.00&cu=INR"
    )
    upi_response = client.post(
        "/v3/qr",
        files={"file": ("upi.png", _qr_png(upi_payload), "image/png")},
    )
    assert upi_response.status_code == 200, upi_response.text
    upi_body = upi_response.json()
    assert upi_body["qr"]["status"] == "ok"
    assert upi_body["qr"]["payload_kind"] == "upi"
    assert upi_body["qr"]["upi"]["payee_address"] == "merchant@example"
    assert upi_body["qr"]["upi"]["payee_name"] == "Example Store"
    assert upi_body["qr"]["upi"]["amount"] == "125.00"
    assert any(
        "self-declared" in warning for warning in upi_body["qr"]["upi"]["warnings"]
    )
