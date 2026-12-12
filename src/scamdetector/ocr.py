"""Optional, local OCR for screenshots.

This module never calls a cloud service. It validates the image with
:mod:`scamdetector.images`, then uses a locally installed Tesseract binary via
``pytesseract`` when both are available. When they are not, it returns an
explicit ``unavailable`` result and the interface offers a manual text fallback.

Only English OCR has been exercised by this project. The result says so; no
other language is claimed.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from .images import ImageValidationError, validate_image_bytes

__all__ = [
    "OcrResult",
    "OcrUnavailable",
    "MAX_OCR_CHARS",
    "ocr_engine_available",
    "ocr_languages",
    "run_ocr",
]

MAX_OCR_CHARS = 5000
#: Languages verified by this project's extraction tests.
_TESTED_LANGUAGES = ("eng",)
OCR_TIMEOUT_SECONDS = 20
_WINDOWS_CANDIDATES = (
    Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Tesseract-OCR" / "tesseract.exe",
    Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"))
    / "Tesseract-OCR"
    / "tesseract.exe",
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Tesseract-OCR" / "tesseract.exe",
)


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


def _tesseract_path() -> str | None:
    """Locate Tesseract without requiring it to be on ``PATH``.

    ``TESSERACT_CMD`` wins, then ``PATH``, then the standard Windows
    installation directories used by the UB-Mannheim installer.
    """
    configured = os.environ.get("TESSERACT_CMD", "").strip()
    if configured and Path(configured).is_file():
        return configured
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in _WINDOWS_CANDIDATES:
        try:
            if candidate.is_file():
                return str(candidate)
        except OSError:
            continue
    return None


def _backend():
    """Return a configured local Tesseract backend, or ``None``."""
    binary = _tesseract_path()
    if binary is None:
        return None
    try:
        import pytesseract  # type: ignore[import-not-found]
    except Exception:
        return None
    pytesseract.pytesseract.tesseract_cmd = binary
    try:
        pytesseract.get_tesseract_version()
    except Exception:
        return None
    return pytesseract


def ocr_engine_available() -> bool:
    return _backend() is not None


def ocr_languages() -> tuple[str, ...]:
    """Return the installed Tesseract languages, or an empty tuple."""
    backend = _backend()
    if backend is None:
        return ()
    try:
        return tuple(sorted(lang for lang in backend.get_languages() if lang != "osd"))
    except Exception:
        return ()


def _clean(text: object) -> str:
    value = str(text or "").replace("\x00", "")
    lines = [" ".join(line.split()) for line in value.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def run_ocr(data: object, language: str = "eng") -> OcrResult:
    """Run local OCR on image bytes without uploading or retaining the image.

    ``pytesseract`` hands the decoded image to the Tesseract binary through a
    short-lived operating-system temporary file and deletes it after the call.
    This project does not keep the image or the extracted text outside the
    caller's result object.
    """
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
            image,
            lang=language,
            output_type=backend.Output.DICT,
            timeout=OCR_TIMEOUT_SECONDS,
        )
        text = _clean(
            backend.image_to_string(
                image, lang=language, timeout=OCR_TIMEOUT_SECONDS
            )
        )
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
