"""Unit tests for bounded image validation."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from scamdetector import images


def _png(width: int = 80, height: int = 40, colour: str = "white") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), colour).save(buffer, "PNG")
    return buffer.getvalue()


@pytest.mark.unit
def test_valid_png_round_trips_with_metadata():
    info, image = images.validate_image_bytes(_png(30, 20))
    assert info.format == "PNG"
    assert (info.width, info.height) == (30, 20)
    assert info.mode == "RGB"
    assert image.size == (30, 20)


@pytest.mark.unit
@pytest.mark.parametrize("value", [b"", None, "text", 123])
def test_empty_or_non_bytes_input_is_rejected(value):
    with pytest.raises(images.ImageValidationError):
        images.validate_image_bytes(value)


@pytest.mark.unit
def test_malformed_image_is_rejected():
    with pytest.raises(images.ImageValidationError):
        images.validate_image_bytes(b"this is not an image")


@pytest.mark.unit
def test_oversized_payload_is_rejected(monkeypatch):
    monkeypatch.setattr(images, "MAX_IMAGE_BYTES", 10)
    with pytest.raises(images.ImageValidationError, match="limit"):
        images.validate_image_bytes(_png())


@pytest.mark.unit
def test_too_many_pixels_is_rejected(monkeypatch):
    monkeypatch.setattr(images, "MAX_IMAGE_PIXELS", 100)
    with pytest.raises(images.ImageValidationError, match="pixels"):
        images.validate_image_bytes(_png(80, 40))


@pytest.mark.unit
def test_unsupported_format_is_rejected():
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), "white").save(buffer, "PPM")
    with pytest.raises(images.ImageValidationError):
        images.validate_image_bytes(buffer.getvalue())
