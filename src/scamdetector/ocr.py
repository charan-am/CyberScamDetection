"""Optional, local OCR for screenshots.

This module never calls a cloud service. It validates the image with
:mod:`scamdetector.images`, then uses a locally installed Tesseract binary via
``pytesseract`` when both are available. When they are not, it returns an
explicit ``unavailable`` result and the interface offers a manual text fallback.

Only English OCR has been exercised by this project. The result says so; no
other language is claimed.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass

from .images import ImageValidationError, validate_image_bytes

__all__ = [
    "OcrResult",
    "OcrUnavailable",
    "MAX_OCR_CHARS",
    "ocr_engine_available",
    "run_ocr",
]

MAX_OCR_CHARS = 5000
_TESTED_LANGUAGES = ("eng",)


class OcrUnavailable(RuntimeError):
    """Raised only for internal use; public callers receive a result object."""


@dataclass(frozen=True)
class OcrResult:
    status: str  # ok | no_text | unavailable | invalid
    text: str = ""
    engine: str = "none"
    languages: tuple[str, ...] = ()
    confidence: float | None = None
    note: str = ""
    width: int = 0
    height: int = 0

    @property
    def available(self) -> bool:
        return self.status in {"ok", "no_text"}

    @property
    def has_text(self) -> bool:
        return bool(self.text.strip())


def _backend():
    """Return an available local Tesseract backend, or ``None``."""
    if shutil.which("tesseract") is None:
        return None
    try:
        import pytesseract  # type: ignore[import-not-found]
    except Exception:
        return None
    try:
        pytesseract.get_tesseract_version()
    except Exception:
        return None
    return pytesseract


def ocr_engine_available() -> bool:
    return _backend() is not None


def _clean(text: object) -> str:
    value = str(text or "").replace("\x00", "")
    lines = [" ".join(line.split()) for line in value.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def run_ocr(data: object, language: str = "eng") -> OcrResult:
    """Run local OCR on image bytes. Never stores or transmits the image."""
    try:
        info, image = validate_image_bytes(data)
    except ImageValidationError as exc:
        return OcrResult("invalid", note=str(exc))

    backend = _backend()
    if backend is None:
        return OcrResult(
            "unavailable",
            note=(
                "No local OCR engine is installed in this environment. "
                "Install Tesseract OCR and pytesseract, or paste the text shown "
                "in the screenshot into the message scanner."
            ),
            width=info.width,
            height=info.height,
        )

    if language not in _TESTED_LANGUAGES:
        return OcrResult(
            "unavailable",
            note=(
                f"OCR language {language!r} is not tested by this project. "
                "Only English (eng) is verified; use the manual text fallback."
            ),
            engine="tesseract",
            width=info.width,
            height=info.height,
        )

    try:
        data_map = backend.image_to_data(
            image, lang=language, output_type=backend.Output.DICT
        )
        text = _clean(backend.image_to_string(image, lang=language))
        confidences = []
        for raw in data_map.get("conf", []):
            try:
                value = float(raw)
            except (TypeError, ValueError):
                continue
            if value >= 0:
                confidences.append(value)
        confidence = (
            sum(confidences) / len(confidences) / 100.0 if confidences else None
        )
    except Exception:
        return OcrResult(
            "unavailable",
            note=(
                "The local OCR engine failed. Nothing was uploaded. Use the "
                "manual text fallback and correct the extracted text."
            ),
            engine="tesseract",
            width=info.width,
            height=info.height,
        )

    if not text:
        return OcrResult(
            "no_text",
            engine="tesseract",
            languages=(language,),
            confidence=confidence,
            note="No readable English text was found. Try a clearer crop or paste the text manually.",
            width=info.width,
            height=info.height,
        )

    return OcrResult(
        "ok",
        text=text[:MAX_OCR_CHARS],
        engine="tesseract",
        languages=(language,),
        confidence=confidence,
        note=(
            "Extracted locally. Review and correct the text before analysis; "
            "OCR can misread digits, links and names."
        ),
        width=info.width,
        height=info.height,
    )
