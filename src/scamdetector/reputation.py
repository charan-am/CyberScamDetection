"""Optional, consent-based URL reputation adapter.

By default this module performs **no network request**. Reputation is checked
only when all of the following are true:

* the caller explicitly passes ``consent=True``;
* a provider is configured through the environment;
* an API key is present.

The submitted URL is sent to the provider. The project never fetches the URL
itself, never follows redirects and never downloads page content. HTTPS
certificate verification is left enabled.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone

__all__ = [
    "ReputationResult",
    "PROVIDER_ENV",
    "KEY_ENV",
    "provider_configured",
    "check_reputation",
]

PROVIDER_ENV = "SCAMDETECTOR_REPUTATION_PROVIDER"
KEY_ENV = "SCAMDETECTOR_REPUTATION_API_KEY"
SAFEBROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"


@dataclass(frozen=True)
class ReputationResult:
    status: str  # not_checked | not_configured | checked | error
    provider: str = "none"
    verdict: str = "unknown"  # clean | listed | unknown
    detail: str = ""
    checked_at: str | None = None

    @property
    def external_call_made(self) -> bool:
        return self.status == "checked"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def provider_configured() -> tuple[str, str] | None:
    """Return ``(provider, api_key)`` when one is fully configured."""
    provider = os.environ.get(PROVIDER_ENV, "").strip().lower()
    key = os.environ.get(KEY_ENV, "").strip()
    if provider in {"google_safebrowsing", "safebrowsing"} and key:
        return "google_safebrowsing", key
    return None


def _not_checked(detail: str) -> ReputationResult:
    return ReputationResult(
        status="not_checked",
        provider="none",
        verdict="unknown",
        detail=detail,
    )


def check_reputation(url: str, *, consent: bool = False) -> ReputationResult:
    """Check a URL with the configured provider, only with explicit consent."""
    if not consent:
        return _not_checked(
            "Structural analysis only — reputation not checked. External "
            "reputation needs explicit consent."
        )

    configured = provider_configured()
    if configured is None:
        return ReputationResult(
            status="not_configured",
            detail=(
                "Structural analysis only — reputation not checked. No external "
                "reputation provider and API key are configured on this server."
            ),
        )

    provider, key = configured
    if provider != "google_safebrowsing":
        return ReputationResult(
            status="not_configured",
            provider=provider,
            detail="The configured reputation provider is not supported.",
        )

    # Imported lazily so the core package has no hard dependency on requests.
    try:
        import requests
    except Exception:
        return ReputationResult(
            status="error",
            provider=provider,
            detail=(
                "Structural analysis only — the reputation client is unavailable. "
                "No URL was sent."
            ),
        )

    body = {
        "client": {
            "clientId": "cyberscamdetection",
            "clientVersion": "3.0.0",
        },
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url[:2048]}],
        },
    }
    try:
        response = requests.post(
            SAFEBROWSING_ENDPOINT,
            params={"key": key},
            json=body,
            timeout=(3.05, 7.0),
            verify=True,
            allow_redirects=False,
        )
        if response.status_code == 429:
            return ReputationResult(
                status="error",
                provider=provider,
                detail="The reputation provider rate-limited this server.",
                checked_at=_now(),
            )
        if response.status_code >= 400:
            return ReputationResult(
                status="error",
                provider=provider,
                detail=(
                    "The reputation provider returned an error. Structural "
                    f"analysis only (HTTP {response.status_code})."
                ),
                checked_at=_now(),
            )
        data = response.json()
        matches = data.get("matches") if isinstance(data, dict) else None
        if matches:
            return ReputationResult(
                status="checked",
                provider=provider,
                verdict="listed",
                detail=(
                    "The provider reports this URL in at least one threat list. "
                    "Do not open it. This is a provider signal, not a legal finding."
                ),
                checked_at=_now(),
            )
        return ReputationResult(
            status="checked",
            provider=provider,
            verdict="clean",
            detail=(
                "The provider returned no match. This does not prove the site is "
                "safe; a new or private scam page may not be listed yet."
            ),
            checked_at=_now(),
        )
    except Exception:
        return ReputationResult(
            status="error",
            provider=provider,
            detail=(
                "The reputation check failed or timed out. No conclusion was drawn."
            ),
            checked_at=_now(),
        )
