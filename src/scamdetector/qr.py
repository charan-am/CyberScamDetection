"""Optional local QR decoding and conservative UPI payload parsing.

The decoder uses a locally installed ``pyzbar``/``zbar`` or OpenCV when present.
It never opens the decoded payload, never follows a link and never initiates a
payment. A decoded payee name is self-declared data inside the QR; it is not a
statement that the recipient is legitimate.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

from .images import ImageValidationError, validate_image_bytes

__all__ = [
    "QrResult",
    "UpiPayload",
    "MAX_QR_PAYLOAD_CHARS",
    "decode_qr",
    "decoder_available",
    "from_payload",
    "parse_upi_payload",
]

MAX_QR_PAYLOAD_CHARS = 2000
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_VPA_RE = re.compile(r"^[A-Za-z0-9._-]{2,256}@[A-Za-z0-9.-]{2,64}$")
_AMOUNT_RE = re.compile(r"^\d{1,9}(?:\.\d{1,2})?$")


@dataclass(frozen=True)
class UpiPayload:
    """Parsed fields from a ``upi://pay`` QR payload.

    Parsing is not validation of the payee, the bank or the request.
    """

    payee_address: str
    payee_name: str
    amount: str
    currency: str
    transaction_note: str
    transaction_ref: str
    merchant_code: str
    mode: str
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class QrResult:
    status: str  # ok | no_code | unavailable | invalid
    payload: str = ""
    payload_kind: str = ""  # upi | url | text | other
    decoder: str = "none"
    upi: UpiPayload | None = None
    note: str = ""

    @property
    def decoded(self) -> bool:
        return self.status == "ok" and bool(self.payload)


def _clean_payload(payload: object) -> str:
    text = _CONTROL_RE.sub("", str(payload or ""))
    return text[:MAX_QR_PAYLOAD_CHARS].strip()


def _decode_with_pyzbar(image) -> tuple[str, str]:
    try:
        from pyzbar.pyzbar import decode as zbar_decode  # type: ignore[import-not-found]
    except Exception:
        return "", ""
    try:
        results = zbar_decode(image)
    except Exception:
        return "", ""
    for result in results:
        try:
            payload = result.data.decode("utf-8", errors="replace")
        except Exception:
            continue
        payload = _clean_payload(payload)
        if payload:
            return payload, "pyzbar"
    return "", "pyzbar"


def _decode_with_opencv(image) -> tuple[str, str]:
    try:
        import cv2  # type: ignore[import-not-found]
        import numpy as np  # type: ignore[import-not-found]
    except Exception:
        return "", ""
    try:
        array = np.asarray(image)
        detector = cv2.QRCodeDetector()
        payload, _points, _straight = detector.detectAndDecode(array)
    except Exception:
        return "", ""
    payload = _clean_payload(payload)
    return (payload, "opencv") if payload else ("", "opencv")


def decoder_available() -> bool:
    try:
        import pyzbar  # type: ignore[import-not-found]  # noqa: F401

        return True
    except Exception:
        pass
    try:
        import cv2  # type: ignore[import-not-found]  # noqa: F401

        return True
    except Exception:
        return False


def parse_upi_payload(payload: str) -> UpiPayload | None:
    """Parse a ``upi://pay?...`` payload without any verification or payment."""
    text = _clean_payload(payload)
    if not text.lower().startswith("upi://"):
        return None
    try:
        split = urlsplit(text)
    except ValueError:
        return None
    if split.scheme.lower() != "upi" or (split.netloc or "").lower() != "pay":
        return None
    fields = parse_qs(split.query, keep_blank_values=True, max_num_fields=40)

    def first(name: str) -> str:
        values = fields.get(name) or [""]
        return _clean_payload(values[0])[:200]

    warnings: list[str] = []
    payee = first("pa")
    name = first("pn")
    amount = first("am")
    currency = first("cu").upper()
    note = first("tn")
    reference = first("tr")
    merchant = first("mc")
    mode = first("mode")

    if payee and not _VPA_RE.match(payee):
        warnings.append(
            "The payee address does not look like a standard UPI ID. Treat it as suspicious."
        )
    if not payee:
        warnings.append("The QR payload has no payee address (pa field).")
    if amount and not _AMOUNT_RE.match(amount):
        warnings.append("The amount field is not a simple rupee value; do not continue.")
    if currency and currency != "INR":
        warnings.append(f"The currency field is {currency!r}, not INR.")
    if mode in {"02", "2"}:
        warnings.append(
            "This may be a collect-style request. Approving it can take money out; "
            "never approve a request you did not create."
        )
    warnings.append(
        "A payee name inside a QR code is self-declared and is not verified by this project."
    )
    warnings.append(
        "This project does not initiate, approve or validate any payment."
    )

    return UpiPayload(
        payee_address=payee,
        payee_name=name,
        amount=amount,
        currency=currency,
        transaction_note=note,
        transaction_ref=reference,
        merchant_code=merchant,
        mode=mode,
        warnings=tuple(warnings),
    )


def _kind(payload: str) -> str:
    lowered = payload.strip().lower()
    if lowered.startswith("upi://"):
        return "upi"
    if lowered.startswith(("http://", "https://", "www.")):
        return "url"
    if re.match(r"^[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+(?::\d+)?(?:/.*)?$", payload.strip()):
        return "url"
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", payload.strip()):
        return "other"
    if payload.strip():
        return "text"
    return "other"


def from_payload(payload: object, *, decoder: str = "browser") -> QrResult:
    """Build a QR result from a payload decoded elsewhere (for example jsQR).

    The payload is cleaned, bounded and classified exactly like a server-side
    decode. It is still inert text: this function never opens a link or starts a
    payment.
    """
    text = _clean_payload(payload)
    if not text:
        return QrResult("invalid", note="The decoded QR payload was empty.")
    kind = _kind(text)
    upi = parse_upi_payload(text) if kind == "upi" else None
    return QrResult(
        status="ok",
        payload=text,
        payload_kind=kind,
        decoder=decoder,
        upi=upi,
        note=(
            "Decoded in your browser and shown as inert text. The payload was not "
            "opened, and a QR code can point anywhere."
        ),
    )


def decode_qr(data: object) -> QrResult:
    """Decode one QR image locally. The payload is returned as inert text."""
    try:
        _info, image = validate_image_bytes(data)
    except ImageValidationError as exc:
        return QrResult("invalid", note=str(exc))

    payload, decoder = _decode_with_pyzbar(image)
    if not payload:
        payload, decoder = _decode_with_opencv(image)

    if not payload:
        if not decoder_available():
            return QrResult(
                "unavailable",
                note=(
                    "No local QR decoder is installed. Install pyzbar (with the "
                    "zbar shared library) or opencv-python-headless, or type the "
                    "QR payload manually. Nothing was uploaded."
                ),
            )
        return QrResult(
            "no_code",
            decoder=decoder,
            note="No QR code was found. Try a tighter, brighter crop.",
        )

    kind = _kind(payload)
    upi = parse_upi_payload(payload) if kind == "upi" else None
    return QrResult(
        status="ok",
        payload=payload,
        payload_kind=kind,
        decoder=decoder,
        upi=upi,
        note=(
            "Decoded locally. The payload is shown as inert text and was not "
            "opened. A QR code can point anywhere; verify the destination in an "
            "official app."
        ),
    )
