"""Tests for the shared analysis service used by the website and the API."""

from __future__ import annotations

import pytest

from scamdetector.predict import MessageValidationError
from scamdetector.service import MODEL_LIMITATIONS, NOT_SCORED_REASONS, analyze_message

SPAM_TEXT = (
    "Congratulations! Your number won Rs 25,00,000 in the lucky draw. "
    "Pay Rs 6,500 processing fee and share your OTP on WhatsApp within 24 hours."
)
HAM_TEXT = "I will be home late tonight, please start dinner without me."


@pytest.mark.unit
def test_english_message_is_scored_and_explained():
    analysis = analyze_message(SPAM_TEXT)

    assert analysis.scored
    assert analysis.script == "en"
    assert analysis.prediction is not None
    assert analysis.prediction.flagged
    assert analysis.prediction.top_positive or analysis.prediction.top_negative
    assert any(signal.code == "otp" for signal in analysis.signals)
    assert analysis.categories
    assert analysis.reason is None


@pytest.mark.unit
def test_ordinary_message_can_be_unflagged_without_categories():
    analysis = analyze_message(HAM_TEXT)

    assert analysis.scored
    assert analysis.prediction is not None
    assert not analysis.prediction.flagged
    assert analysis.categories == ()


@pytest.mark.unit
@pytest.mark.parametrize(
    ("text", "script"),
    [
        ("ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗಿದೆ, ಈ ಲಿಂಕ್ ಒತ್ತಿ OTP ಕಳುಹಿಸಿ", "kn"),
        ("Your KYC is pending call now आपका खाता बंद हो जाएगा", "mixed"),
        ("12345 67890", "unknown"),
        ("😀😀😀", "unknown"),
        ("உங்கள் கணக்கு முடக்கப்பட்டது", "other"),
    ],
)
def test_non_english_routes_are_not_scored(text, script):
    analysis = analyze_message(text)

    assert not analysis.scored
    assert analysis.script == script
    assert analysis.prediction is None
    assert analysis.reason == NOT_SCORED_REASONS[script]
    assert analysis.signals is not None


@pytest.mark.unit
def test_unknown_vocabulary_is_reported():
    analysis = analyze_message("zzzzqqq xxyyzz qqqzzz")

    assert analysis.scored
    assert analysis.insufficient_vocabulary


@pytest.mark.unit
@pytest.mark.parametrize("text", ["", "   \n  "])
def test_empty_text_is_rejected(text):
    with pytest.raises(MessageValidationError, match="Enter a message"):
        analyze_message(text)


@pytest.mark.unit
def test_limitations_are_available_to_every_interface():
    assert any("uncalibrated" in item for item in MODEL_LIMITATIONS)
    assert any("English" in item for item in MODEL_LIMITATIONS)
