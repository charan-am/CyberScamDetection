"""Unit tests for the consent-based reputation adapter.

No test performs a real network request. The checked paths use a fake
``requests.post``; one test asserts the client is only reached with consent.
"""

from __future__ import annotations

import pytest

from scamdetector import reputation


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv(reputation.PROVIDER_ENV, raising=False)
    monkeypatch.delenv(reputation.KEY_ENV, raising=False)


class _Response:
    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


@pytest.mark.unit
def test_without_consent_no_provider_is_contacted(monkeypatch):
    def _fail(*args, **kwargs):  # pragma: no cover - must not run
        raise AssertionError("reputation client was called without consent")

    monkeypatch.setattr("requests.post", _fail)
    result = reputation.check_reputation("https://example.com", consent=False)
    assert result.status == "not_checked"
    assert result.external_call_made is False
    assert "not checked" in result.detail


@pytest.mark.unit
def test_consent_without_configuration_does_not_call_out(monkeypatch):
    def _fail(*args, **kwargs):  # pragma: no cover - must not run
        raise AssertionError("reputation client was called without configuration")

    monkeypatch.setattr("requests.post", _fail)
    result = reputation.check_reputation("https://example.com", consent=True)
    assert result.status == "not_configured"
    assert result.external_call_made is False


@pytest.mark.unit
def test_provider_configured_requires_both_provider_and_key(monkeypatch):
    monkeypatch.setenv(reputation.PROVIDER_ENV, "google_safebrowsing")
    assert reputation.provider_configured() is None
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")
    assert reputation.provider_configured() == ("google_safebrowsing", "fake-key")


@pytest.mark.unit
def test_clean_verdict_does_not_imply_safety(monkeypatch):
    calls: list[dict] = []

    def _post(*args, **kwargs):
        calls.append(kwargs)
        return _Response(200, {})

    monkeypatch.setenv(reputation.PROVIDER_ENV, "google_safebrowsing")
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")
    monkeypatch.setattr("requests.post", _post)

    result = reputation.check_reputation("https://example.com", consent=True)
    assert result.status == "checked"
    assert result.verdict == "clean"
    assert "does not prove" in result.detail
    assert calls and calls[0]["verify"] is True
    assert calls[0]["allow_redirects"] is False


@pytest.mark.unit
def test_listed_verdict_is_reported(monkeypatch):
    monkeypatch.setenv(reputation.PROVIDER_ENV, "google_safebrowsing")
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")
    monkeypatch.setattr(
        "requests.post",
        lambda *a, **k: _Response(200, {"matches": [{"threatType": "MALWARE"}]}),
    )
    result = reputation.check_reputation("https://evil.example", consent=True)
    assert result.status == "checked"
    assert result.verdict == "listed"
    assert "Do not open" in result.detail


@pytest.mark.unit
def test_rate_limit_is_reported_without_a_verdict(monkeypatch):
    monkeypatch.setenv(reputation.PROVIDER_ENV, "google_safebrowsing")
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")
    monkeypatch.setattr("requests.post", lambda *a, **k: _Response(429, {}))
    result = reputation.check_reputation("https://example.com", consent=True)
    assert result.status == "error"
    assert result.verdict == "unknown"


@pytest.mark.unit
def test_provider_error_does_not_raise(monkeypatch):
    monkeypatch.setenv(reputation.PROVIDER_ENV, "google_safebrowsing")
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")

    def _boom(*args, **kwargs):
        raise TimeoutError("network down")

    monkeypatch.setattr("requests.post", _boom)
    result = reputation.check_reputation("https://example.com", consent=True)
    assert result.status == "error"
    assert "No conclusion" in result.detail


@pytest.mark.unit
def test_unsupported_provider_is_not_configured(monkeypatch):
    monkeypatch.setenv(reputation.PROVIDER_ENV, "some_other_provider")
    monkeypatch.setenv(reputation.KEY_ENV, "fake-key")
    result = reputation.check_reputation("https://example.com", consent=True)
    assert result.status == "not_configured"
