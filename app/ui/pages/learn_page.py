"""Learn: assistant, Academy, awareness, advisories and incident response.

The five public tabs keep every V3.0 learning surface reachable while the site
navigation stays at five sections.
"""

from __future__ import annotations

import streamlit as st

from scamdetector import advisories

from .. import components as c, v3components as v3
from . import academy_page, assistant_page, awareness_page, incident_page


def _advisories() -> None:
    st.markdown(
        c.section_header(
            "Threat intelligence",
            "Curated advisories with provenance",
            "This is not a live threat feed. Each card names its official source, "
            "the date this project last checked it, and whether it was reachable.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.callout(
            "Read the freshness label",
            "A 'current' label means the bundled guidance is recent relative to "
            "the snapshot date. It does not mean a new threat was detected. "
            "'Unavailable' means the source could not be retrieved and no "
            "content is fabricated in its place.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.advisory_grid(advisories.advisories()), unsafe_allow_html=True)
    st.caption(
        f"Bundled snapshot: {advisories.SNAPSHOT_DATE}. Always verify at the "
        "named official source before acting on a specific alert."
    )


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Learn · understand the pattern",
            "Guidance you can use after the scan",
            "Ask a question, take a short lesson, read the awareness library, check "
            "curated advisories, or open the first-hour checklist if something has "
            "already happened.",
        ),
        unsafe_allow_html=True,
    )

    ask, academy, awareness, advisory, incident = st.tabs(
        ["Ask the assistant", "Cyber Academy", "Awareness library", "Advisories", "Incident Response"]
    )
    with ask:
        assistant_page.render(go)
    with academy:
        academy_page.render(go)
    with awareness:
        awareness_page.render(go)
    with advisory:
        _advisories()
    with incident:
        incident_page.render(go)
