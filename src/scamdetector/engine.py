"""Unified, channel-aware analysis engine for CyberGuardian V3.

The engine deliberately keeps every layer separate:

* the existing English SMS model is applied **only** to SMS text, where it was
  trained and evaluated;
* WhatsApp, e-mail, OCR and QR inputs receive deterministic indicators, URL
  structure analysis and guidance, but never an invented "universal probability";
* every external reputation call needs explicit consent and configuration;
* images and decoded QR payloads stay in memory.

There is no single fraud score in this module. ``Uncertainty`` is a qualitative
statement about the evidence, not a probability.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import awareness, config, guidance, incident
from .explain import Signal, detect_signals
from .images import ImageValidationError
from .indicators import INDICATOR_LABELS, Indicator, detect_indicators
from .ocr import OcrResult, run_ocr
from .predict import MessageValidationError, PredictionResult
from .qr import QrResult, decode_qr, from_payload
from .reputation import ReputationResult, check_reputation
from .service import Analysis, analyze_message
from .urls import UrlReport, analyze_url, extract_urls, is_probably_url

__all__ = [
    "KINDS",
    "Evidence",
    "Uncertainty",
    "UniversalAnalysis",
    "InputValidationError",
    "analyze_input",
    "analyze_qr_payload",
    "serialize_analysis",
]

KINDS = ("sms", "whatsapp", "email", "url", "screenshot", "qr")

_KIND_LABELS = {
    "sms": "SMS",
    "whatsapp": "WhatsApp text",
    "email": "Email text",
    "url": "Web address",
    "screenshot": "Screenshot",
    "qr": "QR payload",
}

_MAX_URLS = 5
_MAX_REPUTATION_CHECKS = 3
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

_INDICATOR_TO_TOPIC = {
    "otp_request": "otp",
    "upi_payment": "upi",
    "prize": "lottery",
    "job": "fake_jobs",
    "investment": "investment",
    "link": "phishing",
    "banking_kyc": "banking",
    "digital_arrest": "banking",
}


class InputValidationError(ValueError):
    """Raised when an input cannot be analysed at all."""


@dataclass(frozen=True)
class Evidence:
    source: str  # rule | url | model | qr | ocr
    label: str
    detail: str
    severity: str = "info"


@dataclass(frozen=True)
class Uncertainty:
    level: str  # low | moderate | high | very_high
    reasons: tuple[str, ...]

    @property
    def summary(self) -> str:
        return {
            "low": "Relatively contained evidence, still not proof.",
            "moderate": "Useful evidence with known model limits.",
            "high": "Limited evidence; do not treat this as a verdict.",
            "very_high": "Very little reliable evidence for this input.",
        }.get(self.level, "Evidence is limited.")


@dataclass(frozen=True)
class UniversalAnalysis:
    kind: str
    status: str  # complete | partial | manual_required | invalid
    source_label: str
    text: str = ""
    model: PredictionResult | None = None
    model_applicability: str = "not_applicable"
    model_note: str = ""
    sms_analysis: Analysis | None = None
    indicators: tuple[Indicator, ...] = ()
    signals: tuple[Signal, ...] = ()
    categories: tuple[awareness.Category, ...] = ()
    url_reports: tuple[UrlReport, ...] = ()
    qr: QrResult | None = None
    ocr: OcrResult | None = None
    reputation: tuple[ReputationResult, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    uncertainty: Uncertainty = field(
        default_factory=lambda: Uncertainty("high", ("No evidence was collected.",))
    )
    safety_actions: tuple[str, ...] = ()
    awareness_links: tuple[tuple[str, str], ...] = ()
    limitations: tuple[str, ...] = ()
    note: str = ""

    @property
    def has_model(self) -> bool:
        return self.model is not None


def _clean(value: object, limit: int = 5000) -> str:
    return _CONTROL_RE.sub("", str(value or ""))[:limit].strip()


def _indicator_evidence(indicators: tuple[Indicator, ...]) -> list[Evidence]:
    return [
        Evidence(
            "rule",
            indicator.label,
            indicator.detail
            + (f" Matched: {', '.join(indicator.evidence[:4])}." if indicator.evidence else ""),
            indicator.severity,
        )
        for indicator in indicators
    ]


def _url_evidence(reports: tuple[UrlReport, ...]) -> list[Evidence]:
    evidence: list[Evidence] = []
    for report in reports:
        for finding in report.findings:
            evidence.append(
                Evidence(
                    "url",
                    finding.label,
                    f"{finding.detail} Host: {report.host or 'unknown'}; "
                    f"registered domain: {report.registered_domain or 'unknown'}.",
                    finding.severity,
                )
            )
    return evidence


def _categories_for_indicators(
    indicators: tuple[Indicator, ...], text: str, limit: int = 3
) -> tuple[awareness.Category, ...]:
    topics: list[str] = []
    for indicator in indicators:
        topic = _INDICATOR_TO_TOPIC.get(indicator.code)
        if topic and topic not in topics:
            topics.append(topic)
    if not topics and text:
        topics = guidance.related_category_ids([], text, limit=limit)
    try:
        content = awareness.load_awareness("en")
    except awareness.ContentError:
        return ()
    by_id = {category.id: category for category in content.categories}
    return tuple(by_id[item] for item in topics[:limit] if item in by_id)


def _safety_actions(indicators: tuple[Indicator, ...], kind: str, money_risk: bool = False) -> tuple[str, ...]:
    codes = {indicator.code for indicator in indicators}
    actions: list[str] = []
    if "otp_request" in codes or "credential_request" in codes:
        actions.append("Do not share the OTP, PIN, password or any account access code with anyone.")
    if "upi_payment" in codes:
        actions.append("Do not approve a UPI collect request or scan a QR code to receive money.")
    if "link" in codes or kind == "url":
        actions.append("Do not open the link. Use the organisation's official app or type its known address.")
    if "digital_arrest" in codes:
        actions.append("Disconnect any police/customs video call. Real agencies do not demand money or secrecy.")
    if "prize" in codes or "job" in codes or "investment" in codes:
        actions.append("Do not pay a fee, deposit or 'release charge' to receive a prize, job or payout.")
    if "banking_kyc" in codes:
        actions.append("Open your bank's official app or call the number on your card; do not use the message's link.")
    actions.append("Verify the sender through an official channel you already trust.")
    if money_risk:
        actions.append("If money has already moved, call 1930 and inform your bank immediately.")
    return tuple(dict.fromkeys(actions))


def _awareness_links(categories: tuple[awareness.Category, ...]) -> tuple[tuple[str, str], ...]:
    links: list[tuple[str, str]] = [
        ("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/"),
        ("National cyber-fraud helpline 1930", "tel:1930"),
    ]
    for category in categories:
        links.append((f"Cyber awareness: {category.title}", f"?page=protection#cat-{category.id}"))
    return tuple(dict.fromkeys(links))


_LIMITS = (
    "Only the SMS model has been trained and evaluated; WhatsApp, e-mail, OCR and QR inputs do not receive a validated fraud probability.",
    "Rule indicators and URL structure checks are patterns, not proof that a message or site is fraudulent.",
    "HTTPS and the presence of a padlock do not prove that a site is trustworthy.",
    "A QR payee name is self-declared and is not verified by this project.",
    "Screenshots and QR payloads are processed in memory and are never stored by this code.",
    "External reputation is used only with explicit consent and a configured provider; otherwise it is not checked.",
)


def _model_note(kind: str) -> tuple[str, str]:
    if kind == "sms":
        return (
            "sms_model_applies",
            "The English SMS classifier was trained and evaluated for SMS. The score is uncalibrated and is not a probability.",
        )
    if kind == "whatsapp":
        return (
            "not_validated",
            "The SMS classifier is not validated on WhatsApp text, so no model score is shown. Only independent rules and URL structure are reported.",
        )
    if kind == "email":
        return (
            "not_validated",
            "The SMS classifier is not validated on email text, so no model score is shown. Only independent rules and URL structure are reported.",
        )
    return ("not_applicable", "No machine-learning model applies to this input.")


def _text_analysis(kind: str, text: str) -> tuple[Analysis | None, PredictionResult | None, tuple[Signal, ...], str, str]:
    """Run the shared SMS service only for SMS; rules only for other channels."""
    applicability, note = _model_note(kind)
    if kind == "sms":
        try:
            analysis = analyze_message(text)
        except MessageValidationError as exc:
            raise InputValidationError(str(exc)) from exc
        return analysis, analysis.prediction, analysis.signals, applicability, note
    signals = tuple(detect_signals(text))
    return None, None, signals, applicability, note


def _base_result(
    *,
    kind: str,
    status: str,
    text: str,
    indicators: tuple[Indicator, ...],
    signals: tuple[Signal, ...],
    model: PredictionResult | None,
    applicability: str,
    model_note: str,
    sms_analysis: Analysis | None,
    url_reports: tuple[UrlReport, ...] = (),
    qr: QrResult | None = None,
    ocr: OcrResult | None = None,
    reputation: tuple[ReputationResult, ...] = (),
    reasons: tuple[str, ...],
    uncertainty_level: str,
    note: str = "",
) -> UniversalAnalysis:
    categories = _categories_for_indicators(indicators, text)
    evidence = tuple(_indicator_evidence(indicators) + _url_evidence(url_reports))
    if model is not None:
        evidence += (
            Evidence(
                "model",
                "English SMS classifier",
                f"Raw model score {model.raw_score:.4f}; threshold {model.threshold:.2f}. "
                "Display-only, uncalibrated and not a probability.",
                "warn" if model.flagged else "info",
            ),
        )
    if qr is not None and qr.upi is not None:
        evidence += tuple(
            Evidence("qr", "UPI field warning", warning, "high")
            for warning in qr.upi.warnings
        )
    if ocr is not None and ocr.has_text:
        evidence += (
            Evidence(
                "ocr",
                "Extracted text",
                "Text was extracted locally from the screenshot; review it for OCR errors before relying on it.",
                "info",
            ),
        )

    return UniversalAnalysis(
        kind=kind,
        status=status,
        source_label=_KIND_LABELS[kind],
        text=_clean(text, config.MAX_MESSAGE_CHARS),
        model=model,
        model_applicability=applicability,
        model_note=model_note,
        sms_analysis=sms_analysis,
        indicators=indicators,
        signals=signals,
        categories=categories,
        url_reports=url_reports,
        qr=qr,
        ocr=ocr,
        reputation=reputation,
        evidence=evidence,
        uncertainty=Uncertainty(uncertainty_level, reasons),
        safety_actions=_safety_actions(
            indicators, kind, money_risk=any(item.severity == "high" for item in indicators)
        ),
        awareness_links=_awareness_links(categories),
        limitations=_LIMITS,
        note=note,
    )


def _analyse_text_kind(kind: str, text: object) -> UniversalAnalysis:
    cleaned = _clean(text)
    if not cleaned:
        raise InputValidationError("Enter text to analyse.")
    if len(cleaned) > config.MAX_MESSAGE_CHARS:
        raise InputValidationError(
            f"Text is {len(cleaned):,} characters; the limit is {config.MAX_MESSAGE_CHARS:,}."
        )
    analysis, model, signals, applicability, model_note = _text_analysis(kind, cleaned)
    indicators = detect_indicators(cleaned)
    reports = tuple(analyze_url(url) for url in extract_urls(cleaned, limit=_MAX_URLS))

    reasons = [
        "Rule indicators are deterministic and independent of the model.",
    ]
    if kind == "sms":
        reasons.append(
            "The English SMS model was evaluated on a 2011 corpus; modern Indian scam wording may not appear in it."
        )
        level = "moderate"
    else:
        reasons.append(
            f"The SMS model is not validated for {_KIND_LABELS[kind]}, so it was not applied."
        )
        level = "high"
    if reports:
        reasons.append("URL findings are structural only; no page was fetched and no reputation check was run.")
    if analysis is not None and analysis.status != "scored":
        level = "very_high"
        reasons.append(analysis.reason or "The message was not scored by the SMS model.")

    status = "complete" if kind == "sms" and analysis is not None and analysis.scored else "partial"
    return _base_result(
        kind=kind,
        status=status,
        text=cleaned,
        indicators=indicators,
        signals=signals,
        model=model,
        applicability=applicability,
        model_note=model_note,
        sms_analysis=analysis,
        url_reports=reports,
        reasons=tuple(reasons),
        uncertainty_level=level,
        note=(
            "No single fraud probability is produced. Model output, rules and URL "
            "structure are separate evidence."
        ),
    )


def _analyse_url(text: object, *, consent: bool) -> UniversalAnalysis:
    cleaned = _clean(text, 4096)
    if not cleaned:
        raise InputValidationError("Enter a web address to inspect.")
    candidates = list(extract_urls(cleaned, limit=_MAX_URLS))
    if not candidates and is_probably_url(cleaned):
        candidates = [cleaned]
    if not candidates:
        raise InputValidationError("No web address was found in the input.")

    reports = tuple(analyze_url(candidate) for candidate in candidates)
    indicators = detect_indicators(cleaned)
    reputation: list[ReputationResult] = []
    for report in reports[:_MAX_REPUTATION_CHECKS]:
        target = report.normalized or report.input
        reputation.append(check_reputation(target, consent=consent))

    reasons = [
        "The URL was parsed as text. This project did not fetch it, resolve DNS or follow redirects.",
        "Structural findings are warning signs, not a reputation verdict.",
    ]
    if consent:
        reasons.append("An external reputation check was requested with explicit consent.")
    else:
        reasons.append("Structural analysis only — reputation not checked.")
    level = "high"
    if any(report.valid and not report.high_severity for report in reports):
        level = "moderate"

    return _base_result(
        kind="url",
        status="complete" if any(report.valid for report in reports) else "invalid",
        text=cleaned,
        indicators=indicators,
        signals=(),
        model=None,
        applicability="not_applicable",
        model_note="No machine-learning model applies to URL structure.",
        sms_analysis=None,
        url_reports=reports,
        reputation=tuple(reputation),
        reasons=tuple(reasons),
        uncertainty_level=level,
        note="Structural analysis only — reputation not checked unless explicitly consented and configured.",
    )


def _analyse_qr_result(result: QrResult, *, consent: bool) -> UniversalAnalysis:
    """Analyse an already-decoded QR payload without opening it."""
    if not result.decoded:
        return _base_result(
            kind="qr",
            status="manual_required",
            text="",
            indicators=(),
            signals=(),
            model=None,
            applicability="not_applicable",
            model_note="No QR payload was decoded.",
            sms_analysis=None,
            qr=result,
            reasons=(result.note,),
            uncertainty_level="very_high",
            note=result.note,
        )

    payload = result.payload
    indicators = detect_indicators(payload)
    reports: tuple[UrlReport, ...] = ()
    if result.payload_kind == "url":
        reports = (analyze_url(payload),)
    reputation: tuple[ReputationResult, ...] = ()
    if result.payload_kind == "url" and consent:
        reputation = (check_reputation(payload, consent=True),)
    reasons = [
        "The QR payload was decoded locally and shown as inert text.",
        "The project did not open the payload, follow a link or initiate a payment.",
    ]
    if result.payload_kind == "upi":
        reasons.append("UPI fields were parsed only; the payee and request are not verified.")
    if consent and result.payload_kind != "url":
        reasons.append(
            "Reputation checks apply only to web URLs, so none was made for this payload."
        )
    return _base_result(
        kind="qr",
        status="complete",
        text=payload,
        indicators=indicators,
        signals=(),
        model=None,
        applicability="not_applicable",
        model_note="No machine-learning model applies to QR payloads.",
        sms_analysis=None,
        url_reports=reports,
        qr=result,
        reputation=reputation,
        reasons=tuple(reasons),
        uncertainty_level="high",
        note="A QR code can point anywhere. Verify the destination in an official app.",
    )


def analyze_qr_payload(
    payload: object, *, consent_reputation: bool = False
) -> UniversalAnalysis:
    """Analyse a QR payload decoded by a browser or another trusted client.

    This keeps image decoding on the device while preserving the server-side
    UPI field parsing and warning rules. The payload is still never opened.
    """
    if not isinstance(consent_reputation, bool):
        raise InputValidationError("Options must be true or false.")
    if not isinstance(payload, str):
        raise InputValidationError("The QR payload must be text.")
    cleaned = payload.strip()
    if not cleaned:
        raise InputValidationError("The QR payload is empty.")
    if len(cleaned) > config.MAX_MESSAGE_CHARS:
        raise InputValidationError(
            f"The QR payload exceeds {config.MAX_MESSAGE_CHARS} characters."
        )
    result = from_payload(cleaned, decoder="browser")
    if result.status != "ok":
        raise InputValidationError(result.note)
    return _analyse_qr_result(result, consent=consent_reputation)


def _analyse_image(kind: str, image: object, *, consent: bool, assume_sms: bool) -> UniversalAnalysis:
    if not isinstance(image, (bytes, bytearray)) or not image:
        raise InputValidationError("Upload a PNG, JPEG or WEBP image.")

    if kind == "qr":
        result = decode_qr(image)
        if result.status == "invalid":
            raise InputValidationError(result.note)
        if result.status == "unavailable":
            return _base_result(
                kind="qr",
                status="manual_required",
                text="",
                indicators=(),
                signals=(),
                model=None,
                applicability="not_applicable",
                model_note="No QR decoder is installed; no model was applied.",
                sms_analysis=None,
                qr=result,
                reasons=(result.note,),
                uncertainty_level="very_high",
                note="Paste the QR payload manually or install a local decoder.",
            )
        if result.status == "no_code":
            return _base_result(
                kind="qr",
                status="partial",
                text="",
                indicators=(),
                signals=(),
                model=None,
                applicability="not_applicable",
                model_note="No QR payload was decoded.",
                sms_analysis=None,
                qr=result,
                reasons=(result.note,),
                uncertainty_level="very_high",
                note=result.note,
            )

        payload = result.payload
        return _analyse_qr_result(result, consent=consent)

    ocr = run_ocr(image)
    if ocr.status == "invalid":
        raise InputValidationError(ocr.note)
    if ocr.status == "unavailable":
        return _base_result(
            kind="screenshot",
            status="manual_required",
            text="",
            indicators=(),
            signals=(),
            model=None,
            applicability="not_applicable",
            model_note="OCR was not available; no model was applied.",
            sms_analysis=None,
            ocr=ocr,
            reasons=(ocr.note,),
            uncertainty_level="very_high",
            note="Paste the visible text into the message scanner to continue.",
        )
    if not ocr.has_text:
        return _base_result(
            kind="screenshot",
            status="manual_required",
            text="",
            indicators=(),
            signals=(),
            model=None,
            applicability="not_applicable",
            model_note="No text was extracted; no model was applied.",
            sms_analysis=None,
            ocr=ocr,
            reasons=(ocr.note,),
            uncertainty_level="very_high",
            note=ocr.note,
        )

    analysis, model, signals, applicability, model_note = _text_analysis(
        "sms" if assume_sms else "screenshot", ocr.text
    )
    indicators = detect_indicators(ocr.text)
    reports = tuple(analyze_url(url) for url in extract_urls(ocr.text, limit=_MAX_URLS))
    reasons = [
        "Text was extracted locally from an image; OCR can misread digits, links and names.",
        "Review and correct the extracted text before acting on it.",
    ]
    if not assume_sms:
        reasons.append(
            "The screenshot channel is unknown, so the SMS model was not applied."
        )
        level = "high"
    else:
        reasons.append(
            "You chose to treat the extracted text as SMS. The SMS model was applied with its normal limits."
        )
        level = "moderate"
    if reports:
        reasons.append("URL findings are structural only; no page was fetched.")
    return _base_result(
        kind="screenshot",
        status="complete" if assume_sms and analysis is not None and analysis.scored else "partial",
        text=ocr.text,
        indicators=indicators,
        signals=signals,
        model=model,
        applicability=applicability,
        model_note=model_note,
        sms_analysis=analysis,
        url_reports=reports,
        ocr=ocr,
        reasons=tuple(reasons),
        uncertainty_level=level,
        note=(
            "Review the extracted text for OCR errors. No image is stored or sent "
            "to a cloud OCR service."
        ),
    )


def analyze_input(
    kind: object,
    *,
    text: object = "",
    image: object = None,
    consent_reputation: bool = False,
    assume_sms: bool = False,
) -> UniversalAnalysis:
    """Analyse one input across all V3 channels.

    ``consent_reputation`` must be explicitly true before any external reputation
    request is made. It is ignored for non-URL inputs.
    """
    if not isinstance(kind, str) or kind not in KINDS:
        raise InputValidationError("Choose one of: " + ", ".join(KINDS) + ".")
    if not isinstance(consent_reputation, bool) or not isinstance(assume_sms, bool):
        raise InputValidationError("Options must be true or false.")

    if kind in {"sms", "whatsapp", "email"}:
        return _analyse_text_kind(kind, text)
    if kind == "url":
        return _analyse_url(text, consent=consent_reputation)
    if kind in {"screenshot", "qr"}:
        return _analyse_image(kind, image, consent=consent_reputation, assume_sms=assume_sms)
    raise InputValidationError("Unsupported input type.")


def _url_payload(report: UrlReport, *, include_text: bool = False) -> dict:
    """Serialise one structural report.

    The full submitted address is omitted unless ``include_text`` is set, so a
    default API response never echoes the raw URL back into logs or clients that
    did not explicitly ask for it. The host, registered domain and findings —
    the parts needed to explain the result — are always included.
    """
    return {
        "input": report.input if include_text else None,
        "normalized": report.normalized if include_text else None,
        "valid": report.valid,
        "scheme": report.scheme,
        "host": report.host,
        "registered_domain": report.registered_domain,
        "port": report.port,
        "path": report.path,
        "status": report.status,
        "is_shortened": report.is_shortened,
        "is_ip": report.is_ip,
        "has_credentials": report.has_credentials,
        "note": report.note,
        "findings": [
            {
                "code": item.code,
                "label": item.label,
                "detail": item.detail,
                "severity": item.severity,
            }
            for item in report.findings
        ],
    }


def serialize_analysis(result: UniversalAnalysis, *, include_text: bool = False) -> dict:
    """Serialise a universal result without logs or hidden raw content.

    ``include_text`` is used only by the local UI to show OCR text for correction.
    The HTTP API leaves it off for messages and URLs.
    """
    model = None
    if result.model is not None:
        model = {
            "label": result.model.label,
            "flagged": result.model.flagged,
            "raw_score": result.model.raw_score,
            "threshold": result.model.threshold,
            "message_length": result.model.message_length,
            "top_positive": [
                {"term": item.term, "weight": item.weight}
                for item in result.model.top_positive
            ],
            "top_negative": [
                {"term": item.term, "weight": item.weight}
                for item in result.model.top_negative
            ],
        }

    qr = None
    if result.qr is not None:
        qr = {
            "status": result.qr.status,
            "payload_kind": result.qr.payload_kind,
            "payload": result.qr.payload,
            "decoder": result.qr.decoder,
            "note": result.qr.note,
            "upi": None
            if result.qr.upi is None
            else {
                "payee_address": result.qr.upi.payee_address,
                "payee_name": result.qr.upi.payee_name,
                "amount": result.qr.upi.amount,
                "currency": result.qr.upi.currency,
                "transaction_note": result.qr.upi.transaction_note,
                "transaction_ref": result.qr.upi.transaction_ref,
                "merchant_code": result.qr.upi.merchant_code,
                "mode": result.qr.upi.mode,
                "warnings": list(result.qr.upi.warnings),
            },
        }

    ocr = None
    if result.ocr is not None:
        ocr = {
            "status": result.ocr.status,
            "engine": result.ocr.engine,
            "languages": list(result.ocr.languages),
            "confidence": result.ocr.confidence,
            "note": result.ocr.note,
            "width": result.ocr.width,
            "height": result.ocr.height,
            "text": result.ocr.text if include_text else None,
        }

    payload = {
        "kind": result.kind,
        "source_label": result.source_label,
        "status": result.status,
        "model_applicability": result.model_applicability,
        "model_note": result.model_note,
        "model": model,
        "indicators": [
            {
                "code": item.code,
                "label": item.label,
                "detail": item.detail,
                "evidence": list(item.evidence),
                "severity": item.severity,
                "source": item.source,
            }
            for item in result.indicators
        ],
        "signals": [
            {"code": item.code, "label": item.label, "detail": item.detail}
            for item in result.signals
        ],
        "categories": [
            {
                "id": category.id,
                "title": category.title,
                "summary": category.summary,
            }
            for category in result.categories
        ],
        "urls": [_url_payload(report, include_text=include_text) for report in result.url_reports],
        "qr": qr,
        "ocr": ocr,
        "reputation": [
            {
                "status": item.status,
                "provider": item.provider,
                "verdict": item.verdict,
                "detail": item.detail,
                "checked_at": item.checked_at,
            }
            for item in result.reputation
        ],
        "evidence": [
            {
                "source": item.source,
                "label": item.label,
                "detail": item.detail,
                "severity": item.severity,
            }
            for item in result.evidence
        ],
        "uncertainty": {
            "level": result.uncertainty.level,
            "summary": result.uncertainty.summary,
            "reasons": list(result.uncertainty.reasons),
        },
        "safety_actions": list(result.safety_actions),
        "awareness_links": [
            {"label": label, "href": href} for label, href in result.awareness_links
        ],
        "limitations": list(result.limitations),
        "note": result.note,
        "official_resources": [
            {"name": resource.name, "url": resource.url, "phone": resource.phone, "note": resource.note}
            for resource in incident.RESOURCES[:2]
        ],
    }
    if include_text:
        payload["text"] = result.text
    return payload
