"""Whole-word and phrase matching for rule-based text analysis.

The rule layer must not treat a short keyword as a substring of an unrelated
word (``pin`` inside ``shopping``, ``won`` inside ``wonderful``, ``upi`` inside
``stupid``). This module centralises the boundary-aware matching used by
:mod:`scamdetector.explain` and :mod:`scamdetector.guidance`.

Terms are matched case-insensitively. A multi-word term matches any run of
whitespace between its words, so ``"lucky draw"`` also matches ``"lucky  draw"``.
"""

from __future__ import annotations

import re
from functools import lru_cache

__all__ = ["find_matches", "find_term_spans", "find_terms", "matches_term"]

# Word edges exclude letters, digits and underscore. Using an explicit set
# instead of ``\b`` keeps the behaviour predictable for terms next to numbers.
_LEFT_EDGE = r"(?<![0-9A-Za-z_])"
_RIGHT_EDGE = r"(?![0-9A-Za-z_])"


@lru_cache(maxsize=256)
def _pattern(term: str) -> re.Pattern[str]:
    words = [re.escape(word) for word in term.split()]
    if not words:
        raise ValueError("term must not be empty")
    body = r"\s+".join(words)
    return re.compile(_LEFT_EDGE + body + _RIGHT_EDGE, re.IGNORECASE)


def find_matches(text: str, term: str) -> list[re.Match[str]]:
    """Return every whole-word or phrase match of *term* in *text*."""
    return list(_pattern(term).finditer(text))


def matches_term(text: str, term: str) -> bool:
    """Return True when *term* appears as a whole word or complete phrase."""
    return _pattern(term).search(text) is not None


def find_terms(text: str, terms: tuple[str, ...]) -> list[str]:
    """Return the terms from *terms* that appear as whole words or phrases."""
    return [term for term in terms if matches_term(text, term)]


def find_term_spans(text: str, terms: tuple[str, ...]) -> list[tuple[int, int]]:
    """Return ``(start, end)`` spans for every match of *terms* in *text*."""
    spans: list[tuple[int, int]] = []
    for term in terms:
        spans.extend((match.start(), match.end()) for match in find_matches(text, term))
    return spans
