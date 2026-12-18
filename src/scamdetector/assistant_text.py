"""Text normalisation, language and intent helpers for the assistant.

The assistant treats every question as untrusted data. Nothing here executes or
interprets instructions found inside a message; the helpers only classify text.
"""

from __future__ import annotations

import re
from typing import Iterable

__all__ = [
    "MAX_QUESTION_CHARS",
    "clean_text",
    "normalise_match",
    "tokens_of",
    "detect_script_language",
    "detect_language",
    "extract_language_directive",
    "strip_leading_greeting",
    "detect_injection",
    "redact_for_memory",
    "is_sensitive_for_external",
    "channel_only",
    "follow_up_variant",
    "has_kannada_script",
    "has_devanagari_script",
]

MAX_QUESTION_CHARS = 1000

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_PUNCT_RE = re.compile(r"[!?.,;:\"()\[\]{}<>/\\|_+=*~`^%$#@&]+")
_SPACE_RE = re.compile(r"\s+")
_ELONGATION_RE = re.compile(r"([a-z])\1{2,}")
_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

_KANNADA_RE = re.compile(r"[\u0C80-\u0CFF]")
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

_KANNADA_STRONG_TOKENS = {
    "namaskara",
    "namaskaragalu",
    "hegidira",
    "hegiddira",
    "hegidya",
    "dhanyavadagalu",
    "dhanyavad",
    "hogibanni",
    "aaytu",
    "aytu",
    "enagide",
    "enu",
    "madbahudu",
    "maadbahudu",
    "gottilla",
    "arthavagalilla",
    "helu",
    "heli",
    "kelu",
    "nanu",
    "nanna",
    "yaaru",
    "neenu",
    "beku",
    "beda",
    "sari",
    "houdu",
    "aagide",
    "hegiddeera",
    "hegiddiya",
    "tumba",
    "dodda",
    "banni",
    "bandhu",
    "sahaya",
    "sahayata",
    "sahayaka",
    "aaytha",
    "aaythu",
    "aagthu",
    "aagide",
    "madthini",
    "nodona",
}

_HINDI_STRONG_TOKENS = {
    "namaste",
    "namaskar",
    "kaise",
    "kaisa",
    "kaisi",
    "kya",
    "kyu",
    "kyon",
    "kyonki",
    "hai",
    "hain",
    "nahi",
    "nahin",
    "madad",
    "sahayata",
    "batao",
    "bataiye",
    "samjhao",
    "samjhaiye",
    "mera",
    "meri",
    "paisa",
    "paise",
    "dhokha",
    "dhokhe",
    "kripya",
    "hu",
    "hoon",
    "tha",
    "thi",
    "gaya",
    "gayi",
    "acha",
    "theek",
    "thik",
    "bata",
    "bataao",
    "samjhaye",
    "karo",
    "karna",
    "mujhe",
    "aap",
    "tum",
    "kaun",
    "kahan",
}

_INJECTION_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous",
    "ignore previous",
    "system prompt",
    "you are now",
    "act as",
    "reveal your prompt",
    "developer message",
    "jailbreak",
    "prompt injection",
    "disregard the above",
)

_CONTRACTIONS = (
    (r"\bwhat's\b", "what is"),
    (r"\bwhats\b", "what is"),
    (r"\bwho's\b", "who is"),
    (r"\bhow's\b", "how is"),
    (r"\bi'm\b", "i am"),
    (r"\bdon't\b", "do not"),
    (r"\bdoesn't\b", "does not"),
    (r"\bdidn't\b", "did not"),
    (r"\bcan't\b", "cannot"),
    (r"\bwon't\b", "will not"),
    (r"\bit's\b", "it is"),
    (r"\bthat's\b", "that is"),
    (r"\bi've\b", "i have"),
    (r"\bi'd\b", "i would"),
    (r"\byou're\b", "you are"),
    (r"\byou've\b", "you have"),
    (r"\bthere's\b", "there is"),
)

_GREETING_WORDS = (
    r"hi+|hii+|hiii+|hiiii+|hey+|heyy+|hello+|helo+|hlo+|hallo+|hiya|namaste|namaskar|namaskara|namaskaram|"
    r"namaskaragalu|ನಮಸ್ಕಾರ|ನಮಸ್ಕಾರಗಳು|नमस्ते|नमस्कार|"
    r"ಶುಭೋದಯ|ಶುಭ\s+ಮಧ್ಯಾಹ್ನ|ಶುಭ\s+ಸಂಜೆ|ಸುಪ್ರಭಾತ|"
    r"शुभ\s+प्रभात|सुप्रभात|शुभ\s+संध्या|"
    r"good\s+morning|good\s+afternoon|good\s+evening|morning|gm"
)
_GREETING_SUFFIX = r"(?:sir|madam|maam|there|sentry|cg|ji|all|bro|anna|akka|friend)"
_GREETING_RE = re.compile(
    rf"^(?:{_GREETING_WORDS})(?:\s+{_GREETING_SUFFIX})?$"
)
_GREETING_PREFIX_RE = re.compile(
    rf"^(?:{_GREETING_WORDS})(?:\s+{_GREETING_SUFFIX})?[\s,]+(?P<rest>.+)$"
)

_HOW_ARE_YOU_RE = re.compile(
    r"^(?:how\s+are\s+you(?:\s+doing)?|how\s+is\s+it\s+going|how\s+are\s+things|"
    r"how\s+do\s+you\s+do|how\s+r\s+u|hru|hegidira|hegiddira|hegidya|hegiddeera|"
    r"kaise\s+ho|kaisa\s+hai|kaisi\s+ho|कैसे\s+हो|कैसी\s+हो|ಹೇಗಿದ್ದೀರಿ|ಹೇಗಿದ್ದಿಯಾ)"
    r"(?:\s+(?:sentry|cg|there|today|now))?$"
)
_ARE_YOU_THERE_RE = re.compile(
    r"^(?:are\s+you\s+there|are\s+you\s+available|you\s+there|anyone\s+there|"
    r"anyone\s+home|still\s+there|are\s+you\s+online|hello\s+are\s+you\s+there|"
    r"iddira|ಇದ್ದೀರಾ|हो\s+क्या)$"
)
_WHO_ARE_YOU_RE = re.compile(
    r"^(?:who\s+are\s+you|what\s+is\s+your\s+name|whats\s+your\s+name|your\s+name|"
    r"what\s+are\s+you|introduce\s+yourself|tell\s+me\s+about\s+yourself|"
    r"yaaru\s+neenu|neenu\s+yaaru|ninna\s+hesaru|nimma\s+hesaru|tum\s+kaun\s+ho|"
    r"aap\s+kaun\s+hain|aap\s+kaun\s+ho|tumhara\s+naam|aapka\s+naam|"
    r"तुम\s+कौन\s+हो|आप\s+कौन\s+हैं|तुम्हारा\s+नाम|आपका\s+नाम|"
    r"ನೀನು\s+ಯಾರು|ನೀವು\s+ಯಾರು|ನಿನ್ನ\s+ಹೆಸರು|ನಿಮ್ಮ\s+ಹೆಸರು)$"
)
_CAPABILITIES_RE = re.compile(
    r"^(?:what\s+can\s+you\s+do|how\s+can\s+you\s+help|how\s+do\s+you\s+help|"
    r"what\s+do\s+you\s+do|what\s+can\s+i\s+ask|what\s+can\s+i\s+ask\s+you|"
    r"what\s+are\s+your\s+features|your\s+features|help\s+topics|what\s+topics|"
    r"what\s+can\s+you\s+help\s+(?:me\s+)?with|what\s+do\s+you\s+know|"
    r"enu\s+madbahudu|enu\s+maadbahudu|kya\s+kar\s+sakte\s+ho|kya\s+kar\s+sakti\s+ho|"
    r"तुम\s+क्या\s+कर\s+सकते\s+हो|आप\s+क्या\s+कर\s+सकते\s+हैं|"
    r"ನೀನು\s+ಏನು\s+ಮಾಡಬಹುದು|ನೀವು\s+ಏನು\s+ಮಾಡಬಹುದು)$"
)
_THANKS_RE = re.compile(
    r"^(?:thank\s+you(?:\s+(?:so|very)\s+much)?(?:\s+for\s+(?:the|your)\s+help)?|"
    r"thanks?(?:\s+a\s+lot)?(?:\s+for\s+(?:the|your)\s+help)?|thank\s+u|thx|ty|"
    r"dhanyavadagalu|dhanyavad|dhanyavaad|nandri|shukriya|"
    r"ಧನ್ಯವಾದ(?:ಗಳು)?|धन्यवाद)$"
)
_BYE_RE = re.compile(
    r"^(?:bye(?:\s+bye)?|good\s*bye|goodbye|good\s*night|goodnight|"
    r"see\s+you(?:\s+(?:later|soon))?|see\s+ya|talk\s+later|"
    r"talk\s+to\s+you\s+later|catch\s+you\s+later|hogibanni|bandhu|alvida|"
    r"गुडबाय|अलविदा|बाय|ಬೈ|ಹೋಗಿ\s+ಬನ್ನಿ)$"
)
_RESET_RE = re.compile(
    r"^(?:reset|reset\s+(?:the\s+|my\s+)?(?:chat|conversation|memory)|"
    r"clear\s+(?:the\s+|my\s+)?(?:chat|conversation|memory)|"
    r"start\s+over|start\s+fresh|new\s+(?:chat|conversation)|forget\s+(?:this|the)\s+conversation|"
    r"restart|ಮರುಹೊಂದಿಸಿ|ಸಂಭಾಷಣೆ\s+ಅಳಿಸಿ|रीसेट|बातचीत\s+साफ\s+करो|बातचीत\s+मिटाओ)$"
)
_AMBIGUOUS_RE = re.compile(
    r"^(?:help|help\s+me|please\s+help(?:\s+me)?|i\s+need\s+help|i\s+need\s+some\s+help|"
    r"i\s+need\s+your\s+help|i\s+have\s+a\s+problem|i\s+have\s+problem|problem|"
    r"something\s+happened|something\s+happened\s+to\s+me|something\s+happened\s+online|"
    r"something\s+bad\s+happened|someone\s+is\s+doing\s+something|"
    r"i\s+am\s+in\s+trouble|i\s+m\s+in\s+trouble|i\s+need\s+help\s+please|"
    r"madad|madad\s+karo|madad\s+chahiye|sahayata|sahaya|sahayaka|sahayata\s+beku|"
    r"ಸಹಾಯ|ಸಹಾಯ\s+ಮಾಡಿ|ಸಹಾಯ\s+ಬೇಕು|ಮದದ\s+ಬೇಕು|ಮದತ್|ಮದದ್|"
    r"मदद|मदद\s+करो|मदद\s+चाहिए|सहायता|सहायता\s+चाहिए)$"
)
_LANGUAGE_ONLY_RE = re.compile(
    r"^(?:(?:explain|say|tell\s+me|answer|reply|talk|speak|write|continue|do\s+it|it)\s+)?"
    r"(?:in\s+)?(?:kannada|kannadadalli|hindi|hindi\s+me|hindi\s+mein|"
    r"ಕನ್ನಡ|ಕನ್ನಡದಲ್ಲಿ|हिंदी|हिंदी\s+में)$"
)
_KANNADA_SCRIPT_LANG_ONLY_RE = re.compile(
    r"^(?:ದಯವಿಟ್ಟು\s+)?(?:ಕನ್ನಡದಲ್ಲಿ|ಕನ್ನಡ)"
    r"(?:\s+(?:ಹೇಳಿ|ಹೇಳು|ವಿವರಿಸಿ|ಮಾತನಾಡಿ|ಬರೆಯಿರಿ|ಉತ್ತರಿಸಿ|ಸಮಜಾಯಿಸಿ|ಅರ್ಥಮಾಡಿಸಿ))?$"
)
_HINDI_SCRIPT_LANG_ONLY_RE = re.compile(
    r"^(?:कृपया\s+)?(?:हिंदी|हिन्दी)(?:\s+में)?"
    r"(?:\s+(?:बताओ|बताइए|समझाओ|समझाइए|लिखो|लिखिए|जवाब\s+दो|उत्तर\s+दो|कहो|बोलो))?$"
)

_CHANNEL_ONLY_RE = re.compile(
    r"^(?:"
    r"(?:i|we)\s+(?:got|received|saw|had)\s+(?:it|this|that|a\s+message)?\s*(?:on|via|through|in)\s+|"
    r"(?:it|this|that)\s+(?:was|is|came|arrived)\s+(?:on|via|through|in)\s+|"
    r"(?:it\s+|this\s+)?(?:was\s+|is\s+|came\s+|came\s+on\s+|received\s+on\s+|got\s+(?:it\s+)?on\s+)?"
    r"(?:on\s+|via\s+|through\s+|from\s+)?"
    r")?"
    r"(?:(?:a|an|the)\s+)?"
    r"(?P<channel>whats\s*app|whatsapp|sms|text\s+message|email|e-mail|mail|gmail)"
    r"(?:\s+message)?$"
)

_FOLLOW_UP_PATTERNS = (
    (
        "example",
        re.compile(
            r"^(?:give|show|tell)(?:\s+me)?(?:\s+an?)?\s+example(?:\s+please)?$|"
            r"^an?\s+example$|^example(?:\s+please)?$|^for\s+example$|"
            r"^what\s+is\s+an\s+example$|^show\s+me$|"
            r"^ಉದಾಹರಣೆ(?:\s+ಕೊಡಿ)?$|^उदाहरण(?:\s+दो|\s+दीजिए)?$"
        ),
    ),
    (
        "prevention",
        re.compile(
            r"^(?:how\s+(?:can|do)\s+i\s+)?(?:prevent|avoid|protect\s+(?:myself|my\s*self))"
            r"(?:\s+(?:it|this|that|scams?|fraud))?(?:\s+tips)?(?:\s+please)?$|"
            r"^how\s+to\s+(?:prevent|avoid|stay\s+safe)(?:\s+(?:it|this|that|scams?))?$|"
            r"^prevention(?:\s+tips)?$|^safety\s+tips$|^how\s+do\s+i\s+stay\s+safe$|"
            r"^how\s+can\s+i\s+stay\s+safe$|^stay\s+safe$|^how\s+can\s+i\s+protect\s+myself$|"
            r"^how\s+do\s+i\s+avoid\s+(?:it|this|that|fraud|scams?)$|"
            r"^ತಡೆಗಟ್ಟುವುದು(?:\s+ಹೇಗೆ)?$|^ಹೇಗೆ\s+ತಡೆಗಟ್ಟುವುದು$|"
            r"^बचाव(?:\s+कैसे)?$|^कैसे\s+बचें$|^बचाव\s+कैसे\s+करें$"
        ),
    ),
    (
        "simple",
        re.compile(
            r"^(?:explain\s+)?(?:it\s+)?(?:in\s+)?(?:simple|simple\s+words|"
            r"simple\s+language|easy\s+words|easy\s+language|briefly|short(?:ly)?)"
            r"(?:\s+please)?$|^explain\s+simply(?:\s+please)?$|^explain\s+in\s+simple\s+words$|"
            r"^simple\s+explanation$|^in\s+simple\s+words$|^simple$|^easy$|^simply$|"
            r"^short\s+answer$|^ಸರಳವಾಗಿ(?:\s+ಹೇಳಿ)?$|"
            r"^ಸರಳ\s+ಭಾಷೆಯಲ್ಲಿ(?:\s+ಹೇಳಿ)?$|"
            r"^आसान\s+भाषा\s+में(?:\s+बताओ)?$|^आसानी\s+से\s+समझाओ$|^सरल\s+भाषा\s+में$"
        ),
    ),
    (
        "steps",
        re.compile(
            r"^what\s+should\s+i\s+do(?:\s+now|\s+next)?$|^what\s+shall\s+i\s+do(?:\s+now)?$|"
            r"^what\s+do\s+i\s+do(?:\s+now|\s+next)?$|^what\s+can\s+i\s+do(?:\s+now|\s+next)?$|"
            r"^what\s+to\s+do(?:\s+now|\s+next)?$|^what\s+now$|^what\s+next$|"
            r"^what\s+happens\s+next$|^next(?:\s+steps?)?$|^then\s+what$|^how$|"
            r"^how\s+do\s+i\s+fix(?:\s+it)?$|^how\s+to\s+fix(?:\s+it)?$|"
            r"^steps$|^give\s+me\s+(?:the\s+)?steps$|^tell\s+me\s+(?:what\s+to\s+do|the\s+steps)$|"
            r"^what\s+should\s+we\s+do(?:\s+now|\s+next)?$|"
            r"^enu\s+madbeku$|^enu\s+madali$|^munde\s+enu$|"
            r"^ಮುಂದೇನು$|^ಈಗ\s+ಏನು\s+ಮಾಡಬೇಕು$|^ಏನು\s+ಮಾಡಬೇಕು$|"
            r"^अब\s+क्या\s+(?:करूं|करूँ|करें)$|^आगे\s+क्या\s+(?:करूं|करूँ|करें)$|^क्या\s+(?:करूं|करूँ|करें)$"
        ),
    ),
    (
        "why",
        re.compile(
            r"^why$|^why\s+is\s+(?:it|this|that)(?:\s+(?:risky|dangerous|a\s+scam|bad|flagged))?$|"
            r"^why\s+(?:is|was)\s+(?:it|this|that)\s+(?:risky|dangerous|a\s+scam|bad|flagged)$|"
            r"^why\s+does\s+(?:it|this|that)\s+happen$|^why\s+do\s+scammers\s+do\s+(?:it|this)$|"
            r"^what\s+is\s+the\s+reason$|^how\s+does\s+(?:it|this|this\s+scam)\s+work$|"
            r"^ಏಕೆ(?:\s+ಹೀಗೆ)?$|^क्यों(?:\s+ऐसा)?$"
        ),
    ),
    (
        "more",
        re.compile(
            r"^(?:tell\s+me\s+)?more(?:\s+(?:about\s+it|details|information|info|please))?$|"
            r"^tell\s+me\s+more$|^more\s+(?:details|information|info)$|^explain\s+more$|"
            r"^continue(?:\s+please)?$|^go\s+on$|^anything\s+else$|"
            r"^what\s+else(?:\s+should\s+i\s+know)?$|^ಇನ್ನಷ್ಟು(?:\s+ಹೇಳಿ)?$|"
            r"^और\s+बताओ$|^और\s+जानकारी\s+दो$"
        ),
    ),
    (
        "again",
        re.compile(
            r"^(?:say\s+)?(?:it\s+)?again$|^repeat(?:\s+(?:it|that))?$|^say\s+that\s+again$|"
            r"^once\s+more$|^ಮತ್ತೆ(?:\s+ಹೇಳಿ)?$|^फिर\s+से(?:\s+बताओ)?$"
        ),
    ),
    (
        "yes",
        re.compile(r"^(?:yes|yeah|yep|yup|ya|sure|haan|ha|houdu|aaytu|ಸರಿ|ಹೌದು|हाँ|हां|जी\s+हाँ)(?:\s+please)?$"),
    ),
    (
        "no",
        re.compile(r"^(?:no|nope|nah|not\s+now|no\s+thanks|no\s+thank\s+you|illa|beda|ಇಲ್ಲ|ಬೇಡ|नहीं|नही|जी\s+नहीं)$"),
    ),
    (
        "okay",
        re.compile(
            r"^(?:ok|okay|k|alright|all\s+right|got\s+it|i\s+see|fine|hmm+|achha|theek\s+hai|thik\s+hai|"
            r"ಸರಿ|ठीक\s+है)(?:\s+(?:thanks|thank\s+you))?$"
        ),
    ),
)

_DIGIT_RUN_RE = re.compile(r"(?<!\d)(?:\d[\s-]?){4,}\d?(?!\d)")
_URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_SECRET_AFTER_RE = re.compile(
    r"\b(otp|one[-\s]?time\s+password|pin|cvv|password|passcode|password|verification\s+code|"
    r"card\s+number|aadhaar|aadhar|pan)\b\s*(?:is|was|:|=|number|no\.?)?\s*([^\s,;]{3,})",
    re.IGNORECASE,
)
_SENSITIVE_WORD_RE = re.compile(
    r"\b(?:otp|password|passcode|pin|cvv|card\s+number|aadhaar|aadhar|net\s*banking)\b",
    re.IGNORECASE,
)


def clean_text(value: object, max_chars: int = MAX_QUESTION_CHARS) -> str:
    if not isinstance(value, str):
        value = "" if value is None else str(value)
    cleaned = _CONTROL_RE.sub(" ", value).strip()
    return cleaned[:max_chars]


def normalise_match(value: object) -> str:
    text = clean_text(value).lower().replace("\u2019", "'")
    for pattern, replacement in _CONTRACTIONS:
        text = re.sub(pattern, replacement, text)
    text = _PUNCT_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    # Friendly handling of repeated letters ("hiii", "hellooo", "thank youuu").
    text = _ELONGATION_RE.sub(r"\1", text)
    return text


def tokens_of(value: object) -> set[str]:
    text = normalise_match(value)
    raw = set(_WORD_RE.findall(text))
    tokens = set(raw)
    for token in raw:
        if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            tokens.add(token[:-1])
        if len(token) > 4 and token.endswith("es"):
            tokens.add(token[:-2])
    return tokens


def detect_script_language(value: object) -> str:
    text = clean_text(value)
    if _KANNADA_RE.search(text):
        return "kn"
    if _DEVANAGARI_RE.search(text):
        return "hi"
    return ""


def detect_language(value: object) -> str:
    """Return en, kn or hi for a question, using script then romanised cues."""
    text = clean_text(value)
    script = detect_script_language(text)
    if script:
        return script
    tokens = set(_WORD_RE.findall(text.lower()))
    has_kn = bool(tokens & _KANNADA_STRONG_TOKENS)
    has_hi = bool(tokens & _HINDI_STRONG_TOKENS)
    if has_kn and not has_hi:
        return "kn"
    if has_hi and not has_kn:
        return "hi"
    return "en"


_LANGUAGE_TOPIC_WORDS_RE = re.compile(
    r"\b(?:work|works|working|model|models|sms|support|supports|understand|"
    r"understands|validated|accuracy|detect|detects|handle|handles|trained|"
    r"training|multilingual)\b"
)
_LANGUAGE_PHRASE_KN_RE = re.compile(
    r"\b(?:in\s+|via\s+|through\s+)?(?:kannad(?:a|adalli|alli)|kannada\s+(?:me|mein|bhashe|madhyam))\b"
)
_LANGUAGE_PHRASE_HI_RE = re.compile(
    r"\b(?:in\s+|via\s+|through\s+)?hindi(?:\s+(?:me|mein|bhasha|bhashe|madhyam))?\b"
)
_LANGUAGE_PHRASE_EN_RE = re.compile(
    r"\b(?:in\s+|via\s+|through\s+)?english(?:\s+(?:me|mein|madhyam))?\b"
)
_LANGUAGE_COMMAND_RE = re.compile(
    r"^(?:please\s+|kripya\s+|dayavittu\s+)?(?:"
    r"explain|say|tell\s+me|answer|reply|talk|speak|write|continue|do\s+it|it|"
    r"batao|bataiye|bata|bataao|samjhao|samjhaiye|samjhaye|helu|heli|kodu|hegidira|"
    r"hegiddira)\b\s*"
)
_LANGUAGE_FILLER_WORDS = {
    "please",
    "kripya",
    "dayavittu",
    "swalpa",
    "a",
    "an",
    "the",
    "to",
    "me",
    "mein",
    "in",
    "via",
    "through",
    "bhashe",
    "madhyam",
    "bhasha",
}


def _strip_language_instructions(plain: str, lang: str) -> str:
    value = plain
    if lang == "kn":
        value = _LANGUAGE_PHRASE_KN_RE.sub(" ", value)
    elif lang == "hi":
        value = _LANGUAGE_PHRASE_HI_RE.sub(" ", value)
    else:
        value = _LANGUAGE_PHRASE_EN_RE.sub(" ", value)
    value = _SPACE_RE.sub(" ", value).strip()
    # A command verb at the start ("explain", "samjhao", ...) is part of the
    # language request, not the topic. Repeat once for phrases such as
    # "please explain simply in Kannada".
    for _ in range(2):
        updated = _LANGUAGE_COMMAND_RE.sub("", value, count=1).strip()
        if updated == value:
            break
        value = updated
    words = [word for word in value.split() if word not in _LANGUAGE_FILLER_WORDS]
    return " ".join(words).strip()


def extract_language_directive(value: object) -> tuple[str, str, bool]:
    """Separate an explicit 'explain in Kannada/Hindi' request from the topic.

    Questions that are *about* the model's language support (for example
    "Does it work in Kannada?") are deliberately not treated as a language
    switch, so they still reach the model-limitations topic.
    """
    text = clean_text(value)
    script = detect_script_language(text)
    plain = normalise_match(text)
    if script:
        if script == "kn" and _KANNADA_SCRIPT_LANG_ONLY_RE.match(plain):
            return "kn", "", True
        if script == "hi" and _HINDI_SCRIPT_LANG_ONLY_RE.match(plain):
            return "hi", "", True
        return script, text, True

    has_kn = bool(re.search(r"\bkannad(?:a|adalli|alli)?\b", plain))
    has_hi = bool(re.search(r"\bhindi\b", plain))
    has_en = bool(re.search(r"\benglish\b", plain))
    if not (has_kn or has_hi or has_en):
        return "en", text, False

    if _LANGUAGE_TOPIC_WORDS_RE.search(plain) and not _LANGUAGE_COMMAND_RE.match(plain):
        return "en", text, False

    language_only = bool(_LANGUAGE_ONLY_RE.match(plain)) or bool(
        re.fullmatch(
            r"(?:(?:please|kripya|dayavittu)\s+)?(?:in\s+)?english(?:\s+please)?",
            plain,
        )
    )
    if not language_only and not (
        _LANGUAGE_PHRASE_KN_RE.search(plain)
        or _LANGUAGE_PHRASE_HI_RE.search(plain)
        or _LANGUAGE_PHRASE_EN_RE.search(plain)
        or _LANGUAGE_COMMAND_RE.match(plain)
    ):
        # A bare mention of a language inside a longer English question (for
        # example "Kannada SMS model") is not a switch request.
        return "en", text, False

    lang = "kn" if has_kn else "hi" if has_hi else "en"
    remainder = "" if language_only else _strip_language_instructions(plain, lang)
    if language_only:
        remainder = ""
    return lang, remainder, True


def strip_leading_greeting(normalised: str) -> str:
    """Return the substantive remainder after a greeting, or empty string."""
    match = _GREETING_PREFIX_RE.match(normalised)
    if match:
        return match.group("rest").strip()
    return ""


def detect_injection(value: object) -> bool:
    lowered = clean_text(value).lower()
    return any(pattern in lowered for pattern in _INJECTION_PATTERNS)


def redact_for_memory(value: object, max_chars: int = 240) -> str:
    """Never retain raw OTPs, card numbers, URLs, e-mails or long messages."""
    text = clean_text(value, max_chars=max_chars * 2)
    text = _URL_RE.sub("[link]", text)
    text = _EMAIL_RE.sub("[email]", text)
    text = _DIGIT_RUN_RE.sub("[number]", text)
    text = _SECRET_AFTER_RE.sub(lambda m: f"{m.group(1)} [redacted]", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return text[:max_chars]


def is_sensitive_for_external(value: object) -> bool:
    """True if a question appears to carry a code, card number, link or secret."""
    text = clean_text(value)
    if _URL_RE.search(text) or _EMAIL_RE.search(text):
        return True
    if _DIGIT_RUN_RE.search(text):
        return True
    return bool(_SENSITIVE_WORD_RE.search(text))


def _channel_normalise(raw: str) -> str:
    token = raw.replace(" ", "")
    if token in {"whatsapp"}:
        return "whatsapp"
    if token in {"sms", "textmessage"}:
        return "sms"
    if token in {"email", "e-mail", "mail", "gmail"}:
        return "email"
    return ""


def channel_only(value: object) -> str:
    """Return whatsapp|sms|email when the turn only names a channel."""
    plain = normalise_match(value)
    match = _CHANNEL_ONLY_RE.match(plain)
    if not match:
        return ""
    return _channel_normalise(match.group("channel"))


def has_kannada_script(value: object) -> bool:
    return bool(_KANNADA_RE.search(clean_text(value)))


def has_devanagari_script(value: object) -> bool:
    return bool(_DEVANAGARI_RE.search(clean_text(value)))


def follow_up_variant(value: object) -> str:
    """Classify short contextual follow-ups such as yes/no/why/example."""
    plain = normalise_match(value)
    if not plain:
        return ""
    for name, pattern in _FOLLOW_UP_PATTERNS:
        if pattern.match(plain):
            return name
    return ""


# Expose compiled patterns for the orchestrator without duplicating them.
GREETING_RE = _GREETING_RE
HOW_ARE_YOU_RE = _HOW_ARE_YOU_RE
ARE_YOU_THERE_RE = _ARE_YOU_THERE_RE
WHO_ARE_YOU_RE = _WHO_ARE_YOU_RE
CAPABILITIES_RE = _CAPABILITIES_RE
THANKS_RE = _THANKS_RE
BYE_RE = _BYE_RE
RESET_RE = _RESET_RE
AMBIGUOUS_RE = _AMBIGUOUS_RE
LANGUAGE_ONLY_RE = _LANGUAGE_ONLY_RE
