"""Primary navigation for the four-section V3.2 interface.

The public navigation is deliberately small: Home, Scan, Protection and
Resources. Every page that existed in an earlier release still has a home
inside one of these sections, and every old deep link keeps working through
:data:`LEGACY_SLUGS`.

Examples: ``?page=detection`` opens Scan, ``?page=assistant`` and
``?page=academy`` open Resources, ``?page=mobile`` opens Protection and
``?page=analytics`` opens the evidence part of Resources.
"""

from __future__ import annotations

import streamlit as st

PAGES = (
    "Home",
    "Scan",
    "Protection",
    "Resources",
)

SLUGS = {
    "Home": "home",
    "Scan": "scan",
    "Protection": "protection",
    "Resources": "resources",
}
SLUG_TO_PAGE = {slug: page for page, slug in SLUGS.items()}

#: Pre-V3.2 links keep working. Learning, evidence and about content now live
#: inside Resources; nothing that worked before returns a 404 or empty page.
LEGACY_SLUGS = {
    "detection": "scan",
    "scan-centre": "scan",
    "scanner": "scan",
    "learn": "resources",
    "about": "resources",
    "assistant": "resources",
    "academy": "resources",
    "awareness": "resources",
    "advisories": "resources",
    "incident": "resources",
    "mobile": "protection",
    "android": "protection",
    "extension": "protection",
    "privacy": "protection",
    "install": "protection",
    "performance": "resources",
    "analytics": "resources",
}
LEGACY_SLUG_TO_PAGE = {slug: SLUG_TO_PAGE[new] for slug, new in LEGACY_SLUGS.items()}
ALL_SLUG_TO_PAGE = {**SLUG_TO_PAGE, **LEGACY_SLUG_TO_PAGE}

#: Old in-session page labels (from earlier browser tabs) map to the sections.
LEGACY_PAGE_NAMES = {
    "Learn": "Resources",
    "About": "Resources",
    "Scan Centre": "Scan",
    "AI Assistant": "Resources",
    "Cyber Academy": "Resources",
    "Incident Response": "Resources",
    "Analytics": "Resources",
}

_QUERY_SEEN = "_nav_query_seen"
_NAV_KEY = "nav"


def _query_page() -> str | None:
    value = st.query_params.get("page")
    if isinstance(value, list):
        value = value[0] if value else None
    return ALL_SLUG_TO_PAGE.get(str(value)) if value else None


def goto(page: str) -> None:
    """Button callback: switch page before the next script run starts."""
    if page not in PAGES:
        return
    st.session_state[_NAV_KEY] = page
    st.query_params["page"] = SLUGS[page]
    st.session_state[_QUERY_SEEN] = SLUGS[page]


def _normalise_session_value() -> None:
    """Keep an old widget value from breaking the four-item pills."""
    current = st.session_state.get(_NAV_KEY)
    if current is not None and current not in PAGES:
        st.session_state[_NAV_KEY] = LEGACY_PAGE_NAMES.get(current, "Home")


def render_nav() -> str:
    """Draw the primary navigation and return the selected page label."""
    query_page = _query_page()
    seen = st.session_state.get(_QUERY_SEEN)

    # Apply the URL only on first load or when the URL itself changed. A pill
    # click must not be reverted by the URL value written on the previous run.
    if query_page is not None and (seen is None or seen != SLUGS[query_page]):
        st.session_state[_NAV_KEY] = query_page
    elif _NAV_KEY not in st.session_state:
        st.session_state[_NAV_KEY] = "Home"

    _normalise_session_value()

    with st.container(key="topnav"):
        selected = st.pills(
            "Primary navigation",
            list(PAGES),
            key=_NAV_KEY,
            label_visibility="collapsed",
            width="stretch",
            wrap=True,
        )

    if selected not in PAGES:
        selected = "Home"
    st.query_params["page"] = SLUGS[selected]
    st.session_state[_QUERY_SEEN] = SLUGS[selected]
    return selected
