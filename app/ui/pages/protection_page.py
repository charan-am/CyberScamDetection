"""Protection page: family safety, accessibility, Android, advisories and awareness."""

from __future__ import annotations

import streamlit as st

from scamdetector import advisories

from .. import components as c, family, v3components as v3
from . import awareness_page, mobile


def _accessibility_tab() -> None:
    st.markdown(
        c.section_header(
            "Family safety · accessibility",
            "Large type, high contrast and simple language",
            "These controls change only this browser session. Nothing is stored and "
            "no person is monitored.",
        ),
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="large")
    with left:
        st.toggle(
            "Larger text and controls",
            key="access_large_type",
            help="Increases the base text size and button height for easier reading.",
        )
        st.toggle(
            "High contrast",
            key="access_high_contrast",
            help="Strengthens borders and text contrast on the dark interface.",
        )
    with right:
        st.markdown(
            c.callout(
                "No surveillance",
                "This project does not read SMS, track location, forward messages, "
                "monitor another person or notify anyone automatically. Family safety "
                "here means shared knowledge, not watching someone.",
                "good",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Emergency access",
            "If money has already moved",
            "Use official channels. There is no guaranteed recovery, and paid recovery agents are a second fraud.",
        ),
        unsafe_allow_html=True,
    )
    steps = "".join(f"<li>{c.esc(item)}</li>" for item in family.EMERGENCY_STEPS)
    st.markdown(f'<div class="cs-v3-actions"><ul>{steps}</ul></div>', unsafe_allow_html=True)
    first, second = st.columns(2)
    with first:
        st.link_button("Call 1930", "tel:1930", width="stretch")
    with second:
        st.link_button("cybercrime.gov.in", "https://cybercrime.gov.in/", width="stretch")

    st.markdown(
        c.section_header(
            "Simple language",
            "Guidance in English, Kannada and Hindi",
            "Kannada content is bundled and awaiting native-speaker review; Hindi is a draft. The review status is shown, not hidden.",
        ),
        unsafe_allow_html=True,
    )
    options = {entry.language_name: entry for entry in family.GUIDANCE}
    chosen = st.radio(
        "Language",
        list(options),
        horizontal=True,
        key="family_language",
        label_visibility="collapsed",
    )
    entry = options[chosen]
    lines = "".join(f"<li>{c.esc(item)}</li>" for item in entry.lines)
    badge = (
        '<span class="cs-v3-badge cs-v3-good">reviewed</span>'
        if entry.reviewed
        else '<span class="cs-v3-badge cs-v3-warn">review pending</span>'
    )
    st.markdown(
        f'<div class="cs-v3-language"><div class="cs-v3-overview-head">{badge}'
        f'<span>{c.esc(entry.note)}</span></div><ul>{lines}</ul></div>',
        unsafe_allow_html=True,
    )
    st.caption(family.ACCESSIBILITY_NOTE)


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "AI CyberGuardian · Protection",
            "Protection for the moment, and for the family",
            "Accessible guidance, the Android companion, curated advisories and the "
            "awareness library in one section. No background monitoring is used.",
        ),
        unsafe_allow_html=True,
    )

    tab_access, tab_mobile, tab_advisories, tab_awareness = st.tabs(
        ["Family & accessibility", "Android app", "Threat advisories", "Awareness library"]
    )
    with tab_access:
        _accessibility_tab()
    with tab_mobile:
        mobile.render(go)
    with tab_advisories:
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
    with tab_awareness:
        awareness_page.render(go)
