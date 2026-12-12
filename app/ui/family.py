"""Family-safety and accessibility helpers.

The project does not monitor anyone. These helpers only adjust the local display
and provide short, reviewed-for-plain-language guidance. The Hindi strings are
marked as not native-reviewed; no claim is made otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "GUIDANCE",
    "GuidanceEntry",
    "EMERGENCY_STEPS",
    "ACCESSIBILITY_NOTE",
]

ACCESSIBILITY_NOTE = (
    "These settings change only this browser session. Nothing is saved, and no "
    "person is monitored, located or notified."
)


@dataclass(frozen=True)
class GuidanceEntry:
    language: str
    language_name: str
    reviewed: bool
    lines: tuple[str, ...]
    note: str


GUIDANCE: tuple[GuidanceEntry, ...] = (
    GuidanceEntry(
        "en",
        "English",
        True,
        (
            "Never share an OTP, PIN, CVV or password with anyone.",
            "Do not approve a UPI collect request you did not create.",
            "Open the official app or call the number on your card. Do not use a link from the message.",
            "If money has left your account, call 1930 and inform your bank immediately.",
        ),
        "Plain-language safety steps for family members.",
    ),
    GuidanceEntry(
        "kn",
        "ಕನ್ನಡ (Kannada)",
        False,
        (
            "ನಿಮ್ಮ OTP, ಪಿನ್, CVV ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಅನ್ನು ಯಾರಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
            "ನೀವು ಕೇಳದ UPI ಕಲೆಕ್ಟ್ ವಿನಂತಿಯನ್ನು ಅನುಮೋದಿಸಬೇಡಿ.",
            "ಸಂದೇಶದಲ್ಲಿರುವ ಲಿಂಕ್ ಬಳಸಬೇಡಿ; ಅಧಿಕೃತ ಆಪ್ ಅಥವಾ ಕಾರ್ಡ್‌ನಲ್ಲಿರುವ ಸಂಖ್ಯೆಯನ್ನು ಬಳಸಿ.",
            "ಹಣ ಕಳೆದುಹೋದರೆ ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಮತ್ತು ಬ್ಯಾಂಕ್‌ಗೆ ತಿಳಿಸಿ.",
        ),
        "Bundled Kannada awareness content is awaiting native-speaker review.",
    ),
    GuidanceEntry(
        "hi",
        "हिन्दी (Hindi)",
        False,
        (
            "अपना OTP, PIN, CVV या पासवर्ड किसी के साथ साझा न करें।",
            "जिस UPI कलेक्ट अनुरोध को आपने नहीं भेजा, उसे स्वीकार न करें।",
            "संदेश के लिंक का उपयोग न करें; आधिकारिक ऐप या कार्ड पर छपे नंबर का उपयोग करें।",
            "पैसा चला जाए तो तुरंत 1930 पर कॉल करें और अपने बैंक को बताएं।",
        ),
        "Draft Hindi guidance — not native-speaker reviewed.",
    ),
)

EMERGENCY_STEPS = (
    "Call 1930 now if money has left your account.",
    "Inform your bank and ask it to freeze the card or account.",
    "File a complaint at cybercrime.gov.in and keep the acknowledgement number.",
    "Do not pay a 'recovery agent'; official reporting is free.",
)
