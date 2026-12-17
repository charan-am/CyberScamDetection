"""Protection: Android app, browser extension, privacy and install/usage."""

from __future__ import annotations

import streamlit as st

from scamdetector import present

from .. import components as c, family
from . import extension_page, mobile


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


def _privacy_tab() -> None:
    st.markdown(
        c.section_header(
            "Privacy",
            "What happens to what you submit",
            "This site runs in two modes. Local mode keeps analysis on the machine; "
            "hosted mode processes text on the server for that request. Both are stated.",
        ),
        unsafe_allow_html=True,
    )
    st.write(present.privacy_note())
    st.markdown(present.local_privacy_note())
    st.markdown(present.hosted_privacy_note())
    st.markdown(
        c.defs(
            [
                ("Website storage", "No application database or message log"),
                ("FastAPI", "Stateless analysis; raw text is not echoed or logged"),
                ("Screenshots / QR", "Validated locally; the app does not retain images or payloads"),
                ("External reputation", "Off by default; explicit consent + server configuration required"),
                ("Android", "No inbox access, no message persistence, no analytics"),
                ("Browser extension", "Only the selection you trigger; no page or history access"),
                ("Transport", "HTTPS for deployed backends; cleartext only for loopback/emulator"),
                ("Sensitive codes", "Never enter a real OTP, PIN, CVV or account number"),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.callout(
            "Consent before any external request",
            "Reputation checks are off by default. The Android app can analyse "
            "locally without a network; hosted analysis happens only after you "
            "confirm the preview. The extension defaults to local analysis.",
            "good",
        ),
        unsafe_allow_html=True,
    )


def _install_tab() -> None:
    st.markdown(
        c.section_header(
            "Install and run",
            "Website, API, Android and extension",
            "Commands are for a checkout on this machine. Nothing is started automatically.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown("**Website (local)**")
    st.code("python -m streamlit run app/streamlit_app.py", language="powershell")
    st.markdown("**Shared FastAPI service (local)**")
    st.code(
        "uvicorn scamdetector.api:app --host 127.0.0.1 --port 8001",
        language="powershell",
    )
    st.markdown(
        "The Android emulator reaches the host at `10.0.2.2`; a physical phone needs "
        "your computer's LAN address and a trusted HTTPS endpoint for non-loopback traffic."
    )
    st.markdown("**Android app**")
    st.code(
        "cd android\n.\\gradlew.bat assembleDebug",
        language="powershell",
    )
    st.markdown(
        "Install `android/app/build/outputs/apk/debug/app-debug.apk`, open the app, "
        "then share a message into it from any messaging app. Local checks run "
        "without a backend."
    )
    st.markdown("**Browser extension**")
    st.code(
        "chrome://extensions → Developer mode → Load unpacked → browser-extension",
        language=None,
    )
    st.markdown(
        c.callout(
            "No accounts, no purchases",
            "Nothing on this page creates an account, buys a service or deploys a "
            "public backend. A public HTTPS deployment needs an explicit release "
            "decision and credentials.",
            "warn",
        ),
        unsafe_allow_html=True,
    )


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Protection · tools and privacy",
            "Set it up once, then check in the moment",
            "The Android Share & Analyze app, the browser context check, the privacy "
            "boundaries and the exact install steps. No background monitoring is used.",
        ),
        unsafe_allow_html=True,
    )

    android, extension, privacy, install, access = st.tabs(
        ["Android app", "Browser extension", "Privacy", "Install & usage", "Family & accessibility"]
    )
    with android:
        mobile.render(go)
    with extension:
        extension_page.render(go)
    with privacy:
        _privacy_tab()
    with install:
        _install_tab()
    with access:
        _accessibility_tab()
