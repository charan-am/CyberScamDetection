"""Shared analysis service used by every interface.

The Streamlit app, the FastAPI backend and therefore the Android client must all
produce the same result for the same message. This module is the single place
that combines the model prediction, the exact linear explanation, the rule-based
signals and the curated awareness guidance. It contains no framework imports.

Privacy: the submitted text lives only in the returned :class:`Analysis` object
and is never written to disk or logged here.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import awareness, guidance
from .explain import Signal, detect_signals
from .language import detect_language
from .predict import (
    PredictionResult,
    is_probably_non_english,
    load_artifact,
    predict_message,
    validate_message,
)

__all__ = [
    "Analysis",
    "MODEL_LIMITATIONS",
    "NOT_SCORED_REASONS",
    "analyze_message",
]

#: Honest limits shown next to every interface. These are statements about the
#: project, not about a particular message.
MODEL_LIMITATIONS = (
    "Trained on English SMS from the 2011 UCI corpus; modern WhatsApp, RCS, "
    "email and voice-call scams are not represented.",
    "Kannada, other non-Latin scripts and materially mixed-script text are not "
    "scored by the English model.",
    "The raw score is uncalibrated; the 0-10 gauge is a display rescaling, not a "
    "probability and not a risk band.",
    "A 'ham' result is not proof that a message is safe.",
    "Rule indicators and awareness guidance are independent of the model and do "
    "not confirm that a message is fraudulent.",
)

NOT_SCORED_REASONS = {
    "kn": (
        "Kannada message detection is not available yet. The classifier was "
        "trained on English SMS only, so this message was not scored."
    ),
    "mixed": (
        "This message appears to mix writing systems. The classifier was trained "
        "on English SMS only, so this message was not scored."
    ),
    "other": (
        "This message is written in a script the app does not support for "
        "detection. The message was not scored."
    ),
    "unknown": (
        "This message contains no letters (for example, only digits, punctuation "
        "or emoji), so no language could be identified and it was not scored."
    ),
}


@dataclass(frozen=True)
class Analysis:
    """One complete analysis result, independent of any interface."""

    status: str
    script: str
    text: str
    prediction: PredictionResult | None
    signals: tuple[Signal, ...]
    categories: tuple[awareness.Category, ...]
    language_code: str
    reason: str | None = None
    non_english_warning: bool = False

    @property
    def scored(self) -> bool:
        return self.status == "scored"

    @property
    def insufficient_vocabulary(self) -> bool:
        """True when the model knew none of the message's words."""
        if self.prediction is None:
            return False
        return not self.prediction.top_positive and not self.prediction.top_negative


def _categories_for(
    signals: tuple[Signal, ...], text: str, language_code: str, limit: int = 3
) -> tuple[awareness.Category, ...]:
    """Select curated awareness topics; never a predicted scam category."""
    wanted = guidance.related_category_ids(
        [signal.code for signal in signals], text, limit=limit
    )
    content = awareness.load_awareness(language_code)
    by_id = {category.id: category for category in content.categories}
    return tuple(by_id[category_id] for category_id in wanted if category_id in by_id)


def analyze_message(text: object, artifact: dict | None = None) -> Analysis:
    """Validate, route and analyse one message.

    Raises :class:`scamdetector.predict.MessageValidationError` for empty,
    over-long or non-text input. The model is loaded lazily and only for text
    that is actually routed to the English classifier.
    """
    cleaned = validate_message(text)
    script = detect_language(cleaned)
    signals = tuple(detect_signals(cleaned))
    language_code = "kn" if script == "kn" else "en"
    categories = _categories_for(signals, cleaned, language_code)

    if script != "en":
        return Analysis(
            status="not_scored",
            script=script,
            text=cleaned,
            prediction=None,
            signals=signals,
            categories=categories,
            language_code=language_code,
            reason=NOT_SCORED_REASONS.get(
                script, NOT_SCORED_REASONS["other"]
            ),
        )

    prediction = predict_message(cleaned, artifact=artifact or load_artifact())
    return Analysis(
        status="scored",
        script=script,
        text=cleaned,
        prediction=prediction,
        signals=signals,
        categories=categories,
        language_code=language_code,
        non_english_warning=is_probably_non_english(cleaned),
    )
