"""Bounded, local image validation shared by OCR and QR scanning.

Images are decoded in memory only. Nothing is written to disk, no network
service is called, and decompression bombs are rejected before pixel data is
materialised.
"""

from __future__ import annotations

import io
import warnings
from dataclasses import dataclass

from PIL import Image, UnidentifiedImageError

__all__ = [
    "ImageValidationError",
    "ImageInfo",
    "MAX_IMAGE_BYTES",
    "MAX_IMAGE_PIXELS",
    "ALLOWED_FORMATS",
    "validate_image_bytes",
]

MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_IMAGE_PIXELS = 24_000_000
ALLOWED_FORMATS = frozenset({"PNG", "JPEG", "WEBP", "BMP", "GIF", "TIFF"})


class ImageValidationError(ValueError):
    """Raised when an uploaded image is too large, malformed or unsupported."""


@dataclass(frozen=True)
class ImageInfo:
    width: int
    height: int
    format: str
    mode: str
    byte_size: int
    animated: bool

    @property
    def pixels(self) -> int:
        return self.width * self.height


def validate_image_bytes(data: object) -> tuple[ImageInfo, Image.Image]:
    """Validate image bytes and return metadata plus a decoded RGB copy.

    The copy is detached from the caller's buffer and capped to a sane size.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise ImageValidationError("The uploaded image could not be read.")
    if not data:
        raise ImageValidationError("The uploaded image is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        raise ImageValidationError(
            f"Image is {len(data) / (1024 * 1024):.1f} MB; the limit is "
            f"{MAX_IMAGE_BYTES / (1024 * 1024):.0f} MB."
        )

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            probe = Image.open(io.BytesIO(bytes(data)))
            image_format = (probe.format or "").upper()
            width, height = probe.size
            if image_format not in ALLOWED_FORMATS:
                raise ImageValidationError(
                    f"Unsupported image format: {image_format or 'unknown'}. "
                    "Use PNG, JPEG, WEBP, BMP, GIF or TIFF."
                )
            if width <= 0 or height <= 0:
                raise ImageValidationError("The image has invalid dimensions.")
            if width * height > MAX_IMAGE_PIXELS:
                raise ImageValidationError(
                    f"Image is {width}×{height} ({width * height:,} pixels); the "
                    f"limit is {MAX_IMAGE_PIXELS:,} pixels."
                )
            animated = bool(getattr(probe, "is_animated", False))
            probe.verify()
    except ImageValidationError:
        raise
    except Image.DecompressionBombError as exc:
        raise ImageValidationError(
            "The image is too large to decode safely (possible decompression bomb)."
        ) from exc
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError) as exc:
        raise ImageValidationError("The file is not a valid, readable image.") from exc
    except Image.DecompressionBombWarning as exc:
        raise ImageValidationError(
            "The image is too large to decode safely (possible decompression bomb)."
        ) from exc

    try:
        with Image.open(io.BytesIO(bytes(data))) as reopened:
            reopened.draft("RGB", (max(width, 1), max(height, 1)))
            frame = reopened.convert("RGB")
            frame.load()
            info = ImageInfo(
                width=frame.width,
                height=frame.height,
                format=image_format,
                mode=frame.mode,
                byte_size=len(data),
                animated=animated,
            )
            return info, frame.copy()
    except ImageValidationError:
        raise
    except Exception as exc:  # Pillow exposes several decoder-specific errors
        raise ImageValidationError("The image could not be decoded safely.") from exc
