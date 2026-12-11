"""Rule-based scam-pattern indicators for the V3 universal scanner.

These checks are deterministic and independent of the machine-learning model.
They identify *patterns*, never a scam category for a specific message and never
a probability. The universal engine exposes them as evidence alongside — not
merged with — the existing English SMS classifier.

Matching is whole-word/phrase based (see :mod:`scamdetector.textmatch`) so that
short tokens such as ``pin`` or ``upi`` do not match inside unrelated words.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import config
from .textmatch import find_terms

__all__ = [
    "Indicator",
    "INDICATOR_LABELS",
    "detect_indicators",
    "top_indicator_codes",
]

#: Stable identifier -> short human label. The UI and API both use these.
INDICATOR_LABELS = {
    "otp_request": "Requests an OTP, PIN or password",
    "upi_payment": "Pushes a UPI payment or collect request",
    "prize": "Claims a prize, lottery or windfall",
    "investment": "Promises investment or trading returns",
    "job": "Offers a job, task or daily earning scheme",
    "digital_arrest": "Impersonates police, customs or a 'digital arrest'",
    "parcel": "Uses a parcel, courier or delivery pretext",
    "banking_kyc": "Impersonates a bank or KYC process",
    "urgent_payment": "Pressures an urgent payment or transfer",
    "credential_request": "Asks for credentials or account access",
    "link": "Contains a link that needs independent checking",
}

_SEVERITY = {
    "otp_request": "high",
    "upi_payment": "warn",
    "prize": "warn",
    "investment": "warn",
    "job": "warn",
    "digital_arrest": "high",
    "parcel": "warn",
    "banking_kyc": "warn",
    "urgent_payment": "warn",
    "credential_request": "high",
    "link": "info",
}

_OTP_REQUEST_VERBS = (
    "share",
    "send",
    "give",
    "tell",
    "provide",
    "enter",
    "submit",
    "forward",
    "reply with",
    "confirm",
    "verify",
    "type",
    "read out",
)
_NEGATIONS = ("do not", "don't", "never", "without", "no need to", "not required to")

_DIGITAL_ARREST_TERMS = (
    "digital arrest",
    "arrest warrant",
    "money laundering",
    "narcotics",
    "cbi officer",
    "customs officer",
    "cyber police officer",
    "stay on the video call",
    "do not tell anyone",
    "do not tell your family",
    "supreme court notice",
)
_PARCEL_TERMS = (
    "parcel",
    "courier",
    "shipment",
    "consignment",
    "delivery failed",
    "delivery attempt",
    "reschedule delivery",
    "india post",
    "speed post",
)
_PARCEL_TRIGGERS = (
    "customs",
    "duty",
    "fee",
    "charge",
    "pay",
    "payment",
    "address",
    "link",
    "held",
    "seized",
    "blocked",
    "failed",
    "reschedule",
)
_JOB_TERMS = (
    "work from home",
    "part time job",
    "part-time job",
    "earn daily",
    "earn per day",
    "daily payout",
    "registration fee",
    "joining fee",
    "no experience",
    "data entry",
    "like and earn",
    "task based",
    "task-based",
    "review products",
    "telegram job",
    "whatsapp job",
)
_INVESTMENT_TERMS = (
    "guaranteed return",
    "guaranteed returns",
    "guaranteed profit",
    "double your money",
    "investment plan",
    "trading tips",
    "sure shot",
    "risk free",
    "risk-free",
    "portfolio manager",
    "crypto trading",
    "forex trading",
    "signal group",
)
_KYC_TERMS = (
    "kyc",
    "know your customer",
    "account blocked",
    "account suspended",
    "account frozen",
    "account deactivated",
    "net banking",
    "netbanking",
    "debit card",
    "credit card",
    "ifsc",
    "aadhaar linked",
)
_KYC_ACTIONS = (
    "update",
    "verify",
    "complete",
    "renew",
    "submit",
    "link",
    "click",
    "expire",
    "expiring",
    "blocked",
    "suspended",
    "freeze",
    "frozen",
)
_UPI_TERMS = (
    "upi",
    "gpay",
    "google pay",
    "phonepe",
    "paytm",
    "collect request",
    "payment request",
    "scan this qr",
    "scan the qr",
    "vpa",
    "upi id",
)
_PAYMENT_ACTIONS = (
    "pay",
    "payment",
    "transfer",
    "send money",
    "scan",
    "approve",
    "collect",
    "request",
)
_CREDENTIAL_TERMS = (
    "password",
    "login",
    "log in",
    "username",
    "user id",
    "cvv",
    "card number",
    "pin",
    "aadhaar number",
    "pan number",
)
_CREDENTIAL_ACTIONS = (
    "enter",
    "submit",
    "share",
    "send",
    "provide",
    "confirm",
    "update",
    "verify",
)
_URGENT_ACTIONS = (
    "pay",
    "payment",
    "transfer",
    "send money",
    "pay now",
    "click",
    "verify",
    "update",
)
_DEADLINES = (
    "today",
    "tonight",
    "within 24 hours",
    "within 24 hrs",
    "within 2 hours",
    "immediately",
    "last chance",
    "final notice",
    "expires",
    "expiring",
    "urgent",
)
_AMOUNT_RE = re.compile(r"(?:rs\.?|inr|₹)\s?\d[\d,]*", re.IGNORECASE)
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)


def _display_host(value: str) -> str:
    """Return only the host of a link for evidence display.

    The full address may contain tokens, tracking parameters or credentials, so
    rule evidence never reproduces it. The structural URL section presents the
    host and registered domain separately.
    """
    try:
        from urllib.parse import urlsplit

        split = urlsplit(value if "://" in value else "https://" + value)
        return (split.hostname or value)[:120]
    except ValueError:
        return value[:120]


@dataclass(frozen=True)
class Indicator:
    """One deterministic pattern found in submitted text."""

    code: str
    label: str
    detail: str
    evidence: tuple[str, ...] = ()
    severity: str = "info"

    @property
    def source(self) -> str:
        return "rule"


def _evidence(terms: list[str], limit: int = 4) -> tuple[str, ...]:
    seen: list[str] = []
    for term in terms:
        lowered = term.lower()
        if lowered not in seen:
            seen.append(lowered)
        if len(seen) >= limit:
            break
    return tuple(seen)


def _near(text: str, first: list[str], second: list[str], window: int = 60) -> bool:
    """True when a term from *first* appears within *window* chars of *second*."""
    lowered = text.lower()
    for left in first:
        start = 0
        while True:
            index = lowered.find(left, start)
            if index < 0:
                break
            start = index + len(left)
            chunk = lowered[max(0, index - window) : index + len(left) + window]
            if any(term in chunk for term in second):
                return True
    return False


def _requests_sensitive(text: str) -> bool:
    lowered = text.lower()
    sensitive = [term for term in config.OTP_TERMS if term in lowered]
    if not sensitive:
        return False
    for verb in _OTP_REQUEST_VERBS:
        start = 0
        while True:
            index = lowered.find(verb, start)
            if index < 0:
                break
            start = index + len(verb)
            chunk = lowered[max(0, index - 50) : index + len(verb) + 50]
            if not any(term in chunk for term in sensitive):
                continue
            prefix = lowered[max(0, index - 24) : index]
            if any(negation in prefix for negation in _NEGATIONS):
                continue
            return True
    return False


def detect_indicators(text: str) -> tuple[Indicator, ...]:
    """Return rule-based indicators for SMS, WhatsApp, email or OCR text."""
    if not isinstance(text, str) or not text.strip():
        return ()

    found: list[Indicator] = []
    lowered = text.lower()

    if _requests_sensitive(text):
        found.append(
            Indicator(
                "otp_request",
                INDICATOR_LABELS["otp_request"],
                "A request verb appears next to an OTP, PIN, CVV or password. "
                "Genuine organisations do not ask for these.",
                _evidence(
                    [term for term in config.OTP_TERMS if term in lowered]
                    + [verb for verb in _OTP_REQUEST_VERBS if verb in lowered]
                ),
                _SEVERITY["otp_request"],
            )
        )

    if "upi://" in lowered or (
        find_terms(text, _UPI_TERMS) and _near(text, list(_UPI_TERMS), _PAYMENT_ACTIONS)
    ) or ("collect request" in lowered):
        found.append(
            Indicator(
                "upi_payment",
                INDICATOR_LABELS["upi_payment"],
                "Mentions a UPI payment, collect request or QR payment. A collect "
                "request can take money out; check the payee in your own app.",
                _evidence(find_terms(text, _UPI_TERMS) + (["upi://"] if "upi://" in lowered else [])),
                _SEVERITY["upi_payment"],
            )
        )

    prizes = find_terms(text, config.PRIZE_TERMS)
    if prizes and (
        _AMOUNT_RE.search(text)
        or find_terms(text, ("claim", "fee", "processing fee", "link", "whatsapp", "courier"))
    ):
        found.append(
            Indicator(
                "prize",
                INDICATOR_LABELS["prize"],
                "Claims a prize, lottery or windfall and asks you to act to receive it.",
                _evidence(prizes),
                _SEVERITY["prize"],
            )
        )

    investments = find_terms(text, _INVESTMENT_TERMS)
    if investments:
        found.append(
            Indicator(
                "investment",
                INDICATOR_LABELS["investment"],
                "Promises investment, trading or crypto returns. Guaranteed high "
                "returns are a classic fraud pattern.",
                _evidence(investments),
                _SEVERITY["investment"],
            )
        )

    jobs = find_terms(text, _JOB_TERMS)
    if jobs and (
        find_terms(text, ("fee", "registration", "deposit", "pay", "telegram", "whatsapp", "earn"))
        or _AMOUNT_RE.search(text)
    ):
        found.append(
            Indicator(
                "job",
                INDICATOR_LABELS["job"],
                "Offers a job, task or daily earning scheme, often with a fee or "
                "a move to a chat app.",
                _evidence(jobs),
                _SEVERITY["job"],
            )
        )

    arrests = find_terms(text, _DIGITAL_ARREST_TERMS)
    if arrests:
        found.append(
            Indicator(
                "digital_arrest",
                INDICATOR_LABELS["digital_arrest"],
                "Uses police, customs or 'digital arrest' pressure. Real agencies "
                "do not arrest or demand money over a video call.",
                _evidence(arrests),
                _SEVERITY["digital_arrest"],
            )
        )
    elif find_terms(text, ("police", "cbi", "customs")) and find_terms(
        text, ("arrest", "warrant", "case", "notice", "verification")
    ) and find_terms(text, ("pay", "transfer", "fine", "settle", "video call")):
        found.append(
            Indicator(
                "digital_arrest",
                INDICATOR_LABELS["digital_arrest"],
                "Combines a law-enforcement pretext with a payment or video-call "
                "demand. This is a recognised impersonation pattern.",
                ("police/cbi/customs", "arrest/notice", "payment"),
                _SEVERITY["digital_arrest"],
            )
        )

    parcels = find_terms(text, _PARCEL_TERMS)
    if parcels and find_terms(text, _PARCEL_TRIGGERS):
        found.append(
            Indicator(
                "parcel",
                INDICATOR_LABELS["parcel"],
                "Uses a parcel, courier or delivery problem as the reason to pay "
                "or click. Track shipments only in the official app.",
                _evidence(parcels + find_terms(text, _PARCEL_TRIGGERS)),
                _SEVERITY["parcel"],
            )
        )

    kyc = find_terms(text, _KYC_TERMS)
    if kyc and (find_terms(text, _KYC_ACTIONS) or find_terms(text, ("bank", "sbi", "hdfc", "icici", "axis"))):
        found.append(
            Indicator(
                "banking_kyc",
                INDICATOR_LABELS["banking_kyc"],
                "Impersonates a bank or KYC process and asks you to update, verify "
                "or unblock something.",
                _evidence(kyc + find_terms(text, _KYC_ACTIONS)),
                _SEVERITY["banking_kyc"],
            )
        )

    urgency = find_terms(text, config.URGENCY_TERMS + _DEADLINES)
    if urgency and (
        find_terms(text, _URGENT_ACTIONS) or _AMOUNT_RE.search(text)
    ):
        found.append(
            Indicator(
                "urgent_payment",
                INDICATOR_LABELS["urgent_payment"],
                "Combines time pressure with a payment, transfer or click request.",
                _evidence(urgency),
                _SEVERITY["urgent_payment"],
            )
        )

    credentials = find_terms(text, _CREDENTIAL_TERMS)
    if credentials and find_terms(text, _CREDENTIAL_ACTIONS) and not _requests_sensitive(text):
        found.append(
            Indicator(
                "credential_request",
                INDICATOR_LABELS["credential_request"],
                "Asks you to enter or share account credentials. Never enter them "
                "after following a link in a message.",
                _evidence(credentials + find_terms(text, _CREDENTIAL_ACTIONS)),
                _SEVERITY["credential_request"],
            )
        )

    urls = _URL_RE.findall(text)
    if urls:
        found.append(
            Indicator(
                "link",
                INDICATOR_LABELS["link"],
                "Contains a web link. The link is never opened by this project; "
                "check the domain independently.",
                (_display_host(urls[0]),),
                _SEVERITY["link"],
            )
        )

    # Stable order for deterministic tests and UI.
    order = list(INDICATOR_LABELS)
    found.sort(key=lambda item: order.index(item.code) if item.code in order else 99)
    return tuple(found)


def top_indicator_codes(indicators: tuple[Indicator, ...], limit: int = 5) -> tuple[str, ...]:
    """Return the most relevant indicator codes, highest severity first."""
    rank = {"high": 0, "warn": 1, "info": 2}
    ordered = sorted(indicators, key=lambda item: rank.get(item.severity, 3))
    return tuple(item.code for item in ordered[:limit])
