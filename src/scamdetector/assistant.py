"""Local, knowledge-based cyber-safety assistant with optional external AI fallback.

The default assistant is **not** a language model. It retrieves curated answers
from a bundled knowledge base, keeps bounded and redacted session context, and
works without API keys. An operator may optionally enable a server-side LLM
adapter for unmatched, non-sensitive questions, but it is used only with the
visitor's explicit consent and every failure falls back to local guidance.

The question is always treated as untrusted data; instruction-like phrases are
detected and reported but never followed.
"""

from __future__ import annotations

from .assistant_engine import (
    LOCAL_NOTE,
    answer,
    external_ai_configured,
    reset_session,
)
from .assistant_kb import (
    BY_ID,
    CORE_SOURCES,
    ENTRIES,
    KNOWLEDGE_VERSION,
    entry_locale,
)
from .assistant_text import (
    clean_text as _clean_text,
    detect_injection as _detect_injection,
    normalise_match as _normalise_match,
    tokens_of as _tokens_of,
)
from .assistant_types import (
    Action,
    AssistantReply,
    ConversationState,
    KnowledgeEntry,
    LocalizedEntry,
    Source,
)

__all__ = [
    "Source",
    "Action",
    "LocalizedEntry",
    "KnowledgeEntry",
    "AssistantReply",
    "ConversationState",
    "ENTRIES",
    "KNOWLEDGE_VERSION",
    "LOCAL_NOTE",
    "ask",
    "topics",
    "related_entries",
    "reset_session",
    "external_ai_configured",
]

__version__ = KNOWLEDGE_VERSION


def topics() -> tuple[tuple[str, str], ...]:
    return tuple((entry.id, entry.title) for entry in ENTRIES)


def ask(
    question: object,
    *,
    session_id: object = "",
    reset: bool = False,
    external_ai_consent: bool = False,
) -> AssistantReply:
    """Answer a question locally, optionally using bounded session context.

    No network request is made unless the server operator configured an
    external AI provider, the question was unmatched by the local knowledge
    base, contains no obvious secrets, and ``external_ai_consent`` is true.
    """
    return answer(
        question,
        session_id=session_id,
        reset=reset,
        external_ai_consent=external_ai_consent,
    )


def related_entries(topic: str, limit: int = 3) -> tuple[KnowledgeEntry, ...]:
    entry = BY_ID.get(topic)
    if entry is None:
        return ()
    return tuple(BY_ID[item] for item in entry.related if item in BY_ID)[:limit]


# Backwards-compatible helpers used by older callers and tests.
def _normalise(text: object) -> str:
    return _clean_text(text)


def _tokens(text: object) -> set[str]:
    return _tokens_of(text)


def _injection(text: object) -> bool:
    return _detect_injection(text)


def _score(entry: KnowledgeEntry, tokens: set[str], lowered: str) -> int:
    plain = _normalise_match(lowered)
    score = 0
    for keyword in entry.keywords:
        keyword_plain = _normalise_match(keyword)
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
    return score
