"""Shared data types for the local conversational assistant."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

__all__ = [
    "Source",
    "Action",
    "LocalizedEntry",
    "KnowledgeEntry",
    "AssistantReply",
    "ConversationState",
]

LANGUAGE_CODES = ("en", "kn", "hi")
ALLOWED_CHANNELS = ("whatsapp", "sms", "email")
ALLOWED_INTENTS = (
    "",
    "topic",
    "greeting",
    "how_are_you",
    "are_you_there",
    "who_are_you",
    "capabilities",
    "thanks",
    "bye",
    "clarify",
    "channel",
    "language",
    "example",
    "prevention",
    "simple",
    "steps",
    "why",
    "more",
    "again",
    "yes",
    "no",
    "okay",
    "fallback",
    "external_ai",
)


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    note: str = ""


@dataclass(frozen=True)
class Action:
    label: str
    href: str
    kind: str = "internal"  # internal | external | tel | download


@dataclass(frozen=True)
class LocalizedEntry:
    """Draft translation of a knowledge entry.

    Translations are machine-drafted and explicitly marked unreviewed; the
    assistant never claims native-speaker review. The English SMS model's
    language scope is unaffected by translated guidance.
    """

    summary: str
    steps: tuple[str, ...]
    simple: str = ""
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
    example: str = ""
    prevention: tuple[str, ...] = ()
    simple: str = ""
    why: str = ""
    actions: tuple[Action, ...] = ()
    quick_replies: tuple[str, ...] = ()
    locales: tuple[tuple[str, LocalizedEntry], ...] = ()


@dataclass(frozen=True)
class AssistantReply:
    answer: str
    steps: tuple[str, ...]
    sources: tuple[Source, ...]
    matched_topic: str
    match_quality: str  # strong | related | fallback | clarify | conversational | external_ai
    note: str
    injection_detected: bool = False
    knowledge_version: str = "2026-12-18"
    external_ai_used: bool = False
    external_ai_configured: bool = False
    actions: tuple[Action, ...] = ()
    quick_replies: tuple[str, ...] = ()
    context: dict[str, Any] = field(default_factory=dict)
    language: str = "en"
    session_id: str = ""


@dataclass
class ConversationState:
    """Bounded, sanitised conversation memory. Never written to disk.

    Only non-sensitive routing metadata is retained: topic ids, intent names,
    a recognised channel, language, whether the assistant has introduced itself
    and a bounded turn counter. Raw user messages are never stored here.
    """

    last_topic: str = ""
    last_intent: str = ""
    pending_topic: str = ""
    channel: str = ""
    introduced: bool = False
    language: str = "en"
    turns: int = 0

    def context_snapshot(self) -> dict[str, Any]:
        """Public, non-sensitive context that may be echoed by the client."""
        last_topic = self.last_topic if self.last_topic else ""
        pending_topic = self.pending_topic if self.pending_topic else ""
        return {
            "last_topic": last_topic,
            "last_intent": self.last_intent,
            "pending_topic": pending_topic,
            "channel": self.channel if self.channel in ALLOWED_CHANNELS else "",
            "introduced": bool(self.introduced),
            "language": self.language if self.language in LANGUAGE_CODES else "en",
            "turns": min(max(int(self.turns), 0), 20),
        }

    # Backwards-compatible alias for earlier callers.
    def snapshot(self) -> dict[str, Any]:
        return self.context_snapshot()
