"""Home page: hero, headline statistics, feature entry points and safety strip."""

from __future__ import annotations

import streamlit as st

from .. import art, components as c, content


def render(go) -> None:
    st.markdown(
        f"""
<div class="cs-hero">
  <div class="cs-hero-grid">
    <div>
      <div class="cs-eyebrow">Explainable AI · cyber awareness · India</div>
      <h1>Think Before<br><span class="cs-grad">You Click.</span></h1>
      <p class="cs-lead">
        An AI-powered second opinion for suspicious SMS. CyberScamDetection
        combines an English SMS classifier, exact word-level explanations,
        independent warning rules and practical Indian cyber-safety guidance.
      </p>
      <div class="cs-chips">
        <span class="cs-chip">TF-IDF + Logistic Regression</span>
        <span class="cs-chip">English SMS model</span>
        <span class="cs-chip">Kannada awareness</span>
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
                "Analyze a Message",
                type="primary",
                key="hero-analyze",
                on_click=go,
                args=("Message Detection",),
                width="stretch",
            )
        with second:
            st.button(
                "Explore Cyber Awareness",
                key="hero-awareness",
                on_click=go,
                args=("Cyber Awareness",),
                width="stretch",
            )
        with third:
            st.button(
                "Mobile Protection",
                key="hero-mobile",
                on_click=go,
                args=("Mobile Protection",),
                width="stretch",
            )

    st.markdown(
        c.stat_cards(
            [
                (
                    "98.45%",
                    "Held-out test accuracy",
                    "One evaluation on a test split never used for training or threshold choice.",
                ),
                (
                    "5,144",
                    "Unique SMS messages",
                    "De-duplicated from 5,574 raw rows of the 2011 UCI SMS Spam Collection.",
                ),
                (
                    f"{content.TEST_COUNT}",
                    "Passing automated tests",
                    "The complete Python suite at this release, including API and UI tests.",
                ),
                (
                    "7",
                    "Awareness categories",
                    "UPI, OTP, phishing, jobs, lottery, investment, banking and KYC.",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "These are held-out research measurements on a 2011 English SMS dataset, "
        "not live fraud-detection performance. Accuracy alone is misleading for "
        "an imbalanced dataset, so the performance page also reports precision, "
        "recall, F1, ROC-AUC, PR-AUC and the confusion matrix."
    )

    st.markdown(
        c.section_header(
            "Platform",
            "Four connected layers of protection",
            "Detection, education and transparent reporting share one analysis service and one verified model artifact.",
        ),
        unsafe_allow_html=True,
    )

    for index in range(0, len(content.FEATURES), 2):
        columns = st.columns(2, gap="medium")
        for column, feature in zip(columns, content.FEATURES[index : index + 2]):
            with column:
                with st.container(key=f"feature-{feature['slug']}"):
                    st.markdown(
                        c.feature_head(
                            feature["icon"], feature["title"], feature["body"]
                        ),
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
            "How it works",
            "Three separate answers, never blended into one claim",
            "The interface deliberately keeps the model's decision apart from deterministic rules and from awareness reading.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.pipeline(
            [
                ("Message", "Validated and length-checked in memory"),
                ("Script routing", "Kannada and mixed scripts are not scored"),
                ("Model", "TF-IDF features → logistic-regression score"),
                ("Explanation", "Exact term contributions for this message"),
                ("Guidance", "Curated awareness and reporting steps"),
            ]
        ),
        unsafe_allow_html=True,
    )

    layer_one, layer_two, layer_three = st.columns(3, gap="medium")
    with layer_one:
        st.markdown(
            c.callout(
                "Layer 1 · ML prediction",
                "A flagged / not-flagged result and an uncalibrated 0–10 display "
                "signal. Never called a fraud probability.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    with layer_two:
        st.markdown(
            c.callout(
                "Layer 2 · Rule characteristics",
                "Fixed pattern checks for links, OTP requests, prizes, urgency and "
                "payments. Independent of what the model used.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    with layer_three:
        st.markdown(
            c.callout(
                "Layer 3 · Awareness",
                "What to check, what to do next and where to report. Reading, not "
                "a predicted scam category.",
                "",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Safety first",
            "If money has already left your account",
            "Act quickly. Reporting early gives the authorities and your bank the best chance to act.",
        ),
        unsafe_allow_html=True,
    )
    report_col, help_col = st.columns([1.2, 1])
    with report_col:
        st.markdown(
            c.callout(
                "Report immediately",
                "Call the national cyber-fraud helpline 1930 and file a complaint "
                "on the Ministry of Home Affairs National Cyber Crime Reporting "
                "Portal. Also inform your bank and freeze the affected account.",
                "danger",
            ),
            unsafe_allow_html=True,
        )
    with help_col:
        st.link_button(
            "Open cybercrime.gov.in",
            "https://cybercrime.gov.in",
            width="stretch",
        )
        st.link_button(
            "Open RBI Sachet",
            "https://sachet.rbi.org.in",
            width="stretch",
        )
    st.caption(
        "Never share an OTP, PIN, CVV or password — not with a bank, a delivery "
        "agent, a caller or this website."
    )
