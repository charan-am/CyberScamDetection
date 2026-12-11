"""Script-based routing for the detection interface.

The classifier was trained on English SMS only. This module inspects the writing
system of a message so that the interface does not send Kannada, Hindi or
materially mixed-script text through the English model and present the result as
reliable.

Routing is based on Unicode script, **not** on language identification. Latin-
script text is routed to the English classifier, but that does not prove the
message is English: Romanised Kannada, for example, is Latin script and cannot
be detected here. Only Kannada *script* is recognised as Kannada.
"""

from __future__ import annotations

import unicodedata

__all__ = [
    "detect_language",
    "kannada_ratio",
    "SUPPORTED_LANGUAGES",
    "KANNADA_ROUTE_SHARE",
    "MIXED_SCRIPT_SHARE",
]

KANNADA_START = 0x0C80
KANNADA_END = 0x0CFF

#: A message at or above this Kannada-letter share is routed as Kannada. This
#: keeps short English technical words (OTP, KYC, account) from flipping an
#: otherwise Kannada message into the English model.
KANNADA_ROUTE_SHARE = 0.30

#: Any non-Latin script at or above this share, mixed with Latin text, is
#: treated as materially mixed and is not scored by the English model.
MIXED_SCRIPT_SHARE = 0.10

#: Languages the interface recognises for routing purposes. Only English has a
#: trained classifier; Kannada content exists for awareness guidance.
SUPPORTED_LANGUAGES = ("en", "kn")


def _is_kannada(character: str) -> bool:
    return KANNADA_START <= ord(character) <= KANNADA_END


def _is_latin(character: str) -> bool:
    """Return True for Latin-script letters, including accented ones."""
    if character.isascii() and character.isalpha():
        return True
    return unicodedata.name(character, "").startswith("LATIN ")


def kannada_ratio(text: str) -> float:
    """Return the share of letters in *text* that are Kannada script.

    Digits, punctuation, emoji and spaces are ignored. An empty string, or one
    with no letters at all, returns 0.0.
    """
    letters = [character for character in text if character.isalpha()]
    if not letters:
        return 0.0
    kannada = sum(1 for character in letters if _is_kannada(character))
    return kannada / len(letters)


def _script_totals(text: str) -> tuple[int, int, int, int]:
    """Return ``(letters, kannada, latin, other_script)`` counts for *text*."""
    letters = [character for character in text if character.isalpha()]
    total = len(letters)
    kannada = sum(1 for character in letters if _is_kannada(character))
    latin = sum(1 for character in letters if _is_latin(character))
    other = total - kannada - latin
    return total, kannada, latin, other


def detect_language(text: str) -> str:
    """Classify the writing system of *text* for routing.

    Returns one of:

    ``"en"``
        Latin-script text. It is routed to the English classifier; this is not
        proof that the language is English.
    ``"kn"``
        Kannada is the dominant non-Latin script (at least
        :data:`KANNADA_ROUTE_SHARE` of letters).
    ``"mixed"``
        Materially mixed scripts, for example Kannada or Devanagari combined
        with Latin text. Not scored.
    ``"other"``
        A non-Latin script with no material Latin or Kannada component.
    ``"unknown"``
        No letters at all (digits, punctuation or emoji only). Not scored.

    Kannada wins from a 30% share of letters so that messages mixing Kannada
    with English brand names, "OTP" or "KYC" are still routed as Kannada.
    """
    total, kannada, latin, other = _script_totals(text)
    if total == 0:
        return "unknown"

    kannada_share = kannada / total
    latin_share = latin / total
    other_share = other / total

    if kannada_share >= KANNADA_ROUTE_SHARE:
        return "kn"
    if kannada and latin:
        # Kannada letters are present but below the dominant threshold, so the
        # message mixes scripts. Do not let the English model score it.
        return "mixed"
    if latin_share and other_share >= MIXED_SCRIPT_SHARE:
        return "mixed"
    if latin_share >= 0.50:
        return "en"
    if other:
        return "other"
    if kannada:
        return "kn"
    return "unknown"
