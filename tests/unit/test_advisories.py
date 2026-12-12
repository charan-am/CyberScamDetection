"""Unit tests for curated advisories and their freshness labels."""

from __future__ import annotations

from datetime import date

import pytest

from scamdetector import advisories


@pytest.mark.unit
def test_advisories_have_provenance_and_https_sources():
    assert advisories.advisories()
    for item in advisories.advisories():
        assert item.source_name
        assert item.source_url.startswith("https://")
        assert item.last_checked
        assert item.summary
        assert item.actions


@pytest.mark.unit
def test_snapshot_date_is_an_iso_date():
    assert date.fromisoformat(advisories.SNAPSHOT_DATE)


@pytest.mark.unit
def test_unavailable_source_is_never_labelled_current():
    item = next(item for item in advisories.advisories() if item.check_status == "unavailable")
    assert advisories.advisory_status(item) == "unavailable"


@pytest.mark.unit
def test_freshness_decays_with_age():
    item = next(item for item in advisories.advisories() if item.check_status == "reachable")
    checked = date.fromisoformat(item.last_checked)
    assert advisories.advisory_status(item, checked) == "current"
    assert (
        advisories.advisory_status(
            item, checked.replace(year=checked.year + 1)
        )
        == "stale"
    )


@pytest.mark.unit
def test_invalid_date_returns_unknown():
    class Broken:
        check_status = "reachable"
        last_checked = "not-a-date"

    assert advisories.advisory_status(Broken()) == "unknown"


@pytest.mark.unit
def test_no_advisory_claims_a_live_alert_when_unavailable():
    for item in advisories.advisories():
        if item.check_status == "unavailable":
            assert "no specific alert" in item.note.lower() or "did not return" in item.note.lower()
