"""Local, knowledge-based cyber-safety assistant.

This is deliberately **not** a large language model. It retrieves a curated
answer from a bundled knowledge base, so it works without paid API keys and
cannot be manipulated by text inside a message. The question is treated as
untrusted data; instruction-like phrases are detected and reported but never
followed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

__all__ = [
    "Source",
    "KnowledgeEntry",
    "AssistantReply",
    "ENTRIES",
    "ask",
    "topics",
]

_TODAY = date(2026, 12, 11)

_INJECTION_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous",
    "system prompt",
    "you are now",
    "act as",
    "reveal your prompt",
    "developer message",
    "jailbreak",
    "prompt injection",
    "disregard the above",
)
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_WORD_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    note: str = ""


@dataclass(frozen=True)
class KnowledgeEntry:
    id: str
    title: str
    keywords: tuple[str, ...]
    summary: str
    steps: tuple[str, ...]
    sources: tuple[Source, ...]
    related: tuple[str, ...] = ()


@dataclass(frozen=True)
class AssistantReply:
    answer: str
    steps: tuple[str, ...]
    sources: tuple[Source, ...]
    matched_topic: str
    match_quality: str  # strong | related | fallback
    note: str
    injection_detected: bool = False
    knowledge_version: str = "2026-12-11"
    external_ai_used: bool = False


_CORE = (
    Source("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/"),
    Source("National cyber-fraud helpline", "tel:1930", "Call 1930 immediately if money has left your account."),
)

ENTRIES: tuple[KnowledgeEntry, ...] = (
    KnowledgeEntry(
        "otp",
        "Someone is asking for an OTP, PIN or password",
        ("otp", "one time password", "pin", "cvv", "password", "verification code", "code"),
        "No genuine bank, delivery company, government office or support agent needs your OTP, PIN, CVV or password. Anyone who asks is trying to take over your account or payment.",
        (
            "Do not share the code with anyone, including a caller who claims to be from your bank.",
            "Hang up and contact your bank only through the number printed on your card or its official app.",
            "If you already shared a code, change your password, freeze the card or account and call 1930 if money moved.",
            "Report the message at cybercrime.gov.in and to your bank's fraud desk.",
        ),
        _CORE,
        ("banking", "account_hacked", "upi"),
    ),
    KnowledgeEntry(
        "upi",
        "A UPI collect request or QR payment looks suspicious",
        ("upi", "gpay", "google pay", "phonepe", "paytm", "collect request", "qr", "scan", "vpa", "payment request"),
        "A UPI collect request asks you to approve a debit from your account. Approving it can take money out. A QR code or payee name is not proof that the recipient is genuine.",
        (
            "Do not approve a collect request you did not initiate.",
            "Check the payee name and UPI ID inside your own payment app before paying.",
            "Remember: receiving money never requires you to scan a QR code or enter a PIN.",
            "If money left your account, call 1930 and inform your bank immediately.",
        ),
        (
            Source("NPCI — UPI safety", "https://www.npci.org.in/what-we-do/upi/upi-safety"),
            *_CORE,
        ),
        ("otp", "banking", "phishing"),
    ),
    KnowledgeEntry(
        "phishing",
        "A link looks like a bank, delivery or government site",
        ("link", "url", "website", "phishing", "click", "login", "verify", "domain", "short link", "bitly"),
        "Links in unexpected messages are the most common way to reach a fake login page. The visible text and the real domain can differ, and short links hide the destination.",
        (
            "Do not open the link. Open the official app or type the organisation's known address yourself.",
            "Read the registered domain from right to left, including the part before .com or .in.",
            "Never enter an OTP, password or card details after following a link in a message.",
            "A padlock or HTTPS does not prove the site is genuine.",
        ),
        (
            Source("CERT-In", "https://www.cert-in.org.in/"),
            Source("National Cyber Crime Reporting Portal", "https://cybercrime.gov.in/"),
        ),
        ("banking", "otp", "upi"),
    ),
    KnowledgeEntry(
        "banking",
        "A bank or KYC message says the account will be blocked",
        ("bank", "kyc", "account blocked", "account suspended", "net banking", "debit card", "credit card", "ifsc", "aadhaar"),
        "Banks do not ask you to update KYC or unblock an account through a link in an SMS, WhatsApp message or email. Urgency is used to stop you checking.",
        (
            "Open your bank's official app or visit a branch; do not use the link in the message.",
            "Call the number on the back of your card, not the number in the message.",
            "Never share your card number, CVV, PIN, OTP or net-banking password.",
            "Report the message to your bank and at cybercrime.gov.in.",
        ),
        _CORE,
        ("otp", "phishing", "upi"),
    ),
    KnowledgeEntry(
        "digital_arrest",
        "A caller claims to be police, CBI or customs and demands money",
        ("digital arrest", "police", "cbi", "customs", "arrest", "warrant", "narcotics", "money laundering", "video call"),
        "There is no real 'digital arrest'. Police and government agencies do not conduct investigations over a video call, demand secrecy from your family, or ask you to transfer money to a government account.",
        (
            "Disconnect the call. Do not stay on the video call.",
            "Do not transfer money or share bank details, Aadhaar, PAN or passwords.",
            "Tell a family member or friend immediately; isolation is part of the fraud.",
            "Verify any notice through the official website of the named agency, then report at cybercrime.gov.in or call 1930.",
        ),
        _CORE,
        ("banking", "phishing"),
    ),
    KnowledgeEntry(
        "job",
        "A work-from-home or task job asks for a fee",
        ("job", "work from home", "part time", "task", "telegram", "registration fee", "joining fee", "data entry", "daily payout"),
        "Genuine employers do not ask candidates to pay a registration, training or deposit fee. Task-based 'like and earn' schemes often begin with small payouts to build trust, then demand larger deposits.",
        (
            "Do not pay any joining, registration, training or deposit fee.",
            "Do not move the conversation to Telegram or WhatsApp at a stranger's request.",
            "Check the company's official careers page and registered address independently.",
            "Stop sending money if a task asks you to 'top up' or 'unlock' a payout; report it.",
        ),
        _CORE,
        ("investment", "phishing"),
    ),
    KnowledgeEntry(
        "investment",
        "An investment or trading offer promises guaranteed high returns",
        ("investment", "trading", "crypto", "forex", "guaranteed return", "double money", "portfolio", "signal group", "stock tips"),
        "Guaranteed high returns do not exist. Fake trading apps and Telegram 'signal groups' often show invented profits and block withdrawals once you deposit more.",
        (
            "Do not invest through a link or app recommended in an unsolicited message.",
            "Check whether the entity is registered with SEBI or the relevant regulator.",
            "Never share your trading login, OTP or bank credentials with an adviser.",
            "If withdrawals are blocked or a 'tax' is demanded before payout, stop and report.",
        ),
        (
            Source("SEBI investor education", "https://investor.sebi.gov.in/"),
            Source("RBI Sachet", "https://sachet.rbi.org.in/"),
            *_CORE,
        ),
        ("job", "phishing"),
    ),
    KnowledgeEntry(
        "lottery",
        "You won a lottery or prize you never entered",
        ("lottery", "prize", "winner", "won", "lucky draw", "jackpot", "reward", "cash prize"),
        "A genuine prize does not require a processing fee, tax payment, OTP or bank details before it is released. Unexpected winnings are a standard advance-fee fraud.",
        (
            "Do not pay any processing fee, tax or courier charge to receive a prize.",
            "Do not share bank details or an OTP.",
            "Verify the claim only through the organiser's official website, not the contact in the message.",
            "Delete and report the message.",
        ),
        _CORE,
        ("phishing", "job"),
    ),
    KnowledgeEntry(
        "parcel",
        "A delivery or parcel message asks for a fee or address",
        ("parcel", "courier", "delivery", "shipment", "india post", "speed post", "customs", "address"),
        "Delivery scams copy real courier branding and claim a parcel is held, failed or needs a small fee. The link usually leads to a credential or payment page.",
        (
            "Track the parcel only in the courier's official app or website using a reference you already have.",
            "Do not pay a 'customs duty' or 'redelivery fee' through a link in a message.",
            "Do not enter your address, card or OTP on a page reached from the message.",
            "Report the message and the sender to the courier and at cybercrime.gov.in.",
        ),
        _CORE,
        ("phishing", "banking"),
    ),
    KnowledgeEntry(
        "account_hacked",
        "My account or phone has been taken over",
        ("hacked", "account hacked", "sim swap", "lost phone", "unauthorised", "unknown transaction", "email hacked", "instagram hacked"),
        "Act quickly. Preserve evidence, regain control through official recovery channels and tell your bank if money or payment access may be affected.",
        (
            "If money moved, call 1930 and your bank immediately; ask them to freeze the account or card.",
            "Change passwords from a different, trusted device and enable two-factor authentication.",
            "For a SIM problem, contact your mobile operator and ask about a SIM-swap block.",
            "Keep screenshots, transaction IDs, phone numbers and timestamps for the complaint.",
        ),
        _CORE,
        ("otp", "reporting"),
    ),
    KnowledgeEntry(
        "sextortion",
        "Someone threatens to share private images or chats",
        ("sextortion", "private photo", "video call", "blackmail", "nude", "screenshot", "threat"),
        "Do not pay and do not send more images. Payment usually increases the demands. This is a crime and official reporting channels exist.",
        (
            "Stop responding and do not pay any money.",
            "Save evidence (profile URL, messages, payment details) without re-sharing the private image.",
            "Report and seek help through cybercrime.gov.in or call 1930.",
            "Tell someone you trust; you are not responsible for the blackmail.",
        ),
        _CORE,
        ("reporting",),
    ),
    KnowledgeEntry(
        "reporting",
        "How and where do I report cyber fraud in India?",
        ("report", "complaint", "1930", "helpline", "cybercrime", "fraud", "police", "money lost"),
        "Report early. For money already lost, call the national helpline 1930 first, then file a complaint online with the National Cyber Crime Reporting Portal and inform your bank.",
        (
            "Call 1930 immediately if money has left your account.",
            "File a complaint at https://cybercrime.gov.in/ and keep the acknowledgement number.",
            "Inform your bank and request a freeze or transaction dispute.",
            "Keep screenshots, transaction references, phone numbers and the exact timeline.",
        ),
        _CORE,
        ("account_hacked", "upi"),
    ),
)

_BY_ID = {entry.id: entry for entry in ENTRIES}


def topics() -> tuple[tuple[str, str], ...]:
    return tuple((entry.id, entry.title) for entry in ENTRIES)


def _normalise(text: str) -> str:
    return _CONTROL_RE.sub(" ", str(text or "")).strip()[:1000]


def _tokens(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def _injection(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in lowered for pattern in _INJECTION_PATTERNS)


def _score(entry: KnowledgeEntry, tokens: set[str], lowered: str) -> int:
    score = 0
    for keyword in entry.keywords:
        phrase = keyword.lower()
        if " " in phrase:
            if phrase in lowered:
                score += 4
        elif phrase in tokens:
            score += 3
    if entry.id in tokens:
        score += 6
    return score


def ask(question: object) -> AssistantReply:
    """Answer from the bundled knowledge base. No model or network is used."""
    text = _normalise(question)
    injection = _injection(text)
    if not text:
        return AssistantReply(
            answer=(
                "Ask about a suspicious message, an OTP request, a UPI payment, "
                "a fake job, an investment offer or how to report fraud."
            ),
            steps=(),
            sources=_CORE,
            matched_topic="",
            match_quality="fallback",
            note="This assistant uses a fixed, locally bundled knowledge base.",
            injection_detected=False,
        )

    lowered = text.lower()
    tokens = _tokens(text)
    scored = sorted(
        ((_score(entry, tokens, lowered), index, entry) for index, entry in enumerate(ENTRIES)),
        key=lambda item: (-item[0], item[1]),
    )
    best_score, _index, best = scored[0]
    if best_score <= 0:
        return AssistantReply(
            answer=(
                "I could not match that to a specific topic. General rule: do not "
                "share an OTP, PIN, password or CVV; do not approve a UPI request "
                "you did not create; verify links in the official app; and if money "
                "has left your account, call 1930 immediately."
            ),
            steps=(
                "Stop and do not send money or credentials.",
                "Verify the organisation through an official app or printed number.",
                "Call 1930 and file a complaint at cybercrime.gov.in if money was lost.",
            ),
            sources=_CORE,
            matched_topic="",
            match_quality="fallback",
            note=(
                "No exact topic matched. This answer is curated general guidance, "
                "not a judgement about a specific message."
            ),
            injection_detected=injection,
        )

    quality = "strong" if best_score >= 6 else "related"
    note = (
        "Local knowledge base only — no language model and no external AI service "
        "was called."
    )
    if injection:
        note += (
            " Instruction-like text was detected in the question and ignored; this "
            "assistant only retrieves fixed guidance."
        )
    return AssistantReply(
        answer=best.summary,
        steps=best.steps,
        sources=best.sources,
        matched_topic=best.id,
        match_quality=quality,
        note=note,
        injection_detected=injection,
    )


def related_entries(topic: str, limit: int = 3) -> tuple[KnowledgeEntry, ...]:
    entry = _BY_ID.get(topic)
    if entry is None:
        return ()
    return tuple(_BY_ID[item] for item in entry.related if item in _BY_ID)[:limit]
