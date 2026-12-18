"""Bounded, in-memory conversation state for the assistant.

Only non-sensitive routing metadata is retained (see ``ConversationState``):
topic ids, intent names, a recognised channel, language, whether the assistant
already introduced itself and a turn counter. Raw user messages, OTPs, links,
e-mail addresses and credentials never enter this store, and nothing is written
to disk. Sessions expire after a short TTL and the total count is capped.
"""

from __future__ import annotations

import re
import threading
import time
from collections import OrderedDict
from dataclasses import replace
from typing import Callable

from .assistant_types import ConversationState

__all__ = [
    "SESSION_ID_PATTERN",
    "SessionStore",
    "normalise_session_id",
    "get_store",
    "clear_sessions",
]

SESSION_ID_PATTERN = r"^[A-Za-z0-9_-]{8,64}$"
_SESSION_ID_RE = re.compile(SESSION_ID_PATTERN)
MAX_SESSIONS = 512
SESSION_TTL_SECONDS = 1800.0


def normalise_session_id(value: object) -> str:
    """Return a validated opaque session id, or an empty string."""
    if not isinstance(value, str):
        return ""
    candidate = value.strip()
    if not _SESSION_ID_RE.fullmatch(candidate):
        return ""
    return candidate


class SessionStore:
    """Thread-safe, bounded LRU store with a monotonic TTL."""

    def __init__(
        self,
        max_sessions: int = MAX_SESSIONS,
        ttl_seconds: float = SESSION_TTL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_sessions = max(1, int(max_sessions))
        self.ttl_seconds = max(1.0, float(ttl_seconds))
        self._clock = clock
        self._entries: "OrderedDict[str, tuple[float, ConversationState]]" = OrderedDict()
        self._lock = threading.Lock()

    def _purge_locked(self, now: float) -> None:
        expired = [
            key
            for key, (stamp, _state) in self._entries.items()
            if now - stamp > self.ttl_seconds
        ]
        for key in expired:
            self._entries.pop(key, None)

    def load(self, session_id: object) -> ConversationState:
        key = normalise_session_id(session_id)
        if not key:
            return ConversationState()
        now = self._clock()
        with self._lock:
            self._purge_locked(now)
            item = self._entries.get(key)
            if item is None:
                return ConversationState()
            stamp, state = item
            if now - stamp > self.ttl_seconds:
                self._entries.pop(key, None)
                return ConversationState()
            self._entries.move_to_end(key)
            self._entries[key] = (now, state)
            return replace(state)

    def save(self, session_id: object, state: ConversationState) -> bool:
        key = normalise_session_id(session_id)
        if not key:
            return False
        now = self._clock()
        with self._lock:
            self._purge_locked(now)
            self._entries.pop(key, None)
            self._entries[key] = (now, replace(state))
            self._entries.move_to_end(key)
            while len(self._entries) > self.max_sessions:
                self._entries.popitem(last=False)
        return True

    def reset(self, session_id: object) -> bool:
        key = normalise_session_id(session_id)
        if not key:
            return False
        with self._lock:
            return self._entries.pop(key, None) is not None

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()

    def size(self) -> int:
        now = self._clock()
        with self._lock:
            self._purge_locked(now)
            return len(self._entries)


_DEFAULT_STORE = SessionStore()


def get_store() -> SessionStore:
    return _DEFAULT_STORE


def clear_sessions() -> None:
    _DEFAULT_STORE.clear()
