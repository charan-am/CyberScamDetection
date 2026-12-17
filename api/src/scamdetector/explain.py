"""Two explainability layers that are deliberately kept apart.

1. :func:`top_contributions` explains the *model*: for a linear classifier over
   TF-IDF, ``coefficient x feature value`` is that feature's exact additive
   contribution to the decision score.
2. :func:`detect_signals` reports *rule-based message characteristics*. These are
   deterministic regex/lexicon checks and say nothing about what the model used.

Neither layer is evidence that a message is fraudulent.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import config
from .features import normalise_text
from .textmatch import find_matches, find_term_spans, find_terms

_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_SHORT_URL_RE = re.compile(r"(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|cutt\.ly|rb\.gy|is\.gd)", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?(?:\d[\s-]?){9,12}\d(?!\d)")
_AMOUNT_RE = re.compile(r"(?:rs\.?|inr|₹|\$|£|€)\s?\d[\d,]*", re.IGNORECASE)


@dataclass(frozen=True)
class Contribution:
    """One TF-IDF feature and its signed contribution to the spam score."""

    term: str
    weight: float


@dataclass(frozen=True)
class Signal:
    """One deterministic pattern found in the message text."""

    code: str
    label: str
    detail: str


def top_contributions(pipeline, text: str, k: int = config.TOP_K_TERMS):
    """Return the ``k`` most positive and ``k`` most negative contributions.

    Returns two empty lists when the message contains no known vocabulary, which
    the UI renders as an explicit "no strong signals" state.
    """
    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["clf"]
    matrix = vectorizer.transform([normalise_text(text)])
    coefficients = classifier.coef_[0]
    names = vectorizer.get_feature_names_out()

    row = matrix.tocoo()
    entries = [
        Contribution(term=str(names[column]), weight=float(value * coefficients[column]))
        for column, value in zip(row.col, row.data)
        if abs(value * coefficients[column]) > 1e-12
    ]
    if not entries:
        return [], []

    positive = sorted((item for item in entries if item.weight > 0), key=lambda item: -item.weight)
    negative = sorted((item for item in entries if item.weight < 0), key=lambda item: item.weight)
    return positive[:k], negative[:k]


#: Verbs that turn a mention of a code or password into a request for it.
_OTP_REQUEST_CUES = (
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
    "dictate",
)

#: Phrases that negate a nearby request, as in "do not share your OTP".
_NEGATION_PREFIXES = (
    "do not",
    "don't",
    "never",
    "without",
    "no need to",
    "not required to",
)

#: How close (in characters) a request verb must be to a sensitive term.
_REQUEST_WINDOW = 50

#: Weak cues that are ordinary English outside a scam-like context. A message
#: that only contains these words should not be labelled as urgent or a prize.
_WEAK_URGENCY_TERMS = frozenset({"blocked", "suspended", "deactivated"})
_URGENCY_CONTEXT_TERMS = (
    "account",
    "card",
    "sim",
    "service",
    "bank",
    "kyc",
    "payment",
    "upi",
    "otp",
    "verify",
    "subscription",
    "number",
    "policy",
)
_WEAK_PRIZE_TERMS = frozenset({"won", "winner", "reward", "congratulations"})
_PRIZE_CONTEXT_TERMS = (
    "claim",
    "free",
    "gift",
    "award",
    "voucher",
    "coupon",
    "cash",
    "draw",
    "jackpot",
    "lottery",
    "prize",
)


def _weak_terms_have_context(
    text: str,
    matched: list[str],
    weak: frozenset[str],
    context_terms: tuple[str, ...],
    *,
    amount_counts_as_context: bool = False,
) -> bool:
    """Return True when a weak cue has enough context to be meaningful.

    A strong cue (one not in *weak*) always qualifies. If every match is weak,
    the message must also contain a contextual term, or a money amount when
    *amount_counts_as_context* is set. This prevents "I won the match" from
    being reported as a prize claim and "the road is blocked" from being
    reported as urgency.
    """
    if any(term not in weak for term in matched):
        return True
    if amount_counts_as_context and _AMOUNT_RE.search(text):
        return True
    return bool(find_terms(text, context_terms))


def _spans_are_near(
    first: tuple[int, int], second: tuple[int, int], gap: int = _REQUEST_WINDOW
) -> bool:
    first_start, first_end = first
    second_start, second_end = second
    return not (
        first_end + gap < second_start or second_end + gap < first_start
    )


def _requests_sensitive(text: str) -> bool:
    """Return True when the text asks the reader to reveal a code or password.

    A bare mention such as "Your OTP is 482913" is not a request. A warning such
    as "Do not share your OTP" is not a request either. Only a request verb close
    to a sensitive term, without a negating phrase immediately before it, counts.
    """
    sensitive_spans = find_term_spans(text, config.OTP_TERMS)
    if not sensitive_spans:
        return False

    lowered = text.lower()
    for cue in _OTP_REQUEST_CUES:
        for match in find_matches(lowered, cue):
            cue_span = (match.start(), match.end())
            if not any(
                _spans_are_near(cue_span, span) for span in sensitive_spans
            ):
                continue
            prefix = lowered[max(0, match.start() - 24) : match.start()]
            if any(negation in prefix for negation in _NEGATION_PREFIXES):
                continue
            return True
    return False


def _caps_ratio(text: str) -> float:
    letters = [character for character in text if character.isalpha()]
    if len(letters) < 20:
        return 0.0
    return sum(1 for character in letters if character.isupper()) / len(letters)


def detect_signals(text: str) -> list[Signal]:
    """Return deterministic, independent-of-the-model message characteristics."""
    signals: list[Signal] = []

    urls = _URL_RE.findall(text)
    if urls:
        signals.append(
            Signal("url", "Contains a web link", f"{len(urls)} link(s) found; check the domain before opening.")
        )
    short_links = _SHORT_URL_RE.findall(text)
    if short_links:
        signals.append(
            Signal("short_url", "Uses a shortened link", "Short links hide the real destination.")
        )
    if _EMAIL_RE.search(text):
        signals.append(Signal("email", "Contains an e-mail address", "Unexpected sender addresses are a warning sign."))
    if _PHONE_RE.search(text):
        signals.append(Signal("phone", "Contains a phone number", "Scam messages often push you to call a number."))
    if _AMOUNT_RE.search(text):
        signals.append(Signal("amount", "Mentions a money amount", "Money requests or offers deserve extra checks."))

    urgency = find_terms(text, config.URGENCY_TERMS)
    if urgency and _weak_terms_have_context(
        text, urgency, _WEAK_URGENCY_TERMS, _URGENCY_CONTEXT_TERMS
    ):
        signals.append(
            Signal("urgency", "Uses pressure or urgency", f"Terms: {', '.join(urgency[:4])}.")
        )
    prizes = find_terms(text, config.PRIZE_TERMS)
    if prizes and _weak_terms_have_context(
        text,
        prizes,
        _WEAK_PRIZE_TERMS,
        _PRIZE_CONTEXT_TERMS,
        amount_counts_as_context=True,
    ):
        signals.append(
            Signal("prize", "Mentions a prize or lottery", f"Terms: {', '.join(prizes[:4])}.")
        )
    otp = find_terms(text, config.OTP_TERMS)
    if otp:
        if _requests_sensitive(text):
            signals.append(
                Signal(
                    "otp",
                    "Asks you to share a code, PIN or password",
                    "Genuine organisations do not ask for an OTP, PIN, CVV or password.",
                )
            )
        else:
            signals.append(
                Signal(
                    "otp",
                    "Mentions a code, PIN or password",
                    "A code or password appears in the message; never share it with anyone.",
                )
            )
    payments = find_terms(text, config.PAYMENT_TERMS)
    if payments:
        signals.append(
            Signal("payment", "References a payment method or bank process", f"Terms: {', '.join(payments[:4])}.")
        )
    jobs = find_terms(text, config.JOB_TERMS)
    if jobs:
        signals.append(
            Signal("job", "Looks like a job or earning offer", f"Terms: {', '.join(jobs[:4])}.")
        )
    investments = find_terms(text, config.INVESTMENT_TERMS)
    if investments:
        signals.append(
            Signal("investment", "Looks like an investment pitch", f"Terms: {', '.join(investments[:4])}.")
        )
    ratio = _caps_ratio(text)
    if ratio > 0.5:
        signals.append(
            Signal("caps", "Mostly written in capitals", f"{ratio:.0%} of letters are upper-case; unusual for genuine conversations.")
        )
    if text.count("!") >= 3:
        signals.append(Signal("exclamation", "Repeated exclamation marks", "Excessive punctuation is common in bulk promotional messages."))

    return signals
