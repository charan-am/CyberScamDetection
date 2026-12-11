"""Unit tests for local QR decoding and conservative UPI parsing."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from scamdetector import qr


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (60, 60), "white").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.unit
def test_parse_valid_upi_payload():
    payload = "upi://pay?pa=merchant@okaxis&pn=My%20Shop&am=100.00&cu=INR&tn=Order&tr=12345&mc=5411"
    parsed = qr.parse_upi_payload(payload)
    assert parsed is not None
    assert parsed.payee_address == "merchant@okaxis"
    assert parsed.payee_name == "My Shop"
    assert parsed.amount == "100.00"
    assert parsed.currency == "INR"
    assert parsed.transaction_note == "Order"
    assert parsed.transaction_ref == "12345"
    assert parsed.merchant_code == "5411"
    assert any("self-declared" in warning for warning in parsed.warnings)
    assert any("does not initiate" in warning for warning in parsed.warnings)


@pytest.mark.unit
def test_non_upi_payload_returns_none():
    assert qr.parse_upi_payload("https://example.com") is None
    assert qr.parse_upi_payload("plain text") is None


@pytest.mark.unit
def test_missing_payee_is_warned():
    parsed = qr.parse_upi_payload("upi://pay?pn=Shop&am=10")
    assert parsed is not None
    assert any("no payee address" in warning for warning in parsed.warnings)


@pytest.mark.unit
def test_malformed_payee_is_warned():
    parsed = qr.parse_upi_payload("upi://pay?pa=not-a-vpa&am=10")
    assert parsed is not None
    assert any("does not look like" in warning for warning in parsed.warnings)


@pytest.mark.unit
def test_collect_mode_is_warned():
    parsed = qr.parse_upi_payload("upi://pay?pa=a@b&am=10&mode=02")
    assert parsed is not None
    assert any("collect" in warning.lower() for warning in parsed.warnings)


@pytest.mark.unit
def test_non_inr_currency_is_warned():
    parsed = qr.parse_upi_payload("upi://pay?pa=a@b&am=10&cu=USD")
    assert parsed is not None
    assert any("not INR" in warning for warning in parsed.warnings)


@pytest.mark.unit
def test_invalid_amount_is_warned():
    parsed = qr.parse_upi_payload("upi://pay?pa=a@b&am=abc")
    assert parsed is not None
    assert any("amount field" in warning for warning in parsed.warnings)


@pytest.mark.unit
def test_invalid_image_returns_invalid_status():
    result = qr.decode_qr(b"not an image")
    assert result.status == "invalid"
    assert result.note


@pytest.mark.unit
def test_valid_image_without_a_code_is_honest_about_the_outcome():
    result = qr.decode_qr(_png())
    assert result.status in {"unavailable", "no_code"}
    assert result.note


@pytest.mark.unit
def test_decoder_availability_is_boolean():
    assert isinstance(qr.decoder_available(), bool)
