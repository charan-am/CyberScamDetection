"""Unit tests for optional local OCR.

The environment used for CI does not have Tesseract, so the honest
``unavailable`` result and the invalid-input path are the important contracts.
When a developer has Tesseract installed the same tests still hold.
"""

from __future__ import annotations

import io

import pytest
from PIL import Image

from scamdetector import ocr


def _png(width: int = 40, height: int = 20) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), "white").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.unit
def test_invalid_image_returns_invalid_status():
    result = ocr.run_ocr(b"not an image")
    assert result.status == "invalid"
    assert result.note


@pytest.mark.unit
def test_valid_image_returns_an_honest_status():
    result = ocr.run_ocr(_png())
    assert result.status in {"ok", "no_text", "unavailable"}
    if result.status == "unavailable":
        assert "manual" in result.note.lower() or "paste" in result.note.lower()
    assert result.width == 40
    assert result.height == 20


@pytest.mark.unit
def test_untested_language_is_refused_even_when_engine_exists(monkeypatch):
    class _FakeBackend:
        class Output:
            DICT = "dict"

        @staticmethod
        def get_tesseract_version():
            return "5.0"

        @staticmethod
        def image_to_string(image, lang="eng"):
            return "hello"

    monkeypatch.setattr(ocr, "_backend", lambda: _FakeBackend)
    result = ocr.run_ocr(_png(), language="kan")
    assert result.status == "unavailable"
    assert "not tested" in result.note


@pytest.mark.unit
def test_engine_availability_is_boolean():
    assert isinstance(ocr.ocr_engine_available(), bool)


@pytest.mark.unit
def test_max_ocr_chars_is_bounded():
    assert 0 < ocr.MAX_OCR_CHARS <= 10_000
