"""Conversational orchestration for the local CG Smart Shield assistant.

The engine classifies a turn (greeting, conversational question, follow-up,
channel hint, topic match or unmatched), answers from the curated knowledge
base, and updates bounded, redacted session state. The optional external LLM
adapter is only consulted for unmatched, non-sensitive questions when the
server enables it and the visitor gives explicit consent; every failure falls
back to local guidance.
"""

from __future__ import annotations

from dataclasses import replace

from . import assistant_llm
from .assistant_kb import BY_ID, CORE_SOURCES, ENTRIES, KNOWLEDGE_VERSION, entry_locale
from .assistant_session import get_store, normalise_session_id
from .assistant_text import (
    AMBIGUOUS_RE,
    ARE_YOU_THERE_RE,
    BYE_RE,
    CAPABILITIES_RE,
    GREETING_RE,
    HOW_ARE_YOU_RE,
    RESET_RE,
    THANKS_RE,
    WHO_ARE_YOU_RE,
    channel_only,
    clean_text,
    detect_injection,
    detect_language,
    extract_language_directive,
    follow_up_variant,
    is_sensitive_for_external,
    normalise_match,
    strip_leading_greeting,
    tokens_of,
)
from .assistant_types import AssistantReply, ConversationState, KnowledgeEntry

__all__ = ["answer", "reset_session", "external_ai_configured", "LOCAL_NOTE"]

LOCAL_NOTE = (
    "Local knowledge base only — no language model and no external AI service "
    "was called."
)
_INJECTION_NOTE = (
    "Instruction-like text was detected and ignored; this assistant only returns "
    "fixed guidance."
)
_LOCALE_NOTE = {
    "kn": (
        "Machine-drafted Kannada guidance; not reviewed by a native speaker. "
        "The trained SMS model remains validated for English SMS only."
    ),
    "hi": (
        "Machine-drafted Hindi guidance; not reviewed by a native speaker. "
        "The trained SMS model remains validated for English SMS only."
    ),
}
_ENGLISH_FALLBACK_NOTE = {
    "kn": (
        "A full Kannada draft is not available for this entry, so the English "
        "guidance is shown."
    ),
    "hi": (
        "इस प्रविष्टि का पूरा हिंदी प्रारूप उपलब्ध नहीं है, इसलिए अंग्रेज़ी मार्गदर्शन दिखाया गया है।"
    ),
}
_ENGLISH_PART_NOTE = {
    "kn": (
        "This part is shown in English; the main guidance above is machine-drafted "
        "Kannada and has not been reviewed by a native speaker."
    ),
    "hi": (
        "यह हिस्सा अंग्रेज़ी में दिखाया गया है; ऊपर दिया मुख्य मार्गदर्शन मशीन-प्रारूपित हिंदी है "
        "और किसी मूल वक्ता द्वारा समीक्षित नहीं है।"
    ),
}

_FOLLOW_UP_QR = {
    "en": ("Give an example", "How do I prevent this?", "What should I do?"),
    "kn": ("ಉದಾಹರಣೆ ಕೊಡಿ", "ಹೇಗೆ ತಡೆಗಟ್ಟುವುದು?", "ಏನು ಮಾಡಬೇಕು?"),
    "hi": ("उदाहरण दो", "बचाव कैसे करें", "अब क्या करें"),
}

_GENERAL_QR = {
    "en": (
        "Someone asked for my OTP",
        "I got a suspicious message",
        "How do I report fraud?",
        "How do I use the website?",
    ),
    "kn": (
        "OTP ಬಗ್ಗೆ ಹೇಳಿ",
        "suspicious message ಬಂದಿದೆ",
        "fraud report ಹೇಗೆ?",
        "website ಹೇಗೆ ಬಳಸಬೇಕು?",
    ),
    "hi": (
        "OTP के बारे में बताओ",
        "suspicious message आया है",
        "fraud report कैसे करें?",
        "website कैसे इस्तेमाल करें?",
    ),
}

_CONV = {
    "greeting": {
        "en": "Hi! I'm CG, your cyber-safety assistant. What can I help you with today?",
        "kn": "ನಮಸ್ಕಾರ! ನಾನು CG, ನಿಮ್ಮ ಸೈಬರ್-ಸುರಕ್ಷತಾ ಸಹಾಯಕ. ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "नमस्ते! मैं CG, आपका साइबर-सुरक्षा सहायक हूँ। आज क्या मदद कर सकता हूँ?",
    },
    "greeting_again": {
        "en": "Hello again! What can I help you with?",
        "kn": "ಮತ್ತೆ ನಮಸ್ಕಾರ! ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "फिर से नमस्ते! क्या मदद करूँ?",
    },
    "morning": {
        "en": "Good morning! What can I help you with today?",
        "kn": "ಶುಭೋದಯ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "सुप्रभात! आज क्या मदद कर सकता हूँ?",
    },
    "afternoon": {
        "en": "Good afternoon! What can I help you with today?",
        "kn": "ಶುಭ ಮಧ್ಯಾಹ್ನ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "नमस्कार! दोपहर की शुभकामनाएं। क्या मदद करूँ?",
    },
    "evening": {
        "en": "Good evening! What can I help you with today?",
        "kn": "ಶುಭ ಸಂಜೆ! ಇಂದು ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "शुभ संध्या! क्या मदद कर सकता हूँ?",
    },
    "how_are_you": {
        "en": "I'm doing well, thanks for asking! How can I help you stay safe online?",
        "kn": "ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ, ಕೇಳಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದ! ಆನ್‌ಲೈನ್ ಸುರಕ್ಷತೆಯಲ್ಲಿ ಏನು ಸಹಾಯ ಬೇಕು?",
        "hi": "मैं ठीक हूँ, पूछने के लिए धन्यवाद! ऑनलाइन सुरक्षा में क्या मदद करूँ?",
    },
    "are_you_there": {
        "en": "Yes, I'm here. What would you like to check?",
        "kn": "ಹೌದು, ನಾನು ಇಲ್ಲಿದ್ದೇನೆ. ಏನನ್ನು ಪರಿಶೀಲಿಸಬೇಕು?",
        "hi": "हाँ, मैं यहाँ हूँ। आप क्या जांचना चाहते हैं?",
    },
    "who_are_you": {
        "en": (
            "I'm CG, the CG Smart Shield assistant. I explain scam warning signs from "
            "a curated cyber-safety knowledge base and help with this website, the "
            "Chrome extension and the Android app. I never ask for OTPs, passwords or money."
        ),
        "kn": (
            "ನಾನು CG, CG Smart Shield ಸಹಾಯಕ. ಸುರಕ್ಷಿತ ಮಾಹಿತಿಯಿಂದ ಮೋಸದ ಎಚ್ಚರಿಕೆ ಸಂಕೇತಗಳನ್ನು "
            "ವಿವರಿಸುತ್ತೇನೆ ಮತ್ತು ಈ ವೆಬ್‌ಸೈಟ್, Chrome extension ಹಾಗೂ Android ಆಪ್ ಬಳಸಲು ಸಹಾಯ "
            "ಮಾಡುತ್ತೇನೆ. ನಾನು OTP, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಹಣ ಕೇಳುವುದಿಲ್ಲ."
        ),
        "hi": (
            "मैं CG, CG Smart Shield का सहायक हूँ। मैं तैयार साइबर-सुरक्षा जानकारी से ठगी के "
            "संकेत समझाता हूँ और इस वेबसाइट, Chrome extension तथा Android ऐप को इस्तेमाल करने में "
            "मदद करता हूँ। मैं OTP, पासवर्ड या पैसा नहीं मांगता।"
        ),
    },
    "who_are_you_again": {
        "en": (
            "I'm CG, the CG Smart Shield assistant. I help with scam warning signs, "
            "reporting fraud and using this website and its tools."
        ),
        "kn": "ನಾನು CG, CG Smart Shield ಸಹಾಯಕ. ಮೋಸ, ವರದಿ ಮತ್ತು ಈ ವೆಬ್‌ಸೈಟ್ ಬಳಕೆಯ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ.",
        "hi": "मैं CG, CG Smart Shield का सहायक हूँ। ठगी, शिकायत और इस वेबसाइट के इस्तेमाल में मदद करता हूँ।",
    },
    "thanks": {
        "en": "You're welcome! Ask me anytime if something looks suspicious.",
        "kn": "ಪರವಾಗಿಲ್ಲ! ಏನಾದರೂ ಅನುಮಾನವಿದ್ದರೆ ಮತ್ತೆ ಕೇಳಿ.",
        "hi": "कोई बात नहीं! कुछ संदिग्ध लगे तो फिर पूछिए।",
    },
    "bye": {
        "en": "Goodbye! Take care.",
        "kn": "ಹೋಗಿ ಬನ್ನಿ! ಚೆನ್ನಾಗಿರಿ.",
        "hi": "अलविदा! अपना ख्याल रखिए।",
    },
    "capabilities": {
        "en": (
            "I can help with suspicious messages, links, e-mails and QR codes, common "
            "scams such as OTP, UPI, banking, delivery, jobs, investment and digital "
            "arrest, where to report fraud, and using the website, Chrome extension or "
            "Android app."
        ),
        "kn": (
            "ಅನುಮಾನಾಸ್ಪದ ಸಂದೇಶ, ಲಿಂಕ್, ಇಮೇಲ್ ಮತ್ತು QR ಕೋಡ್, OTP, UPI, ಬ್ಯಾಂಕ್, ಡೆಲಿವರಿ, "
            "ಉದ್ಯೋಗ, ಹೂಡಿಕೆ ಮತ್ತು ಡಿಜಿಟಲ್ ಅರೆಸ್ಟ್ ಮೋಸಗಳು, ದೂರು ದಾಖಲಿಸುವ ವಿಧಾನ ಹಾಗೂ ವೆಬ್‌ಸೈಟ್, "
            "Chrome extension ಮತ್ತು Android ಆಪ್ ಬಳಕೆಯ ಬಗ್ಗೆ ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."
        ),
        "hi": (
            "मैं संदिग्ध संदेश, लिंक, ईमेल और QR कोड, OTP, UPI, बैंक, डिलीवरी, नौकरी, निवेश "
            "और डिजिटल अरेस्ट जैसी आम ठगियों, शिकायत दर्ज करने तथा वेबसाइट, Chrome extension "
            "और Android ऐप के इस्तेमाल में मदद कर सकता हूँ।"
        ),
    },
    "clarify": {
        "en": (
            "I can help. What happened? Tell me in your own words — for example, "
            "someone asked for a code, a link looked wrong, or money left your account."
        ),
        "kn": (
            "ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಏನಾಯಿತು? ನಿಮ್ಮ ಮಾತಿನಲ್ಲಿ ಹೇಳಿ — ಉದಾಹರಣೆಗೆ ಯಾರಾದರೂ ಕೋಡ್ "
            "ಕೇಳಿದರೆ, ಲಿಂಕ್ ಸರಿಯಿಲ್ಲದಂತೆ ಕಾಣಿಸಿದರೆ, ಅಥವಾ ಖಾತೆಯಿಂದ ಹಣ ಹೋಗಿದ್ದರೆ."
        ),
        "hi": (
            "मैं मदद कर सकता हूँ। क्या हुआ? अपने शब्दों में बताइए — जैसे किसी ने कोड मांगा, "
            "कोई लिंक गलत लगा, या खाते से पैसा चला गया।"
        ),
    },
    "reset": {
        "en": "Conversation cleared. What would you like to check?",
        "kn": "ಸಂಭಾಷಣೆ ಅಳಿಸಲಾಗಿದೆ. ಈಗ ಏನು ಪರಿಶೀಲಿಸಬೇಕು?",
        "hi": "बातचीत साफ कर दी गई है। अब क्या जांचना चाहेंगे?",
    },
    "empty": {
        "en": (
            "Please type a question — for example about an OTP request, a UPI payment "
            "or a suspicious link."
        ),
        "kn": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಟೈಪ್ ಮಾಡಿ — ಉದಾಹರಣೆಗೆ OTP, UPI ಅಥವಾ ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್ ಬಗ್ಗೆ.",
        "hi": "कृपया अपना सवाल लिखें — जैसे OTP, UPI या किसी संदिग्ध लिंक के बारे में।",
    },
    "okay": {
        "en": "Got it. Ask me whenever you need.",
        "kn": "ಸರಿ. ಬೇಕಾದಾಗ ಕೇಳಿ.",
        "hi": "ठीक है। जब जरूरत हो पूछिए।",
    },
    "no": {
        "en": "No problem. What else would you like to check?",
        "kn": "ಪರವಾಗಿಲ್ಲ. ಬೇರೆ ಏನು ಪರಿಶೀಲಿಸಬೇಕು?",
        "hi": "कोई बात नहीं। और क्या जांचना है?",
    },
    "language_help": {
        "en": (
            "Sure — I'll answer in English. What would you like to check? For example "
            "an OTP request, a suspicious link or how to report fraud."
        ),
        "kn": (
            "ಖಚಿತವಾಗಿ, ನಾನು ಕನ್ನಡದಲ್ಲಿ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಯಾವುದರ ಬಗ್ಗೆ ಕೇಳಬೇಕು? ಉದಾಹರಣೆಗೆ OTP, "
            "ಅನುಮಾನಾಸ್ಪದ ಲಿಂಕ್, UPI ಪಾವತಿ ಅಥವಾ ಮೋಸದ ವರದಿ."
        ),
        "hi": (
            "ठीक है, मैं हिंदी में मदद करूँगा। किस बारे में पूछना है? जैसे OTP, कोई संदिग्ध लिंक, "
            "UPI भुगतान या ठगी की शिकायत।"
        ),
    },
}

_FALLBACK_TEXT = {
    "en": (
        "I don't have a specific entry for that yet. I can still help with suspicious "
        "messages, links, OTP and UPI safety, common scams, reporting and using CG Smart "
        "Shield. Tell me a little more about what happened, or pick a topic below."
    ),
    "kn": (
        "ಇದಕ್ಕಾಗಿ ನನ್ನಲ್ಲಿ ನಿರ್ದಿಷ್ಟ ಮಾಹಿತಿ ಇನ್ನೂ ಇಲ್ಲ. ಆದರೂ ಅನುಮಾನಾಸ್ಪದ ಸಂದೇಶ, ಲಿಂಕ್, OTP "
        "ಮತ್ತು UPI ಸುರಕ್ಷತೆ, ಸಾಮಾನ್ಯ ಮೋಸಗಳು, ವರದಿ ಮತ್ತು CG Smart Shield ಬಳಕೆಯ ಬಗ್ಗೆ ಸಹಾಯ "
        "ಮಾಡಬಲ್ಲೆ. ಏನಾಯಿತು ಎಂದು ಸ್ವಲ್ಪ ವಿವರವಾಗಿ ಹೇಳಿ ಅಥವಾ ಕೆಳಗಿನ ವಿಷಯ ಆಯ್ಕೆ ಮಾಡಿ."
    ),
    "hi": (
        "इसके लिए मेरे पास अभी खास जानकारी नहीं है। फिर भी संदिग्ध संदेश, लिंक, OTP और UPI "
        "सुरक्षा, आम ठगियों, शिकायत और CG Smart Shield के इस्तेमाल में मदद कर सकता हूँ। थोड़ा और "
        "बताइए क्या हुआ, या नीचे कोई विषय चुनिए।"
    ),
}

_FALLBACK_STEPS = {
    "en": (
        "Pause before sending money or sharing any code.",
        "Verify the person or organisation through an official app or printed number.",
        "If money has already moved, call 1930 and file a complaint at cybercrime.gov.in.",
    ),
    "kn": (
        "ಹಣ ಕಳುಹಿಸುವ ಅಥವಾ ಯಾವುದೇ ಕೋಡ್ ಹಂಚಿಕೊಳ್ಳುವ ಮೊದಲು ನಿಲ್ಲಿಸಿ.",
        "ಅಧಿಕೃತ ಆಪ್ ಅಥವಾ ಮುದ್ರಿತ ಸಂಖ್ಯೆಯ ಮೂಲಕ ವ್ಯಕ್ತಿ ಅಥವಾ ಸಂಸ್ಥೆಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "ಹಣ ಈಗಾಗಲೇ ಹೋಗಿದ್ದರೆ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಮತ್ತು cybercrime.gov.in ನಲ್ಲಿ ದೂರು ದಾಖಲಿಸಿ.",
    ),
    "hi": (
        "पैसा भेजने या कोई कोड साझा करने से पहले रुकें।",
        "व्यक्ति या संस्था की पुष्टि आधिकारिक ऐप या छपे नंबर से करें।",
        "पैसा चला गया हो तो 1930 पर कॉल करें और cybercrime.gov.in पर शिकायत दर्ज करें।",
    ),
}

_LEADS = {
    "steps": {
        "en": "Here is what to do next:",
        "kn": "ಮುಂದೆ ಏನು ಮಾಡಬೇಕು:",
        "hi": "अब आगे क्या करें:",
    },
    "example": {
        "en": "Here is an example:",
        "kn": "ಒಂದು ಉದಾಹರಣೆ:",
        "hi": "एक उदाहरण:",
    },
    "prevention": {
        "en": "Key prevention habits:",
        "kn": "ತಡೆಗಟ್ಟುವ ಮುಖ್ಯ ಅಭ್ಯಾಸಗಳು:",
        "hi": "बचाव की मुख्य आदतें:",
    },
    "simple": {
        "en": "In simple words:",
        "kn": "ಸರಳವಾಗಿ ಹೇಳುವುದಾದರೆ:",
        "hi": "आसान शब्दों में:",
    },
    "why": {
        "en": "Why this matters:",
        "kn": "ಇದು ಏಕೆ ಮುಖ್ಯ:",
        "hi": "यह क्यों जरूरी है:",
    },
    "more": {
        "en": "A little more detail:",
        "kn": "ಇನ್ನಷ್ಟು ವಿವರ:",
        "hi": "थोड़ा और विवरण:",
    },
    "again": {
        "en": "Here it is again:",
        "kn": "ಮತ್ತೆ ಇಲ್ಲಿದೆ:",
        "hi": "फिर से यही:",
    },
}

_CONTEXT_TOKENS = {
    "fee",
    "fees",
    "pay",
    "paying",
    "payment",
    "registration",
    "processing",
    "tax",
    "charge",
    "charges",
    "deposit",
    "money",
    "rupees",
    "amount",
    "advance",
    "top",
    "unlock",
    "withdraw",
    "withdrawal",
    "blocked",
    "suspend",
    "suspend",
}
_CHANNEL_ENTRY = {"whatsapp": "whatsapp_scam", "sms": "sms_phishing", "email": "email_phishing"}
_REPEATABLE = {"topic", "example", "prevention", "simple", "steps", "why", "more", "channel", "language"}
_NON_TOPIC_INTENTS = {
    "greeting",
    "how_are_you",
    "are_you_there",
    "who_are_you",
    "capabilities",
    "thanks",
    "bye",
    "clarify",
    "fallback",
    "external_ai",
    "reset",
    "language",
}


def _lang_code(value: str) -> str:
    return value if value in ("en", "kn", "hi") else "en"


def _finalize(
    reply: AssistantReply,
    state: ConversationState,
    sid: str,
    configured: bool,
    *,
    store=None,
    save: bool = True,
) -> AssistantReply:
    final = replace(
        reply,
        context=state.context_snapshot(),
        session_id=sid,
        external_ai_configured=configured,
    )
    if save and sid:
        (store or get_store()).save(sid, state)
    return final


def _note(*parts: str) -> str:
    return " ".join(part for part in parts if part).strip()


def _quick_replies(entry: KnowledgeEntry, lang: str) -> tuple[str, ...]:
    if lang in ("kn", "hi"):
        return _FOLLOW_UP_QR[lang]
    if entry.quick_replies:
        return tuple(entry.quick_replies)
    return _FOLLOW_UP_QR["en"]


def _conversational(
    key: str,
    lang: str,
    state: ConversationState,
    sid: str,
    configured: bool,
    *,
    steps: tuple[str, ...] = (),
    quick_replies: tuple[str, ...] = (),
    note: str = "",
    last_intent: str | None = None,
    increment: bool = True,
) -> AssistantReply:
    if increment:
        state.turns += 1
    if last_intent is not None:
        state.last_intent = last_intent
    reply = AssistantReply(
        answer=_CONV[key][lang] if key in _CONV else key,
        steps=tuple(steps),
        sources=(),
        matched_topic="",
        match_quality="clarify" if key == "clarify" else "conversational",
        note=note,
        injection_detected=False,
        knowledge_version=KNOWLEDGE_VERSION,
        external_ai_used=False,
        actions=(),
        quick_replies=tuple(quick_replies),
        language=lang,
    )
    return _finalize(reply, state, sid, configured)


def _topic_reply(
    entry: KnowledgeEntry,
    lang: str,
    state: ConversationState,
    sid: str,
    configured: bool,
    *,
    injection: bool = False,
    intent: str = "topic",
    quality: str = "strong",
) -> AssistantReply:
    loc = entry_locale(entry, lang) if lang in ("kn", "hi") else None
    notes: list[str] = [LOCAL_NOTE]
    if loc is not None:
        summary, steps = loc.summary, loc.steps
        notes.append(_LOCALE_NOTE[lang])
    elif lang in ("kn", "hi"):
        summary, steps = entry.summary, entry.steps
        notes.append(_ENGLISH_FALLBACK_NOTE[lang])
    else:
        summary, steps = entry.summary, entry.steps
    if injection:
        notes.append(_INJECTION_NOTE)
    state.last_topic = entry.id
    state.last_intent = intent
    state.language = lang
    state.turns += 1
    reply = AssistantReply(
        answer=summary,
        steps=tuple(steps),
        sources=tuple(entry.sources),
        matched_topic=entry.id,
        match_quality=quality,
        note=_note(*notes),
        injection_detected=injection,
        knowledge_version=KNOWLEDGE_VERSION,
        external_ai_used=False,
        actions=tuple(entry.actions),
        quick_replies=_quick_replies(entry, lang),
        language=lang,
    )
    return _finalize(reply, state, sid, configured)


def _follow_up_reply(
    entry: KnowledgeEntry,
    variant: str,
    lang: str,
    state: ConversationState,
    sid: str,
    configured: bool,
    injection: bool,
) -> AssistantReply:
    loc = entry_locale(entry, lang) if lang in ("kn", "hi") else None
    notes: list[str] = [LOCAL_NOTE]
    if lang in ("kn", "hi"):
        notes.append(_LOCALE_NOTE[lang])
        if loc is None:
            notes.append(_ENGLISH_FALLBACK_NOTE[lang])
    if injection:
        notes.append(_INJECTION_NOTE)

    effective = variant
    if effective == "again":
        previous = state.last_intent
        effective = previous if previous in _REPEATABLE and previous != "again" else "topic"
    if effective == "yes":
        effective = "steps"

    summary = loc.summary if loc is not None else entry.summary
    steps_local = loc.steps if loc is not None else entry.steps
    simple = (
        (loc.simple if loc is not None and loc.simple else None)
        if lang in ("kn", "hi")
        else (entry.simple or entry.summary)
    )

    actions = tuple(entry.actions)
    quick_replies = _quick_replies(entry, lang)
    sources = tuple(entry.sources)

    if effective == "no":
        state.turns += 1
        state.last_intent = "no"
        return _conversational(
            "no",
            lang,
            state,
            sid,
            configured,
            quick_replies=_GENERAL_QR[lang],
            increment=False,
        )
    if effective == "okay":
        state.turns += 1
        state.last_intent = "okay"
        return _conversational(
            "okay",
            lang,
            state,
            sid,
            configured,
            increment=False,
        )

    answer = summary
    steps: tuple[str, ...] = ()
    if effective == "example":
        example = entry.example or entry.summary
        if lang == "en":
            answer = example
        else:
            answer = f"{_LEADS['example'][lang]} {example}"
            notes.append(_ENGLISH_PART_NOTE[lang])
        steps = ()
    elif effective == "prevention":
        answer = _LEADS["prevention"][lang]
        steps = steps_local if lang != "en" else tuple(entry.prevention or entry.steps)
    elif effective == "simple":
        answer = simple or summary
        steps = ()
    elif effective == "why":
        why = entry.why or entry.summary
        if lang == "en":
            answer = why
        else:
            answer = f"{_LEADS['why'][lang]} {why}"
            notes.append(_ENGLISH_PART_NOTE[lang])
        steps = ()
    elif effective == "more":
        if lang == "en":
            answer = entry.why or entry.summary
            steps = tuple(entry.prevention or entry.steps)
        else:
            answer = summary
            steps = steps_local
    elif effective == "steps":
        answer = _LEADS["steps"][lang]
        steps = steps_local
    elif effective in ("example", "simple"):
        steps = ()
    else:  # topic / channel / language
        answer = summary
        steps = steps_local
        effective = "topic"

    state.last_topic = entry.id
    state.last_intent = effective
    state.language = lang
    state.turns += 1
    reply = AssistantReply(
        answer=answer,
        steps=tuple(steps),
        sources=sources,
        matched_topic=entry.id,
        match_quality="strong",
        note=_note(*notes),
        injection_detected=injection,
        knowledge_version=KNOWLEDGE_VERSION,
        external_ai_used=False,
        actions=actions,
        quick_replies=quick_replies,
        language=lang,
    )
    return _finalize(reply, state, sid, configured)


def _score_entry(
    entry: KnowledgeEntry,
    tokens: set[str],
    state: ConversationState,
) -> int:
    score = 0
    for keyword in entry.keywords:
        keyword_plain = normalise_match(keyword)
        if not keyword_plain:
            continue
        parts = keyword_plain.split()
        if len(parts) == 1:
            if parts[0] in tokens:
                score += 3
        elif all(part in tokens for part in parts):
            score += 4
    if entry.id in tokens:
        score += 4
    if state.last_topic == entry.id and tokens & _CONTEXT_TOKENS:
        score += 6
    return score


def _fallback_reply(
    question: str,
    target_lang: str,
    state: ConversationState,
    sid: str,
    configured: bool,
    injection: bool,
    consent: bool,
    *,
    save: bool = True,
) -> AssistantReply:
    lang = _lang_code(target_lang)
    notes: list[str] = []
    external_error = ""
    if configured and consent and not injection and not is_sensitive_for_external(question):
        result = assistant_llm.complete(clean_text(question))
        if result.ok:
            state.last_topic = ""
            state.last_intent = "external_ai"
            state.pending_topic = ""
            state.language = lang
            state.turns += 1
            reply = AssistantReply(
                answer=result.text,
                steps=(),
                sources=(),
                matched_topic="",
                match_quality="external_ai",
                note=(
                    f"Answered by the configured external AI provider ({result.provider}) "
                    "because you gave explicit consent. This is not from the curated CG "
                    "knowledge base and may be inaccurate."
                ),
                injection_detected=False,
                knowledge_version=KNOWLEDGE_VERSION,
                external_ai_used=True,
                actions=(),
                quick_replies=_GENERAL_QR[lang],
                language=lang,
            )
            return _finalize(reply, state, sid, configured, save=save)
        external_error = result.error
        notes.append(LOCAL_NOTE)
        notes.append(
            "The external AI service was unavailable, so this is local guidance."
        )
    else:
        notes.append(LOCAL_NOTE)
        if configured and consent and is_sensitive_for_external(question):
            notes.append(
                "Sensitive details are never sent to external AI, so this is local guidance."
            )
        elif configured and not consent:
            notes.append(
                "External AI is available only with your explicit consent, so this is local guidance."
            )
        elif consent and not configured:
            notes.append(
                "External AI is not configured on this server, so this is local guidance."
            )
    if injection:
        notes.append(_INJECTION_NOTE)
    if lang in ("kn", "hi"):
        notes.append(_LOCALE_NOTE[lang])

    state.last_topic = ""
    state.last_intent = "fallback"
    state.pending_topic = ""
    state.language = lang
    state.turns += 1
    reply = AssistantReply(
        answer=_FALLBACK_TEXT[lang],
        steps=tuple(_FALLBACK_STEPS[lang]),
        sources=tuple(CORE_SOURCES),
        matched_topic="",
        match_quality="fallback",
        note=_note(*notes),
        injection_detected=injection,
        knowledge_version=KNOWLEDGE_VERSION,
        external_ai_used=False,
        actions=(),
        quick_replies=_GENERAL_QR[lang],
        language=lang,
    )
    if external_error == "timeout":
        reply = replace(
            reply,
            note=_note(
                reply.note,
                "The external request timed out.",
            ),
        )
    return _finalize(reply, state, sid, configured, save=save)


def answer(
    question: object,
    *,
    session_id: object = "",
    reset: bool = False,
    external_ai_consent: bool = False,
) -> AssistantReply:
    """Answer a single turn, using bounded session context when supplied."""
    cleaned = clean_text(question)
    raw_plain = normalise_match(cleaned)
    injection = detect_injection(cleaned)
    sid = normalise_session_id(session_id)
    store = get_store()
    configured = assistant_llm.is_configured()
    state = store.load(sid) if sid else ConversationState()

    if reset or (raw_plain and RESET_RE.match(raw_plain)):
        if sid:
            store.reset(sid)
        fresh = ConversationState()
        lang = detect_language(cleaned) if cleaned else "en"
        if raw_plain and RESET_RE.match(raw_plain):
            # A reset in Kannada/Hindi keeps that language for the confirmation.
            pass
        fresh.language = _lang_code(lang)
        fresh.turns = 0
        reply = AssistantReply(
            answer=_CONV["reset"][fresh.language],
            steps=(),
            sources=(),
            matched_topic="",
            match_quality="conversational",
            note="Conversation memory cleared." if fresh.language == "en" else "",
            injection_detected=False,
            knowledge_version=KNOWLEDGE_VERSION,
            external_ai_used=False,
            actions=(),
            quick_replies=_GENERAL_QR[fresh.language],
            language=fresh.language,
        )
        return _finalize(reply, fresh, sid, configured, save=False)

    if not cleaned:
        lang = _lang_code(state.language)
        reply = AssistantReply(
            answer=_CONV["empty"][lang],
            steps=(),
            sources=(),
            matched_topic="",
            match_quality="fallback",
            note=LOCAL_NOTE,
            injection_detected=False,
            knowledge_version=KNOWLEDGE_VERSION,
            external_ai_used=False,
            actions=(),
            quick_replies=_GENERAL_QR[lang],
            language=lang,
        )
        return _finalize(reply, state, sid, configured, save=False)

    lang_directive, remainder, explicit = extract_language_directive(cleaned)
    target = remainder if explicit else cleaned
    plain_target = normalise_match(target)
    detected = detect_language(cleaned)
    explicit_lang = lang_directive if explicit else ""

    if explicit_lang in ("kn", "hi", "en"):
        topic_lang = explicit_lang
    elif detected in ("kn", "hi"):
        topic_lang = detected
    elif state.language in ("kn", "hi") and plain_target and len(plain_target.split()) <= 4:
        topic_lang = state.language
    else:
        topic_lang = "en"

    if explicit_lang in ("kn", "hi", "en"):
        conv_lang = explicit_lang
    elif detected in ("kn", "hi"):
        conv_lang = detected
    else:
        conv_lang = "en"

    if not plain_target:
        if explicit:
            lang = _lang_code(topic_lang)
            state.language = lang
            if state.last_topic in BY_ID and state.last_intent not in _NON_TOPIC_INTENTS:
                return _topic_reply(
                    BY_ID[state.last_topic],
                    lang,
                    state,
                    sid,
                    configured,
                    injection=injection,
                    intent="topic",
                )
            state.last_intent = "language"
            state.turns += 1
            reply = AssistantReply(
                answer=_CONV["language_help"][lang],
                steps=(),
                sources=(),
                matched_topic="",
                match_quality="conversational",
                note=_LOCALE_NOTE.get(lang, ""),
                injection_detected=injection,
                knowledge_version=KNOWLEDGE_VERSION,
                external_ai_used=False,
                actions=(),
                quick_replies=_GENERAL_QR[lang],
                language=lang,
            )
            return _finalize(reply, state, sid, configured)
        return _fallback_reply(
            cleaned,
            topic_lang,
            state,
            sid,
            configured,
            injection,
            external_ai_consent,
        )

    greeting_tail = strip_leading_greeting(plain_target)
    if greeting_tail:
        plain_target = greeting_tail
        target = greeting_tail

    # --- greetings and ordinary conversation ---------------------------------
    if GREETING_RE.match(plain_target):
        state.language = conv_lang
        if any(word in plain_target for word in ("morning", "ಶುಭೋದಯ", "ಸುಪ್ರಭಾತ", "प्रभात")):
            key = "morning"
        elif any(word in plain_target for word in ("afternoon", "ಮಧ್ಯಾಹ್ನ")):
            key = "afternoon"
        elif any(word in plain_target for word in ("evening", "ಸಂಜೆ", "संध्या")):
            key = "evening"
        else:
            key = "greeting_again" if state.introduced else "greeting"
        state.introduced = True
        reply = _conversational(
            key,
            conv_lang,
            state,
            sid,
            configured,
            last_intent="greeting",
        )
        return reply

    if HOW_ARE_YOU_RE.match(plain_target):
        state.language = conv_lang
        return _conversational(
            "how_are_you",
            conv_lang,
            state,
            sid,
            configured,
            last_intent="how_are_you",
        )

    if ARE_YOU_THERE_RE.match(plain_target):
        state.language = conv_lang
        return _conversational(
            "are_you_there",
            conv_lang,
            state,
            sid,
            configured,
            last_intent="are_you_there",
        )

    if WHO_ARE_YOU_RE.match(plain_target):
        state.language = conv_lang
        key = "who_are_you_again" if state.introduced else "who_are_you"
        state.introduced = True
        return _conversational(
            key,
            conv_lang,
            state,
            sid,
            configured,
            quick_replies=_GENERAL_QR[conv_lang][:2],
            last_intent="who_are_you",
        )

    if CAPABILITIES_RE.match(plain_target):
        state.language = conv_lang
        return _conversational(
            "capabilities",
            conv_lang,
            state,
            sid,
            configured,
            quick_replies=_GENERAL_QR[conv_lang],
            last_intent="capabilities",
        )

    if THANKS_RE.match(plain_target):
        state.language = conv_lang
        return _conversational(
            "thanks",
            conv_lang,
            state,
            sid,
            configured,
            last_intent="thanks",
        )

    if BYE_RE.match(plain_target):
        state.language = conv_lang
        return _conversational(
            "bye",
            conv_lang,
            state,
            sid,
            configured,
            last_intent="bye",
        )

    if AMBIGUOUS_RE.match(plain_target):
        state.language = conv_lang
        state.last_topic = ""
        state.pending_topic = ""
        return _conversational(
            "clarify",
            conv_lang,
            state,
            sid,
            configured,
            quick_replies=("Someone asked for my OTP", "I got a suspicious message", "Money left my account"),
            last_intent="clarify",
        )

    # --- contextual follow-ups -----------------------------------------------
    variant = follow_up_variant(plain_target)
    if variant:
        lang = _lang_code(topic_lang)
        state.language = lang
        if state.last_topic in BY_ID:
            return _follow_up_reply(
                BY_ID[state.last_topic],
                variant,
                lang,
                state,
                sid,
                configured,
                injection,
            )
        if variant in ("no", "okay"):
            state.last_topic = ""
            return _conversational(
                "no" if variant == "no" else "okay",
                lang,
                state,
                sid,
                configured,
                quick_replies=_GENERAL_QR[lang],
                last_intent=variant,
            )
        state.last_topic = ""
        state.pending_topic = ""
        state.last_intent = "clarify"
        return _conversational(
            "clarify",
            lang,
            state,
            sid,
            configured,
            quick_replies=_GENERAL_QR[lang],
            last_intent="clarify",
        )

    # --- channel-only turn ("WhatsApp", "It was an SMS") ---------------------
    channel = channel_only(target)
    if channel:
        entry = BY_ID[_CHANNEL_ENTRY[channel]]
        state.channel = channel
        state.language = _lang_code(topic_lang)
        return _topic_reply(
            entry,
            _lang_code(topic_lang),
            state,
            sid,
            configured,
            injection=injection,
            intent="channel",
            quality="strong",
        )

    # --- topic matching -------------------------------------------------------
    tokens = tokens_of(target)
    if "whatsapp" in tokens:
        state.channel = "whatsapp"
    elif "sms" in tokens:
        state.channel = "sms"
    elif tokens & {"email", "gmail", "mail"}:
        state.channel = "email"

    best_entry: KnowledgeEntry | None = None
    best_score = 0
    for entry in ENTRIES:
        score = _score_entry(entry, tokens, state)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry is not None and best_score > 0:
        lang = _lang_code(topic_lang)
        quality = "strong" if best_score >= 6 else "related"
        state.language = lang
        return _topic_reply(
            best_entry,
            lang,
            state,
            sid,
            configured,
            injection=injection,
            intent="topic",
            quality=quality,
        )

    return _fallback_reply(
        cleaned,
        topic_lang,
        state,
        sid,
        configured,
        injection,
        external_ai_consent,
    )


def reset_session(session_id: object) -> bool:
    """Forget one session's routing context. Never touches message content."""
    return get_store().reset(normalise_session_id(session_id))


def external_ai_configured() -> bool:
    return assistant_llm.is_configured()
