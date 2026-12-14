"""V3.1 Home: one clear promise, six quick scans and one protection section.

The page is deliberately short. Detailed evidence, model metrics and architecture
live on Learn, About and the expanders at the bottom of this page.
"""

from __future__ import annotations

import streamlit as st

from .. import art, components as c

_QUICK_SCANS = (
    ("SMS", "Text message", "The trained English SMS model plus rules."),
    ("WhatsApp", "Chat message", "Rules only; no model score is invented."),
    ("Email", "Email text", "Rules and URL structure, never the SMS model."),
    ("URL", "Web address", "Structural checks; the link is never opened."),
    ("Screenshot", "Image", "Local OCR, then you correct the text."),
    ("QR", "QR code", "Decoded as inert data; no payment is started."),
)

_PROTECTION = (
    (
        "Android Share & Analyze",
        "Share a suspicious message from any app. Review and redact it, run local "
        "checks, then choose whether to send it for hosted analysis.",
        "shield",
    ),
    (
        "Browser context check",
        "Select text on a page and choose “Analyze with CyberGuardian”. Only the "
        "selection you highlight is used, and only when you ask.",
        "search",
    ),
)


def render(go) -> None:
    def open_scan(mode: str) -> None:
        st.session_state.scan_mode = mode
        go("Scan")

    st.markdown(
        f"""
<div class="cs-home-hero">
  <div class="cs-home-shield">{art.logo(38)}</div>
  <div class="cs-eyebrow">AI CyberGuardian</div>
  <h1>Think before you click.</h1>
  <p class="cs-home-lead">
    Check a message, link, screenshot or QR code before you pay, call back or share a code.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )

    with st.container(key="home-cta"):
        st.button(
            "Scan a message, link or screenshot",
            type="primary",
            key="home-scan",
            on_click=open_scan,
            args=("SMS",),
            width="stretch",
        )

    st.markdown('<div class="cs-quick-label">Quick scan</div>', unsafe_allow_html=True)
    with st.container(key="quick-scans"):
        for start in range(0, len(_QUICK_SCANS), 3):
            columns = st.columns(3, gap="small")
            for column, (mode, title, note) in zip(columns, _QUICK_SCANS[start : start + 3]):
                with column:
                    st.button(
                        f"{mode} · {title}",
                        key=f"quick-{mode.lower()}",
                        on_click=open_scan,
                        args=(mode,),
                        help=note,
                        width="stretch",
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
        "Set up protection",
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
            "Recovery is never guaranteed, and paid “recovery agents” are a second fraud.",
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
  score is uncalibrated and is shown only for SMS, never for WhatsApp, email,
  URL, OCR or QR inputs.
- **Independent rules:** deterministic patterns such as OTP requests, payment
  pushes, fake jobs, investment promises, impersonation, KYC, loans and QR
  receive traps. They are warning signs, not proof of fraud.
- **URL structure:** lookalike domains, shorteners and embedded credentials are
  inspected as text. The link is never fetched.
- **Guidance:** curated awareness, a local assistant and an incident checklist
  explain what to do next. No layer is merged into a single fraud probability.
"""
        )

    with st.expander("What this site does not claim"):
        st.markdown(
            """
- A “no indicators” result is **not proof that a message is safe**.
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
            "Android app has no inbox permission, and the browser extension sees "
            "only the text you select."
        )
