"""V3 Home page: AI CyberGuardian hero, channels and entry points."""

from __future__ import annotations

import streamlit as st

from .. import art, components as c, content

_FEATURES = (
    {
        "slug": "scan",
        "icon": "search",
        "title": "Scan Centre",
        "body": "SMS, WhatsApp, email, URL, screenshot OCR and QR in one place — with each layer labelled.",
        "cta": "Open the scanner",
        "page": "Scan Centre",
    },
    {
        "slug": "assistant",
        "icon": "book",
        "title": "AI Assistant",
        "body": "A local, curated cyber-safety guide. No paid API key and no external language model.",
        "cta": "Ask a question",
        "page": "AI Assistant",
    },
    {
        "slug": "protection",
        "icon": "shield",
        "title": "Protection",
        "body": "Family-friendly accessibility, the Android companion, verified advisories and awareness.",
        "cta": "Explore protection",
        "page": "Protection",
    },
    {
        "slug": "academy",
        "icon": "book",
        "title": "Cyber Academy",
        "body": "Beginner and Senior lessons, quizzes and identify-the-scam exercises with explanations.",
        "cta": "Start learning",
        "page": "Cyber Academy",
    },
    {
        "slug": "incident",
        "icon": "alert",
        "title": "Incident Response",
        "body": "A calm, locally generated checklist for the first hour after a suspected fraud.",
        "cta": "Get the checklist",
        "page": "Incident Response",
    },
    {
        "slug": "analytics",
        "icon": "chart",
        "title": "Analytics",
        "body": "Held-out model metrics, baselines, checksums and the V3 coverage matrix.",
        "cta": "View evidence",
        "page": "Analytics",
    },
)


def render(go) -> None:
    st.markdown(
        f"""
<div class="cs-hero">
  <div class="cs-hero-grid">
    <div>
      <div class="cs-eyebrow">AI CyberGuardian · personal cyber-safety ecosystem</div>
      <h1>Check the message.<br><span class="cs-grad">Keep the money.</span></h1>
      <p class="cs-lead">
        CyberScamDetection V3 brings a trained SMS classifier, independent warning
        rules, safe URL structure analysis, local OCR and QR decoding, an offline
        assistant and a practical incident checklist into one explainable platform.
      </p>
      <div class="cs-chips">
        <span class="cs-chip">SMS model · measured</span>
        <span class="cs-chip">Rules kept separate</span>
        <span class="cs-chip">No link fetching</span>
        <span class="cs-chip">Local OCR / QR</span>
        <span class="cs-chip">No message storage</span>
      </div>
    </div>
    <div class="cs-hero-art">{art.hero_art()}</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    with st.container(key="hero-cta"):
        first, second, third = st.columns([1.15, 1, 1])
        with first:
            st.button(
                "Scan something now",
                type="primary",
                key="hero-scan",
                on_click=go,
                args=("Scan Centre",),
                width="stretch",
            )
        with second:
            st.button(
                "Ask the AI Assistant",
                key="hero-assistant",
                on_click=go,
                args=("AI Assistant",),
                width="stretch",
            )
        with third:
            st.button(
                "I think I have been scammed",
                key="hero-incident",
                on_click=go,
                args=("Incident Response",),
                width="stretch",
            )

    st.markdown(
        c.stat_cards(
            [
                (
                    "98.45%",
                    "Held-out SMS accuracy",
                    "One evaluation on a test split never used for training or threshold choice.",
                ),
                (
                    "6",
                    "Input channels",
                    "SMS, WhatsApp, email, URL, screenshot and QR — with channel-specific limits.",
                ),
                (
                    f"{content.TEST_COUNT}+",
                    "Automated checks",
                    "Unit, API, UI, security and artifact tests; the exact count is shown on Analytics.",
                ),
                (
                    "0",
                    "Universal fraud scores invented",
                    "No single probability is claimed across channels. Every layer stays separate.",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "The accuracy figure is a 2011 English SMS research measurement, not live "
        "fraud-detection performance. The scanner does not turn rule matches or URL "
        "structure into a fraud probability."
    )

    st.markdown(
        c.section_header(
            "Ecosystem",
            "Six entry points, one honest evidence model",
            "Detection, education, family protection and incident response share the same service and the same limits.",
        ),
        unsafe_allow_html=True,
    )
    for index in range(0, len(_FEATURES), 3):
        columns = st.columns(3, gap="medium")
        for column, feature in zip(columns, _FEATURES[index : index + 3]):
            with column:
                with st.container(key=f"feature-{feature['slug']}"):
                    st.markdown(
                        c.feature_head(feature["icon"], feature["title"], feature["body"]),
                        unsafe_allow_html=True,
                    )
                    st.button(
                        f"{feature['cta']} →",
                        key=f"feature-go-{feature['slug']}",
                        on_click=go,
                        args=(feature["page"],),
                        width="stretch",
                    )

    st.markdown(
        c.section_header(
            "How V3 stays honest",
            "Three separate answers, never blended into one claim",
            "The model, the deterministic rules and the awareness guidance are different kinds of evidence.",
        ),
        unsafe_allow_html=True,
    )
    layer_one, layer_two, layer_three = st.columns(3, gap="medium")
    with layer_one:
        st.markdown(
            c.callout(
                "Layer 1 · SMS model only",
                "The TF-IDF logistic-regression model is applied only to SMS. Its "
                "score is uncalibrated and never called a probability.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    with layer_two:
        st.markdown(
            c.callout(
                "Layer 2 · Independent rules",
                "OTP requests, payment pushes, prizes, jobs, investment promises, "
                "impersonation and URL structure are separate deterministic checks.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    with layer_three:
        st.markdown(
            c.callout(
                "Layer 3 · Guidance",
                "Curated awareness, a local assistant and an incident checklist. "
                "Reading and next steps — not a predicted scam category.",
                "",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Safety first",
            "If money has already left your account",
            "Act quickly. Reporting early gives your bank and the authorities the best chance to act, though recovery is never guaranteed.",
        ),
        unsafe_allow_html=True,
    )
    report_col, help_col = st.columns([1.2, 1])
    with report_col:
        st.markdown(
            c.callout(
                "Report immediately",
                "Call 1930 and file a complaint at cybercrime.gov.in. Inform your "
                "bank and ask it to freeze the affected account or card. Do not pay "
                "a 'recovery agent'.",
                "danger",
            ),
            unsafe_allow_html=True,
        )
    with help_col:
        st.link_button("Open cybercrime.gov.in", "https://cybercrime.gov.in/", width="stretch")
        st.link_button("Open RBI Sachet", "https://sachet.rbi.org.in/", width="stretch")
    st.caption(
        "Never share an OTP, PIN, CVV or password — not with a bank, a delivery "
        "agent, a caller or this website."
    )
