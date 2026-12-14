"""Unit tests for the V3.1 five-section map and legacy deep-link compatibility."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2] / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from ui import navigation  # noqa: E402


def test_five_primary_sections_in_order():
    assert navigation.PAGES == ("Home", "Scan", "Protection", "Learn", "About")


def test_slugs_are_unique_and_cover_every_page():
    assert len(set(navigation.SLUGS.values())) == len(navigation.PAGES)
    assert set(navigation.SLUGS) == set(navigation.PAGES)


def test_v3_legacy_deep_links_still_resolve():
    expected = {
        "detection": "Scan",
        "awareness": "Learn",
        "mobile": "Protection",
        "performance": "About",
        "assistant": "Learn",
        "academy": "Learn",
        "incident": "Learn",
        "analytics": "About",
    }
    for old, page in expected.items():
        assert navigation.ALL_SLUG_TO_PAGE[old] == page


def test_v31_alias_slugs_resolve_to_their_section():
    expected = {
        "scan-centre": "Scan",
        "scanner": "Scan",
        "advisories": "Learn",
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
    assert navigation.LEGACY_PAGE_NAMES["AI Assistant"] == "Learn"
    assert navigation.LEGACY_PAGE_NAMES["Cyber Academy"] == "Learn"
    assert navigation.LEGACY_PAGE_NAMES["Incident Response"] == "Learn"
    assert navigation.LEGACY_PAGE_NAMES["Analytics"] == "About"


def test_unknown_slug_is_not_mapped():
    assert "does-not-exist" not in navigation.ALL_SLUG_TO_PAGE
