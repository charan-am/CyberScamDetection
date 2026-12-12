"""Unit tests for the V3 navigation map and legacy deep-link compatibility."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2] / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from ui import navigation  # noqa: E402


def test_eight_primary_sections_in_order():
    assert navigation.PAGES == (
        "Home",
        "Scan Centre",
        "AI Assistant",
        "Protection",
        "Cyber Academy",
        "Incident Response",
        "Analytics",
        "About",
    )


def test_slugs_are_unique_and_cover_every_page():
    assert len(set(navigation.SLUGS.values())) == len(navigation.PAGES)
    assert set(navigation.SLUGS) == set(navigation.PAGES)


def test_legacy_deep_links_still_resolve():
    expected = {
        "detection": "Scan Centre",
        "awareness": "Protection",
        "mobile": "Protection",
        "performance": "Analytics",
    }
    for old, page in expected.items():
        assert navigation.ALL_SLUG_TO_PAGE[old] == page


def test_current_slugs_resolve_to_their_pages():
    for page, slug in navigation.SLUGS.items():
        assert navigation.ALL_SLUG_TO_PAGE[slug] == page


def test_unknown_slug_is_not_mapped():
    assert "does-not-exist" not in navigation.ALL_SLUG_TO_PAGE
