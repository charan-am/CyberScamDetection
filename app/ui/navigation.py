"""Primary navigation for the eight-section V3.0 interface.

Old deep links are preserved. ``?page=detection`` opens Scan Centre,
``?page=awareness`` and ``?page=mobile`` open Protection, and
``?page=performance`` opens Analytics.
"""

from __future__ import annotations

import streamlit as st

PAGES = (
    "Home",
    "Scan Centre",
    "AI Assistant",
    "Protection",
    "Cyber Academy",
    "Incident Response",
    "Analytics",
    "About",
)

SLUGS = {
    "Home": "home",
    "Scan Centre": "scan",
    "AI Assistant": "assistant",
    "Protection": "protection",
    "Cyber Academy": "academy",
    "Incident Response": "incident",
    "Analytics": "analytics",
    "About": "about",
}
SLUG_TO_PAGE = {slug: page for page, slug in SLUGS.items()}

#: Pre-V3 links keep working.
LEGACY_SLUGS = {
    "detection": "scan",
    "awareness": "protection",
    "mobile": "protection",
    "performance": "analytics",
}
LEGACY_SLUG_TO_PAGE = {slug: SLUG_TO_PAGE[new] for slug, new in LEGACY_SLUGS.items()}
ALL_SLUG_TO_PAGE = {**SLUG_TO_PAGE, **LEGACY_SLUG_TO_PAGE}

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
