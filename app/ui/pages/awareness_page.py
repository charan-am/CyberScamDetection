"""Cyber awareness page: seven interactive categories and verified reporting channels."""

from __future__ import annotations

import streamlit as st

from scamdetector import awareness

from .. import components as c

LANGUAGES = {"English": "en", "ಕನ್ನಡ (Kannada)": "kn"}


def _reporting_block() -> None:
    try:
        info = awareness.load_reporting()
    except awareness.ContentError as exc:
        st.error(f"Reporting information could not be loaded: {exc}")
        return

    st.markdown(
        c.section_header(
            "Official channels · India",
            "Where to report cyber fraud",
            f"Official portals and helplines, last verified {info.last_verified}. "
            "Use the helpline immediately if money has already left your account.",
        ),
        unsafe_allow_html=True,
    )

    cards = []
    for channel in info.channels:
        phone = (
            f'<div class="cs-report-phone">Helpline <b>{c.esc(channel.phone)}</b></div>'
            if channel.phone
            else ""
        )
        note = f'<div class="cs-report-note">{c.esc(channel.note)}</div>' if channel.note else ""
        cards.append(
            f"""
  <div class="cs-report-card">
    <div class="cs-report-name">{c.esc(channel.name)}</div>
    <div class="cs-report-operator">{c.esc(channel.operator)}</div>
    <p>{c.esc(channel.purpose)}</p>
    <a class="cs-report-link" href="{c.esc(channel.url)}" target="_blank" rel="noopener noreferrer">
      Open official portal
    </a>
    {phone}
    {note}
  </div>"""
        )
    st.markdown(f'<div class="cs-report-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
    st.caption(info.disclaimer)


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Layer 3 · Awareness",
            "Know the pattern before you respond",
            "Seven curated categories covering the scams most often reported in "
            "India. Open a card for the example, warning signs, prevention steps "
            "and what to do if it already happened.",
        ),
        unsafe_allow_html=True,
    )

    control, note = st.columns([1, 1.6], gap="large")
    with control:
        choice = st.segmented_control(
            "Awareness language",
            list(LANGUAGES),
            default="English",
            key="awareness_language",
            width="stretch",
        )
    with note:
        st.caption(
            "This selector changes the awareness content only. The classifier "
            "itself works on English SMS; Kannada ML classification is not available."
        )

    language = LANGUAGES.get(choice or "English", "en")
    try:
        content = awareness.load_awareness(language)
    except awareness.ContentError as exc:
        st.error(f"The awareness content could not be loaded: {exc}")
        return

    if not content.reviewed:
        st.warning(
            content.review_note
            or "This translation has not yet been independently reviewed.",
            icon="🔎",
        )
    else:
        st.caption(f"Content last updated {content.last_updated} · no ML claim is made for this page.")

    st.markdown(
        f'<div class="cs-aw-meta"><b>{c.esc(content.language_name)}</b> · '
        f'{len(content.categories)} categories · curated awareness content, not a prediction.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        c.awareness_grid(content.categories, emergency=True),
        unsafe_allow_html=True,
    )

    _reporting_block()

    st.markdown(
        c.callout(
            "Awareness is not automated detection",
            "These categories are educational. This project does not classify a "
            "message into a scam type, does not monitor your SMS inbox and cannot "
            "confirm that any specific message is a crime.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
