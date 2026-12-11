"""Analytics page: existing model evidence plus V3 channel coverage."""

from __future__ import annotations

import streamlit as st

from .. import components as c, content, v3components as v3
from . import performance


def render(go) -> None:
    performance.render(go)

    st.markdown(
        c.section_header(
            "V3 coverage",
            "What is validated, what is rule-based, and what is not claimed",
            "The universal scanner is deliberately broader than the evidence base. "
            "This table keeps the distinction visible.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.channel_matrix(), unsafe_allow_html=True)

    st.markdown(
        c.section_header(
            "Engineering evidence",
            "Tests, artifacts and honest status",
            "Counts are updated only after the suite has actually been run on this branch.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("Automated Python tests at this release", str(content.TEST_COUNT)),
                ("Model family", "TF-IDF + Logistic Regression (English SMS)"),
                ("Validated channel", "SMS"),
                ("Rule/structural channels", "WhatsApp, email, URL"),
                ("Optional local channels", "Screenshot OCR, QR decode"),
                ("External reputation", "Off by default; consent + server configuration required"),
                ("Credential storage", "None"),
                ("Raw message logging", "None in the application code"),
            ]
        ),
        unsafe_allow_html=True,
    )

    with st.expander("Why there is no universal fraud probability"):
        st.markdown(
            """
A single probability across SMS, WhatsApp, email, URLs, screenshots and QR codes
would imply a validated model for every channel. No such model exists in this
project. Only the English SMS classifier has held-out measurements. The other
channels return deterministic indicators, structural URL findings, local OCR/QR
results and curated guidance. Their uncertainty is stated qualitatively.

This is a deliberate safety choice: a confident-looking universal score would be
easy to misread as evidence of fraud when it is not.
"""
        )

    with st.expander("Evaluation boundaries"):
        st.markdown(
            """
- Metrics on this page come from the held-out test split of the 2011 UCI English SMS corpus.
- They do not estimate performance on modern Indian UPI, OTP, KYC, job, investment or digital-arrest messages.
- WhatsApp and email are out of the model's validated domain; no score is shown for them.
- URL analysis is structural. It never fetches the URL and cannot prove that a site is safe.
- OCR and QR depend on optional local libraries; when absent, the app says so and offers a manual fallback.
"""
        )
