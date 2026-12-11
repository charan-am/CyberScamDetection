"""Unit tests for safe, offline URL structure analysis.

The most important property is tested explicitly: analysing a URL must never
make a network request. These tests only parse strings.
"""

from __future__ import annotations

import pytest

from scamdetector.urls import analyze_url, extract_urls, is_probably_url


def _codes(report) -> list[str]:
    return [item.code for item in report.findings]


@pytest.mark.unit
@pytest.mark.parametrize("value", [None, "", "   ", 123])
def test_empty_or_non_string_input_is_invalid(value):
    report = analyze_url(value)
    assert report.valid is False
    assert report.status == "invalid"


@pytest.mark.unit
def test_control_characters_are_rejected():
    report = analyze_url("https://example.com/\x00login")
    assert report.valid is False
    assert "control_characters" in _codes(report)


@pytest.mark.unit
def test_dangerous_scheme_is_rejected():
    report = analyze_url("javascript://alert(1)")
    assert report.valid is False
    assert "dangerous_scheme" in _codes(report)


@pytest.mark.unit
def test_file_scheme_is_rejected():
    assert analyze_url("file:///etc/passwd").valid is False


@pytest.mark.unit
def test_missing_host_is_invalid():
    assert analyze_url("https://").valid is False


@pytest.mark.unit
def test_clean_https_url_has_no_structural_warning():
    report = analyze_url("https://www.example.com/account")
    assert report.valid is True
    assert report.status == "structural_only"
    assert report.registered_domain == "example.com"
    assert _codes(report) == ["no_structural_flags"]


@pytest.mark.unit
def test_http_is_flagged_as_unencrypted_but_still_analysed():
    report = analyze_url("http://example.com/")
    assert report.valid is True
    assert "plain_http" in _codes(report)


@pytest.mark.unit
def test_official_brand_domain_is_not_flagged_as_a_lookalike():
    report = analyze_url("https://www.sbi.co.in/")
    assert "brand_lookalike" not in _codes(report)
    assert report.registered_domain == "sbi.co.in"


@pytest.mark.unit
def test_brand_in_a_subdomain_is_flagged():
    report = analyze_url("https://sbi-kyc-verify.example/login")
    assert report.valid is True
    assert "brand_lookalike" in _codes(report)
    assert report.status == "structural_warnings"


@pytest.mark.unit
def test_shortener_is_flagged_and_destination_is_not_followed():
    report = analyze_url("http://bit.ly/abc123")
    assert "shortened" in _codes(report)
    assert "not follow" in " ".join(item.detail for item in report.findings)


@pytest.mark.unit
def test_raw_ip_address_is_flagged():
    report = analyze_url("http://192.168.0.1/login")
    assert report.is_ip is True
    assert "ip_address" in _codes(report)


@pytest.mark.unit
def test_embedded_credentials_are_flagged():
    report = analyze_url("https://user:secret@example.com/")
    assert report.has_credentials is True
    assert "embedded_credentials" in _codes(report)


@pytest.mark.unit
def test_non_numeric_port_does_not_crash_and_is_flagged():
    report = analyze_url("http://example.com:abc/")
    assert "invalid_port" in _codes(report)


@pytest.mark.unit
def test_out_of_range_port_is_flagged():
    report = analyze_url("http://example.com:99999/")
    assert "invalid_port" in _codes(report) or "unusual_port" in _codes(report)


@pytest.mark.unit
def test_unusual_port_is_a_warning():
    report = analyze_url("https://example.com:8080/")
    assert "unusual_port" in _codes(report)


@pytest.mark.unit
def test_punycode_domain_is_flagged():
    report = analyze_url("https://xn--pple-43d.com/")
    assert "punycode" in _codes(report)


@pytest.mark.unit
def test_suspicious_tld_is_a_warning():
    report = analyze_url("https://secure-paypal-login.top/verify")
    assert "unusual_tld" in _codes(report)


@pytest.mark.unit
def test_defanged_notation_is_normalised_for_inspection_only():
    report = analyze_url("hxxp://example[.]com/login")
    assert report.normalized.startswith("http://")
    assert "defanged" in _codes(report)


@pytest.mark.unit
def test_missing_scheme_is_assumed_https_for_inspection():
    report = analyze_url("example.com/login")
    assert "scheme_missing" in _codes(report)
    assert report.scheme == "https"


@pytest.mark.unit
def test_every_report_states_that_nothing_was_fetched():
    report = analyze_url("https://example.com/")
    assert "not opened" in report.note or "No network request" in report.note


@pytest.mark.unit
def test_analysis_never_calls_the_network(monkeypatch):
    calls: list[object] = []

    import socket

    def _fail(*args, **kwargs):  # pragma: no cover - must not run
        calls.append(args)
        raise AssertionError("URL analysis attempted a network request")

    monkeypatch.setattr(socket, "create_connection", _fail)
    monkeypatch.setattr(socket, "getaddrinfo", _fail)
    report = analyze_url("https://example.com/very/long/path?q=1")
    assert report.valid is True
    assert calls == []


@pytest.mark.unit
def test_extract_urls_deduplicates_and_trims_trailing_punctuation():
    text = "See https://a.example/x, then https://a.example/x and http://b.example/y."
    found = extract_urls(text)
    assert found == ("https://a.example/x", "http://b.example/y")


@pytest.mark.unit
def test_extract_urls_respects_limit():
    text = " ".join(f"https://example{index}.com" for index in range(10))
    assert len(extract_urls(text, limit=3)) == 3


@pytest.mark.unit
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("https://example.com", True),
        ("http://example.com", True),
        ("www.example.com", True),
        ("example.com/path", True),
        ("upi://pay?pa=a@b", True),
        ("just some words", False),
        ("", False),
        ("hello world.com", False),
    ],
)
def test_is_probably_url(value, expected):
    assert is_probably_url(value) is expected
