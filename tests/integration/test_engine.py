"""Integration tests for the unified V3 engine.

These exercise channel selection, model applicability, privacy of serialisation
and the honest absence of a universal fraud probability. The SMS path uses the
real checksummed artifact, matching the rest of the integration suite.
"""

from __future__ import annotations

import io

import pytest
from PIL import Image

from scamdetector.engine import (
    InputValidationError,
    analyze_input,
    serialize_analysis,
)

SENTINEL = "ZXQ-SENTINEL-9917"
SPAM_TEXT = (
    "Congratulations! You won Rs 25,00,000. Share your OTP at https://bit.ly/x now."
)


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (50, 30), "white").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.integration
def test_sms_applies_the_trained_model_and_marks_complete():
    result = analyze_input("sms", text=SPAM_TEXT)
    assert result.kind == "sms"
    assert result.status == "complete"
    assert result.model is not None
    assert result.model_applicability == "sms_model_applies"
    assert result.model.flagged is True
    assert result.sms_analysis is not None


@pytest.mark.integration
@pytest.mark.parametrize("kind", ["whatsapp", "email"])
def test_other_text_channels_do_not_receive_a_model_score(kind):
    result = analyze_input(kind, text="Please share your OTP to verify the account.")
    assert result.model is None
    assert result.status == "partial"
    assert result.model_applicability == "not_validated"
    assert "not validated" in result.model_note.lower()
    assert "otp_request" in [item.code for item in result.indicators]


@pytest.mark.integration
def test_url_input_is_structural_only_by_default():
    result = analyze_input("url", text="https://sbi-kyc-verify.example/login")
    assert result.kind == "url"
    assert result.model is None
    assert result.url_reports
    assert result.reputation
    assert result.reputation[0].status == "not_checked"
    assert "reputation not checked" in result.note.lower()


@pytest.mark.integration
def test_url_input_never_echoes_text_in_default_serialisation():
    result = analyze_input("url", text="https://example.com/?token=" + SENTINEL)
    payload = serialize_analysis(result)
    assert SENTINEL not in str(payload)


@pytest.mark.integration
def test_serialisation_can_include_text_only_on_request():
    result = analyze_input("whatsapp", text="hello " + SENTINEL)
    assert "text" not in serialize_analysis(result)
    assert SENTINEL in serialize_analysis(result, include_text=True)["text"]


@pytest.mark.integration
def test_no_universal_probability_field_is_emitted():
    result = analyze_input("whatsapp", text="share your OTP")
    payload = serialize_analysis(result)
    assert "probability" not in payload
    assert "fraud_score" not in payload
    assert payload["uncertainty"]["level"] in {"low", "moderate", "high", "very_high"}
    assert "summary" in payload["uncertainty"]


@pytest.mark.integration
def test_default_serialisation_does_not_echo_message_text():
    result = analyze_input("whatsapp", text="OTP " + SENTINEL)
    payload = serialize_analysis(result)
    assert SENTINEL not in str(payload)


@pytest.mark.integration
def test_safety_actions_and_awareness_links_are_present():
    result = analyze_input("whatsapp", text="Share your OTP now, urgent payment")
    actions = " ".join(result.safety_actions).lower()
    assert "otp" in actions
    hrefs = {href for _label, href in result.awareness_links}
    assert any("cybercrime.gov.in" in href for href in hrefs)
    assert "tel:1930" in hrefs


@pytest.mark.integration
@pytest.mark.parametrize(
    ("kind", "kwargs"),
    [
        ("sms", {"text": ""}),
        ("whatsapp", {"text": "   "}),
        ("email", {"text": ""}),
        ("url", {"text": ""}),
    ],
)
def test_empty_text_is_rejected(kind, kwargs):
    with pytest.raises(InputValidationError):
        analyze_input(kind, **kwargs)


@pytest.mark.integration
def test_unknown_kind_is_rejected():
    with pytest.raises(InputValidationError):
        analyze_input("telepathy", text="hello")


@pytest.mark.integration
def test_non_bool_consent_is_rejected():
    with pytest.raises(InputValidationError):
        analyze_input("url", text="https://example.com", consent_reputation="yes")


@pytest.mark.integration
def test_screenshot_with_invalid_image_is_rejected():
    with pytest.raises(InputValidationError):
        analyze_input("screenshot", image=b"not an image")


@pytest.mark.integration
def test_screenshot_without_ocr_offers_manual_fallback():
    result = analyze_input("screenshot", image=_png())
    assert result.kind == "screenshot"
    if result.status == "manual_required":
        assert "paste" in result.note.lower() or "manual" in result.note.lower()
    else:  # pragma: no cover - only when Tesseract is installed
        assert result.status in {"partial", "complete"}


@pytest.mark.integration
def test_qr_with_invalid_image_is_rejected():
    with pytest.raises(InputValidationError):
        analyze_input("qr", image=b"not an image")


@pytest.mark.integration
def test_qr_without_decoder_is_honest():
    result = analyze_input("qr", image=_png())
    assert result.kind == "qr"
    assert result.status in {"manual_required", "partial", "complete"}
    assert result.note


@pytest.mark.integration
def test_sms_input_with_url_reports_structural_findings_only():
    result = analyze_input("sms", text="Pay at https://bit.ly/x or account blocked")
    assert result.url_reports
    report = result.url_reports[0]
    assert report.is_shortened or "shortened" in [item.code for item in report.findings]
    assert "Structural analysis only" in report.note
