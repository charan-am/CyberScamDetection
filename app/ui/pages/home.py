"""V3.2 Home: one promise, three scan groups and one protection section.

The page is deliberately short. Evidence, research and model metrics live in
Resources; the scan itself lives in Scan. Nothing on this page pretends that a
result is a guarantee of safety.
"""

from __future__ import annotations

import streamlit as st

from .. import art, components as c

_QUICK_SCANS = (
    (
        "Messages",
        "SMS, WhatsApp or email text",
        "SMS gets the trained English model; chat and email use rules only.",
        "SMS",
    ),
    (
        "Links",
        "A web address",
        "Structural checks only. The link is never opened.",
        "URL",
    ),
    (
        "Images & QR",
        "Screenshot or QR code",
        "Local OCR or decode; you review the text before any scan.",
        "Screenshot",
    ),
)

_PROTECTION = (
    (
        "Android Share & Analyze",
        "Share a suspicious message or screenshot from another app, review and "
        "redact it, then run local checks. Hosted analysis is optional.",
        "shield",
    ),
    (
        "CG Shield browser check",
        "Select text on a page or inspect the current page address. Nothing is "
        "read until you ask, and links are never opened automatically.",
        "search",
    ),
)


def render(go) -> None:
    def open_scan(group: str, mode: str | None = None) -> None:
        st.session_state.scan_group = group
        if mode is not None:
            st.session_state.scan_mode = mode
        go("Scan")

    st.markdown(
        f"""
<div class="cs-home-hero">
  <div class="cs-home-shield">{art.logo(38)}</div>
  <div class="cs-eyebrow">CG Smart Shield</div>
  <h1>Stay alert. Stay protected.</h1>
  <p class="cs-home-lead">
    Check a message, link, screenshot or QR code before you pay, call back or
    share a code.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )

    with st.container(key="home-cta"):
        st.button(
            "Start a scan",
            type="primary",
            key="home-scan",
            on_click=open_scan,
            args=("Messages", "SMS"),
            width="stretch",
        )

    st.markdown('<div class="cs-quick-label">Choose what you have</div>', unsafe_allow_html=True)
    with st.container(key="quick-scans"):
        columns = st.columns(3, gap="small")
        for column, (group, title, note, mode) in zip(columns, _QUICK_SCANS):
            with column:
                st.button(
                    f"{group} · {title}",
                    key=f"quick-{group.lower().replace(' & ', '-')}",
                    on_click=open_scan,
                    args=(group, mode),
                    help=note,
                    width="stretch",
                )

    st.markdown(
        c.callout(
            "Every result follows the same order",
            "What it looks like, why the app says so, and what to do next. Details "
            "stay in expanders, and no result ever says a message is safe.",
            "",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Protection where you read messages",
            "One Android app, one browser check",
            "Both tools are user-triggered, keep working locally, and never read your inbox or browsing history.",
        ),
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="medium")
    for column, (title, body, icon) in zip((left, right), _PROTECTION):
        with column:
            st.markdown(
                f'<div class="cs-protect-card"><div class="cs-feature-icon">{art.icon(icon, 20)}</div>'
                f"<h3>{c.esc(title)}</h3><p>{c.esc(body)}</p></div>",
                unsafe_allow_html=True,
            )
    st.button(
        "How protection works",
        key="home-protection",
        on_click=go,
        args=("Protection",),
        width="stretch",
    )

    st.markdown(
        c.callout(
            "Money already transferred?",
            "Call 1930 immediately, inform your bank, and file a complaint at "
            "cybercrime.gov.in. Keep screenshots and transaction references. "
            "Recovery is never guaranteed, and paid recovery agents are a second fraud.",
            "danger",
        ),
        unsafe_allow_html=True,
    )
    report_left, report_right = st.columns(2)
    with report_left:
        st.link_button("Call 1930", "tel:1930", width="stretch")
    with report_right:
        st.link_button("cybercrime.gov.in", "https://cybercrime.gov.in/", width="stretch")

    with st.expander("How the evidence layers work"):
        st.markdown(
            """
- **English SMS model:** a trained TF-IDF + logistic-regression classifier. Its
  score is uncalibrated and is shown only for SMS, never for WhatsApp, other chat
  text, email, URL, OCR or QR inputs.
- **Independent rules:** deterministic patterns such as OTP requests, payment
  pushes, fake jobs, investment promises, impersonation, KYC, loans and QR
  receive traps. They are warning signs, not proof of fraud.
- **URL structure:** lookalike domains, shorteners and embedded credentials are
  inspected as text. The link is never fetched.
- **Guidance:** curated awareness and a local assistant explain what to do next.
  No layer is merged into a single fraud probability.
"""
        )

    with st.expander("What this site does not claim"):
        st.markdown(
            """
- A no-indicators result is **not proof that a message is safe**.
- The 98.45% figure is a 2011 English SMS research measurement, not live
  detection accuracy and not a multilingual result.
- Kannada, Hindi and romanised patterns are keyword hints; no model was trained
  or evaluated on those languages.
- This is an educational prototype, not a bank tool, security product or
  substitute for official reporting.
"""
        )

    with st.expander("Privacy in one paragraph"):
        st.markdown(
            "Analysis happens only after you press a button. Text and images are "
            "held in memory for this session; the application does not write them "
            "to a database or log. External reputation checks are off by default "
            "and need explicit consent. Screenshots are processed locally. The "
            "Android app has no inbox permission, and the browser check sees only "
            "the text you select."
        )
