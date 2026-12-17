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
    "LANGUAGE_COVERAGE",
    "detect_indicators",
    "top_indicator_codes",
]

#: Stable identifier -> short human label. The UI and API both use these.
#: New codes are appended in display order; the final sort uses this order.
INDICATOR_LABELS = {
    "otp_request": "Requests an OTP, PIN or password",
    "upi_payment": "Pushes a UPI payment or collect request",
    "qr_request": "Asks you to scan a QR code to receive or verify something",
    "prize": "Claims a prize, lottery or windfall",
    "investment": "Promises investment or trading returns",
    "job": "Offers a job, task or daily earning scheme",
    "digital_arrest": "Impersonates police, customs or a 'digital arrest'",
    "parcel": "Uses a parcel, courier or delivery pretext",
    "banking_kyc": "Impersonates a bank or KYC process",
    "customer_care": "Impersonates customer care, support or a helpline",
    "loan": "Offers a pre-approved, instant or fee-based loan",
    "marketplace": "Uses a marketplace sale, buyer or courier pretext",
    "government_scheme": "Impersonates a government scheme or subsidy",
    "romance_emergency": "Uses a relationship or emergency-money pretext",
    "urgent_payment": "Pressures an urgent payment or transfer",
    "credential_request": "Asks for credentials or account access",
    "advance_fee": "Asks for an advance, processing or release fee",
    "money_amount": "Attaches a specific amount to the request",
    "link": "Contains a link that needs independent checking",
}

_SEVERITY = {
    "otp_request": "high",
    "upi_payment": "warn",
    "qr_request": "warn",
    "prize": "warn",
    "investment": "warn",
    "job": "warn",
    "digital_arrest": "high",
    "parcel": "warn",
    "banking_kyc": "warn",
    "customer_care": "warn",
    "loan": "warn",
    "marketplace": "warn",
    "government_scheme": "warn",
    "romance_emergency": "warn",
    "urgent_payment": "warn",
    "credential_request": "high",
    "advance_fee": "high",
    "money_amount": "warn",
    "link": "info",
}

#: What the language coverage actually is. English rules have positive and
#: negative tests; the other languages are keyword hints only. This dict is
#: rendered in the website and API so the distinction is visible, not hidden.
LANGUAGE_COVERAGE = {
    "en": {
        "label": "English",
        "status": "reviewed_rules",
        "note": "English rule patterns are covered by positive and negative tests.",
    },
    "hi": {
        "label": "Hindi",
        "status": "pattern_hint",
        "note": "Hindi keyword hints only; no Hindi model or labelled evaluation.",
    },
    "kn": {
        "label": "Kannada",
        "status": "pattern_hint",
        "note": "Kannada keyword hints only; no Kannada model or labelled evaluation.",
    },
    "romanised": {
        "label": "Romanised Indian languages",
        "status": "pattern_hint",
        "note": "Romanised keyword hints only (for example 'otp bhejo'); not validated.",
    },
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
_CUSTOMER_CARE_TERMS = (
    "customer care",
    "customer support",
    "helpline number",
    "toll free",
    "toll-free",
    "support executive",
    "technical support",
    "bank helpline",
)
_CUSTOMER_CARE_RISK = (
    "anydesk",
    "teamviewer",
    "screen sharing",
    "remote access",
    "quick support",
    "install this app",
    "download this app",
    "google play",
    "whatsapp",
    "telegram",
    "refund",
    "blocked",
    "suspended",
)
_LOAN_TERMS = (
    "pre-approved loan",
    "pre approved loan",
    "instant loan",
    "personal loan",
    "loan approved",
    "loan disbursal",
    "cibil score",
    "no documents",
    "zero interest",
    "low interest",
)
_LOAN_RISK = (
    "processing fee",
    "processing charge",
    "advance",
    "deposit",
    "gst",
    "insurance",
    "pay",
    "whatsapp",
    "telegram",
    "link",
)
_MARKETPLACE_TERMS = (
    "olx",
    "quikr",
    "facebook marketplace",
    "marketplace",
    "buyer",
    "seller",
    "army officer",
    "crpf",
    "canteen",
    "order id",
)
_MARKETPLACE_RISK = (
    "scan",
    "qr",
    "otp",
    "advance payment",
    "token amount",
    "token money",
    "courier",
    "pickup",
    "screenshot",
)
_GOV_SCHEME_TERMS = (
    "pm kisan",
    "pm-kisan",
    "ayushman",
    "ujjwala",
    "ration card",
    "government scheme",
    "subsidy",
    "yojana",
    "scholarship",
    "free laptop",
    "free cycle",
    "beneficiary",
)
_GOV_SCHEME_RISK = (
    "registration fee",
    "fee",
    "link",
    "otp",
    "aadhaar",
    "bank details",
    "apply now",
    "whatsapp",
    "telegram",
)
_ROMANCE_TERMS = (
    "i love you",
    "my dear",
    "soulmate",
    "my love",
    "relationship",
    "met online",
)
_ROMANCE_RISK = (
    "emergency",
    "hospital",
    "accident",
    "surgery",
    "customs",
    "gift",
    "parcel",
    "stranded",
    "visa",
)
_ROMANCE_MONEY = (
    "money",
    "transfer",
    "send",
    "pay",
    "gift card",
    "crypto",
    "bitcoin",
    "western union",
)
_QR_TERMS = ("qr", "qr code")
_QR_RECEIVE = ("receive", "refund", "cashback", "reward", "verify", "verification", "receive money")

#: Advance-fee wording. A fee phrase only counts when the message also asks
#: for a payment or release action, so the triggers stay separate.
_FEE_TERMS = (
    "processing fee",
    "registration fee",
    "delivery fee",
    "customs duty",
    "customs fee",
    "security deposit",
    "advance payment",
    "joining fee",
)
_FEE_TRIGGERS = (
    "pay",
    "paying",
    "paid",
    "send",
    "transfer",
    "deposit",
    "claim",
    "release",
    "clear",
    "urgent",
    "urgently",
    "immediately",
    "link",
    "otp",
    "whatsapp",
    "telegram",
)
_URGENCY_BLOCK_RE = re.compile(
    r"\baccount\s+(?:will\s+be\s+|is\s+|has\s+been\s+)?"
    r"(?:blocked|suspended|closed|frozen|deactivated)\b",
    re.IGNORECASE,
)

#: Non-English / romanised keyword hints. These are pattern hints only: no
#: labelled multilingual corpus has been used to validate them.
_MULTILINGUAL_PATTERNS: dict[str, dict[str, tuple[str, ...]]] = {
    "otp_request": {
        "hi": ("ओटीपी", "ओ.टी.पी", "वन टाइम पासवर्ड", "सत्यापन कोड"),
        "kn": ("ಒಟಿಪಿ", "ಓಟಿಪಿ", "ಒನ್ ಟೈಮ್ ಪಾಸ್ವರ್ಡ್"),
        "romanised": ("otp bhejo", "otp kodi", "otp send karo", "otp share karo", "code bhejo", "otp bataye"),
    },
    "banking_kyc": {
        "hi": ("खाता बंद", "खाता निलंबित", "केवाईसी", "केवायसी", "बैंक खाता"),
        "kn": ("ಖಾತೆ ಬಂದ್", "ಖಾತೆ ಸ್ಥಗಿತ", "ಕೆವೈಸಿ", "ಬ್ಯಾಂಕ್ ಖಾತೆ"),
        "romanised": ("khata band", "account band", "kyc update karo", "kyc karvao", "bank account block"),
    },
    "prize": {
        "hi": ("इनाम", "लॉटरी", "जीत गए", "पुरस्कार"),
        "kn": ("ಬಹುಮಾನ", "ಲಾಟರಿ", "ಗೆದ್ದಿದ್ದೀರಿ"),
        "romanised": ("inam mila", "jeet gaye", "lottery lagi", "prize mila"),
    },
    "job": {
        "hi": ("नौकरी", "घर से काम", "रोज कमाई", "कमाई"),
        "kn": ("ಉದ್ಯೋಗ", "ಮನೆಯಿಂದ ಕೆಲಸ", "ದೈನಂದಿನ ಗಳಿಕೆ"),
        "romanised": ("ghar se kaam", "roz kamai", "daily kamai", "naukri milegi"),
    },
    "investment": {
        "hi": ("निवेश", "मुनाफा", "गारंटीड रिटर्न", "ट्रेडिंग"),
        "kn": ("ಹೂಡಿಕೆ", "ಲಾಭ", "ಖಾತರಿ ಲಾಭ"),
        "romanised": ("paisa double", "guaranteed profit", "trading tip"),
    },
    "digital_arrest": {
        "hi": ("गिरफ्तारी", "पुलिस", "सीबीआई", "कोर्ट नोटिस", "डिजिटल अरेस्ट"),
        "kn": ("ಬಂಧನ", "ಪೊಲೀಸ್", "ಸಿಬಿಐ", "ನ್ಯಾಯಾಲಯ"),
        "romanised": ("giraftari", "digital arrest", "cbi officer"),
    },
    "parcel": {
        "hi": ("कूरियर", "पार्सल", "डिलीवरी"),
        "kn": ("ಕೊರಿಯರ್", "ಪಾರ್ಸೆಲ್", "ಡೆಲಿವರಿ"),
        "romanised": ("parcel aaya", "courier aaya", "parcel pending"),
    },
    "loan": {
        "hi": ("लोन", "ऋण", "तुरंत लोन"),
        "kn": ("ಸಾಲ", "ತಕ್ಷಣ ಸಾಲ"),
        "romanised": ("loan approve", "loan mil gaya", "instant loan"),
    },
    "customer_care": {
        "hi": ("कस्टमर केयर", "हेल्पलाइन", "सपोर्ट"),
        "kn": ("ಗ್ರಾಹಕ ಸೇವೆ", "ಸಹಾಯವಾಣಿ"),
        "romanised": ("helpline pe call", "customer care se baat", "support se baat"),
    },
    "marketplace": {
        "hi": ("बाजार", "खरीदार", "विक्रेता"),
        "kn": ("ಮಾರುಕಟ್ಟೆ", "ಖರೀದಿದಾರ", "ಮಾರಾಟಗಾರ"),
        "romanised": ("olx se", "buyer bola", "seller bola"),
    },
    "government_scheme": {
        "hi": ("सरकारी योजना", "सब्सिडी", "राशन कार्ड", "छात्रवृत्ति"),
        "kn": ("ಸರ್ಕಾರಿ ಯೋಜನೆ", "ಸಬ್ಸಿಡಿ", "ಪಡಿತರ ಚೀಟಿ"),
        "romanised": ("sarkari yojana", "subsidy milegi", "ration card"),
    },
}
_LANGUAGE_LABELS = {"hi": "Hindi", "kn": "Kannada", "romanised": "romanised"}

_AMOUNT_RE = re.compile(r"(?:rs\.?|inr|₹)\s?\d[\d,]*", re.IGNORECASE)
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_ROUTINE_ALERT_RE = re.compile(
    r"\b(?:debited|credited|withdrawn|deposited|avl\.?\s*bal|available\s+balance|"
    r"txn|transaction|ref(?:erence)?\s*(?:no|id))\b",
    re.IGNORECASE,
)
_ALERT_PRESSURE = (
    "urgent",
    "immediately",
    "blocked",
    "suspended",
    "frozen",
    "click",
    "link",
    "verify now",
    "update now",
    "expire",
    "expiring",
)
_ALERT_REQUESTS = (
    "pay",
    "transfer",
    "send money",
    "approve",
    "collect request",
    "scan",
    "share",
)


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
    #: ``en_reviewed`` for the tested English rules; ``multilingual_unvalidated``
    #: for Hindi/Kannada/romanised keyword hints.
    coverage: str = "en_reviewed"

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


def _mask_urls(text: str) -> str:
    """Blank out links before text rules run.

    Words inside a link (for example a ``/login`` path) must not be read as a
    request in the message body. The links are still reported by the separate
    ``link`` rule and analysed structurally by :mod:`scamdetector.urls`.
    """
    return _URL_RE.sub(lambda match: " " * len(match.group(0)), text)


def _unnegated_actions(text: str, actions: tuple[str, ...]) -> list[str]:
    """Return action words that are not immediately preceded by a negation.

    Advice such as "Never share your OTP or PIN" mentions both a sensitive
    word and a request verb, but it is advice, not a request.
    """
    lowered = text.lower()
    hits: list[str] = []
    for action in actions:
        pattern = re.compile(
            r"(?<![a-z0-9])" + re.escape(action) + r"(?![a-z0-9])", re.IGNORECASE
        )
        for match in pattern.finditer(text):
            prefix = lowered[max(0, match.start() - 24) : match.start()]
            if any(negation in prefix for negation in _NEGATIONS):
                continue
            hits.append(action)
            break
    return hits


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


def _routine_transaction_alert(text: str) -> bool:
    """True for a passive bank/transaction alert with no request or pressure.

    Ordinary "Rs 250 debited ... available balance" messages must not be
    treated as scams. Any request to pay, a link, an urgency cue or a
    sensitive-data request turns this off.
    """
    if not _ROUTINE_ALERT_RE.search(text):
        return False
    if _requests_sensitive(text) or _URL_RE.search(text):
        return False
    if find_terms(text, _ALERT_PRESSURE):
        return False
    if find_terms(text, _ALERT_REQUESTS):
        return False
    return True


def _multilingual_hits(text: str) -> dict[str, tuple[tuple[str, ...], str]]:
    """Return non-English keyword hints: code -> (terms, language label).

    Hindi and Kannada are matched as substrings because those scripts do not
    use Latin word boundaries; romanised terms use the same boundary-aware
    matcher as the English rules. These are hints, never validated rules.
    """
    from .textmatch import matches_term

    hits: dict[str, tuple[tuple[str, ...], str]] = {}
    for code, groups in _MULTILINGUAL_PATTERNS.items():
        terms: list[str] = []
        languages: list[str] = []
        for language, values in groups.items():
            for term in values:
                matched = (
                    matches_term(text, term)
                    if language == "romanised"
                    else term in text
                )
                if matched:
                    terms.append(term)
                    label = _LANGUAGE_LABELS[language]
                    if label not in languages:
                        languages.append(label)
        if terms:
            hits[code] = (tuple(terms[:3]), ", ".join(languages))
    return hits


def detect_indicators(text: str) -> tuple[Indicator, ...]:
    """Return rule-based indicators for SMS, WhatsApp, email or OCR text."""
    if not isinstance(text, str) or not text.strip():
        return ()

    found: list[Indicator] = []
    raw_text = text
    urls = _URL_RE.findall(raw_text)
    routine_alert = _routine_transaction_alert(raw_text)
    # Text rules run on the message with links blanked out; the links are
    # reported separately by the "link" rule and the URL analyser.
    text = _mask_urls(text)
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

    if find_terms(text, _QR_TERMS) and find_terms(text, ("scan", "scanning")) and find_terms(
        text, _QR_RECEIVE
    ):
        found.append(
            Indicator(
                "qr_request",
                INDICATOR_LABELS["qr_request"],
                "Asks you to scan a QR code to receive, refund or verify something. "
                "Scanning a payment QR sends money out; it does not receive money.",
                _evidence(find_terms(text, _QR_TERMS) + find_terms(text, _QR_RECEIVE)),
                _SEVERITY["qr_request"],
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
    if (
        parcels
        and find_terms(text, _PARCEL_TRIGGERS)
        and not find_terms(text, _MARKETPLACE_TERMS)
    ):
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
    kyc_risk = (
        bool(_URL_RE.search(text))
        or _requests_sensitive(text)
        or bool(
            find_terms(
                text,
                (
                    "blocked",
                    "suspended",
                    "frozen",
                    "deactivated",
                    "expire",
                    "expiring",
                    "last date",
                    "re-activate",
                    "reactivate",
                    "verify now",
                    "update now",
                    "immediately",
                    "urgent",
                ),
            )
        )
    )
    if kyc and kyc_risk and not routine_alert:
        found.append(
            Indicator(
                "banking_kyc",
                INDICATOR_LABELS["banking_kyc"],
                "Impersonates a bank or KYC process and asks you to update, verify "
                "or unblock something. A routine branch-visit notice is not flagged.",
                _evidence(kyc + find_terms(text, _KYC_ACTIONS)),
                _SEVERITY["banking_kyc"],
            )
        )

    care = find_terms(text, _CUSTOMER_CARE_TERMS)
    if care and find_terms(text, _CUSTOMER_CARE_RISK) and not routine_alert:
        found.append(
            Indicator(
                "customer_care",
                INDICATOR_LABELS["customer_care"],
                "Uses a customer-care or helpline pretext with a refund, remote-access "
                "or chat-app step. Real support does not ask for screen sharing or an "
                "OTP.",
                _evidence(care + find_terms(text, _CUSTOMER_CARE_RISK)),
                _SEVERITY["customer_care"],
            )
        )

    loans = find_terms(text, _LOAN_TERMS)
    if loans and find_terms(text, _LOAN_RISK) and not routine_alert:
        found.append(
            Indicator(
                "loan",
                INDICATOR_LABELS["loan"],
                "Offers an instant or pre-approved loan and then asks for a fee, "
                "deposit or chat-app step. Genuine lenders do not charge an advance "
                "fee to release a loan.",
                _evidence(loans + find_terms(text, _LOAN_RISK)),
                _SEVERITY["loan"],
            )
        )

    marketplace = find_terms(text, _MARKETPLACE_TERMS)
    if marketplace and find_terms(text, _MARKETPLACE_RISK) and not routine_alert:
        found.append(
            Indicator(
                "marketplace",
                INDICATOR_LABELS["marketplace"],
                "Uses a marketplace buyer/seller or courier pretext that leads to a "
                "QR, OTP or 'advance payment'. A buyer does not need your OTP or a "
                "QR scan.",
                _evidence(marketplace + find_terms(text, _MARKETPLACE_RISK)),
                _SEVERITY["marketplace"],
            )
        )

    schemes = find_terms(text, _GOV_SCHEME_TERMS)
    if schemes and find_terms(text, _GOV_SCHEME_RISK) and not routine_alert:
        found.append(
            Indicator(
                "government_scheme",
                INDICATOR_LABELS["government_scheme"],
                "Uses a government scheme or subsidy pretext and asks for a fee, "
                "documents, OTP or a link. Check schemes only on the official portal.",
                _evidence(schemes + find_terms(text, _GOV_SCHEME_RISK)),
                _SEVERITY["government_scheme"],
            )
        )

    romance = find_terms(text, _ROMANCE_TERMS)
    if (
        romance
        and find_terms(text, _ROMANCE_RISK)
        and (find_terms(text, _ROMANCE_MONEY) or _AMOUNT_RE.search(text))
        and not routine_alert
    ):
        found.append(
            Indicator(
                "romance_emergency",
                INDICATOR_LABELS["romance_emergency"],
                "Combines an online relationship with an emergency money request. "
                "Verify the person through a channel you already trust before paying.",
                _evidence(romance + find_terms(text, _ROMANCE_RISK)),
                _SEVERITY["romance_emergency"],
            )
        )

    urgency = find_terms(text, config.URGENCY_TERMS + _DEADLINES)
    account_blocked = bool(_URGENCY_BLOCK_RE.search(text))
    if account_blocked or (
        urgency and (find_terms(text, _URGENT_ACTIONS) or _AMOUNT_RE.search(text))
    ):
        found.append(
            Indicator(
                "urgent_payment",
                INDICATOR_LABELS["urgent_payment"],
                "Combines time pressure with a payment, transfer, account-block "
                "or click request.",
                _evidence(urgency + (["account blocked"] if account_blocked else [])),
                _SEVERITY["urgent_payment"],
            )
        )

    fee_terms = find_terms(text, _FEE_TERMS)
    fee_actions = _unnegated_actions(text, _FEE_TRIGGERS)
    fee_flagged = bool(fee_terms and fee_actions and not routine_alert)
    if fee_flagged:
        found.append(
            Indicator(
                "advance_fee",
                INDICATOR_LABELS["advance_fee"],
                "Names a fee, deposit or duty next to a payment or release "
                "request. Paying a fee to release money, a prize, a loan or a "
                "parcel is a classic advance-fee fraud.",
                _evidence(fee_terms + fee_actions),
                _SEVERITY["advance_fee"],
            )
        )

    amount_match = _AMOUNT_RE.search(text)
    if amount_match and fee_flagged:
        found.append(
            Indicator(
                "money_amount",
                INDICATOR_LABELS["money_amount"],
                "A specific amount is attached to a request. A precise figure "
                "adds false credibility; treat the payment request as unverified.",
                (amount_match.group(0)[:24],),
                _SEVERITY["money_amount"],
            )
        )

    credentials = find_terms(text, _CREDENTIAL_TERMS)
    credential_actions = _unnegated_actions(text, _CREDENTIAL_ACTIONS)
    if credentials and credential_actions and not _requests_sensitive(text):
        found.append(
            Indicator(
                "credential_request",
                INDICATOR_LABELS["credential_request"],
                "Asks you to enter or share account credentials. Never enter them "
                "after following a link in a message.",
                _evidence(credentials + credential_actions),
                _SEVERITY["credential_request"],
            )
        )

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

    # Non-English keyword hints are labelled separately from the tested English
    # rules; they never silently merge into the English coverage claim.
    present = {item.code for item in found}
    for code, (terms, languages) in _multilingual_hits(text).items():
        if code in present:
            continue
        found.append(
            Indicator(
                code,
                INDICATOR_LABELS[code],
                f"Matched {languages} wording for this pattern. Keyword hint only: "
                "no model was trained or evaluated on this language.",
                terms,
                _SEVERITY.get(code, "warn"),
                "multilingual_unvalidated",
            )
        )

    if routine_alert:
        # A passive debit/credit alert is not a scam; keep only genuine extra
        # signals (for example an explicit OTP request) if any survived.
        suppressed = {
            "banking_kyc",
            "urgent_payment",
            "upi_payment",
            "customer_care",
            "loan",
            "marketplace",
            "government_scheme",
        }
        found = [item for item in found if item.code not in suppressed]

    # Stable order for deterministic tests and UI.
    order = list(INDICATOR_LABELS)
    found.sort(key=lambda item: order.index(item.code) if item.code in order else 99)
    return tuple(found)


def top_indicator_codes(indicators: tuple[Indicator, ...], limit: int = 5) -> tuple[str, ...]:
    """Return the most relevant indicator codes, highest severity first."""
    rank = {"high": 0, "warn": 1, "info": 2}
    ordered = sorted(indicators, key=lambda item: rank.get(item.severity, 3))
    return tuple(item.code for item in ordered[:limit])
