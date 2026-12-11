"""Top navigation and lightweight query-string routing.

Streamlit reruns the whole script, so the selected page is kept in session
state. The ``page`` query parameter makes every section linkable (and lets the
headless visual verification capture each page), while the session copy keeps
pill clicks from being overwritten by a stale URL value.
"""

from __future__ import annotations

import streamlit as st

PAGES = (
    "Home",
    "Message Detection",
    "Cyber Awareness",
    "Mobile Protection",
    "Model Performance",
    "About",
)

SLUGS = {
    "Home": "home",
    "Message Detection": "detection",
    "Cyber Awareness": "awareness",
    "Mobile Protection": "mobile",
    "Model Performance": "performance",
    "About": "about",
}
SLUG_TO_PAGE = {slug: page for page, slug in SLUGS.items()}

_QUERY_SEEN = "_nav_query_seen"
_NAV_KEY = "nav"


def _query_page() -> str | None:
    value = st.query_params.get("page")
    if isinstance(value, list):
        value = value[0] if value else None
    return SLUG_TO_PAGE.get(str(value)) if value else None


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
