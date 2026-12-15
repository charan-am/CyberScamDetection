"""Unit tests for the V3.2 four-section map and legacy deep-link compatibility."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2] / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from ui import navigation  # noqa: E402


def test_four_primary_sections_in_order():
    assert navigation.PAGES == ("Home", "Scan", "Protection", "Resources")


def test_slugs_are_unique_and_cover_every_page():
    assert len(set(navigation.SLUGS.values())) == len(navigation.PAGES)
    assert set(navigation.SLUGS) == set(navigation.PAGES)


def test_old_learn_and_about_deep_links_open_resources():
    expected = {
        "learn": "Resources",
        "about": "Resources",
        "awareness": "Resources",
        "performance": "Resources",
        "assistant": "Resources",
        "academy": "Resources",
        "incident": "Resources",
        "analytics": "Resources",
    }
    for old, page in expected.items():
        assert navigation.ALL_SLUG_TO_PAGE[old] == page


def test_v3_legacy_deep_links_still_resolve():
    expected = {
        "detection": "Scan",
        "mobile": "Protection",
    }
    for old, page in expected.items():
        assert navigation.ALL_SLUG_TO_PAGE[old] == page


def test_alias_slugs_resolve_to_their_section():
    expected = {
        "scan-centre": "Scan",
        "scanner": "Scan",
        "advisories": "Resources",
        "android": "Protection",
        "extension": "Protection",
        "privacy": "Protection",
        "install": "Protection",
    }
    for old, page in expected.items():
        assert navigation.ALL_SLUG_TO_PAGE[old] == page


def test_current_slugs_resolve_to_their_pages():
    for page, slug in navigation.SLUGS.items():
        assert navigation.ALL_SLUG_TO_PAGE[slug] == page


def test_old_session_page_labels_map_to_new_sections():
    assert navigation.LEGACY_PAGE_NAMES["Scan Centre"] == "Scan"
    assert navigation.LEGACY_PAGE_NAMES["AI Assistant"] == "Resources"
    assert navigation.LEGACY_PAGE_NAMES["Cyber Academy"] == "Resources"
    assert navigation.LEGACY_PAGE_NAMES["Incident Response"] == "Resources"
    assert navigation.LEGACY_PAGE_NAMES["Analytics"] == "Resources"
    assert navigation.LEGACY_PAGE_NAMES["Learn"] == "Resources"
    assert navigation.LEGACY_PAGE_NAMES["About"] == "Resources"


def test_unknown_slug_is_not_mapped():
    assert "does-not-exist" not in navigation.ALL_SLUG_TO_PAGE
