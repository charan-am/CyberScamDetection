"""Cross-platform consistency checks for the versioned V3.4 rule spec.

The same synthetic fixtures are run against the Python engine here and against
the browser extension engine in ``browser-extension/tests/fixtures.test.mjs``.
The Android JVM smoke test runs them against ``LocalRules.java``.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scamdetector.indicators import detect_indicators
from scamdetector.urls import analyze_url

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads((ROOT / "shared" / "protection-rules.v1.json").read_text(encoding="utf-8"))
FIXTURES = json.loads((ROOT / "shared" / "synthetic-fixtures.json").read_text(encoding="utf-8"))

URL_ALIASES = {
    "embedded_credentials": "credentials_in_url",
    "ip_address": "ip_literal",
    "encoded_host": "encoded",
}
#: Engine-specific detail codes that are not part of the shared canonical set.
URL_DETAIL_ONLY = {
    "idn_label",
    "plain_http",
    "no_structural_flags",
    "nested_url",
    "long_label",
    "unusual_tld",
}


@pytest.mark.unit
def test_spec_declares_versioned_rules_and_honest_status_labels():
    assert SPEC["spec_version"] == "1.0.0"
    assert SPEC["engine_version"] == "cg-local-rules-1.1.0"
    assert SPEC["max_text_chars"] >= 4000
    codes = {rule["code"] for rule in SPEC["text_rules"]}
    for required in (
        "otp_request",
        "upi_payment",
        "qr_request",
        "prize",
        "investment",
        "job",
        "digital_arrest",
        "parcel",
        "banking_kyc",
        "customer_care",
        "loan",
        "marketplace",
        "government_scheme",
        "romance_emergency",
        "urgent_payment",
        "credential_request",
        "advance_fee",
        "money_amount",
        "link",
    ):
        assert required in codes, required
    labels = SPEC["status_labels"]
    assert "Suspicious indicators detected" in labels["high"]
    assert "No suspicious indicators detected" in labels["clean"]
    assert "not proof of safety" in labels["clean"].lower()
    for forbidden in ("100% secure", "guaranteed safe", "definitely safe"):
        assert forbidden not in json.dumps(labels).lower()


@pytest.mark.unit
def test_fixture_channels_and_ids_are_valid():
    assert FIXTURES["spec_version"] == SPEC["spec_version"]
    channels = set(SPEC["channels"])
    seen = set()
    for item in FIXTURES["text"]:
        assert item["id"] not in seen
        seen.add(item["id"])
        assert item["channel"] in channels, item
        assert isinstance(item["expectCanonical"], list)
    for item in FIXTURES["url"]:
        assert item["id"] not in seen
        seen.add(item["id"])
        assert isinstance(item["warning"], bool)


@pytest.mark.unit
@pytest.mark.parametrize("item", FIXTURES["text"], ids=lambda item: item["id"])
def test_python_text_rules_match_shared_fixtures(item):
    found = detect_indicators(item["text"])
    got = sorted({entry.code for entry in found if entry.coverage == "en_reviewed"})
    assert got == sorted(item["expectCanonical"])


@pytest.mark.unit
@pytest.mark.parametrize("item", FIXTURES["url"], ids=lambda item: item["id"])
def test_python_url_rules_match_shared_fixtures(item):
    report = analyze_url(item["url"])
    canonical = set()
    for finding in report.findings:
        mapped = URL_ALIASES.get(finding.code, finding.code)
        if mapped in URL_DETAIL_ONLY:
            continue
        canonical.add(mapped)
    assert sorted(canonical) == sorted(item["expectCanonical"])
    assert (report.status == "structural_warnings") is item["warning"]
    assert "not" in report.note.lower()


@pytest.mark.unit
def test_python_and_extension_share_the_same_canonical_text_vocabulary():
    analyzer = (ROOT / "browser-extension" / "analyzer.mjs").read_text(encoding="utf-8")
    for rule in SPEC["text_rules"]:
        code = rule["code"]
        if code == "money_amount":
            continue
        # Every canonical spec code is referenced by the extension engine.
        assert code in analyzer, code
