"""About page: objectives, architecture, stack, licences, privacy and limits."""

from __future__ import annotations

import streamlit as st

from scamdetector import __version__, present
from scamdetector.service import MODEL_LIMITATIONS

from .. import art, components as c, content


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "About · Privacy · Licences",
            "AI CyberGuardian, built honestly",
            "CyberScamDetection V3 is the AI-Based Cyber Scam Detection and Awareness "
            "System, a student project by Charan A M. It pairs an English SMS "
            "classifier with independent rules, safe URL analysis, local OCR/QR, a "
            "curated assistant and Indian cyber-awareness guidance — and makes the "
            "limits of each layer visible.",
        ),
        unsafe_allow_html=True,
    )

    story, facts = st.columns([1.35, 1], gap="large")
    with story:
        st.markdown(
            c.section_header(
                "The project",
                "Objectives",
                "A college PBL demonstration and an AI/ML engineering portfolio project.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            """
- Show how a classical text classifier can be inspected, not just deployed.
- Keep the model, the deterministic rules, URL structure, OCR/QR output and awareness guidance visibly separate.
- Support SMS, WhatsApp text, email text, URL, screenshot and QR inputs without inventing a universal fraud probability.
- Provide practical, locally relevant scam guidance in English, Kannada and Hindi, with review status shown.
- Report evaluation honestly, including false positives, false negatives and dataset limits.
- Offer the same analysis through a website, a versioned FastAPI service, a Manifest V3 extension and an Android Share & Analyze app.
"""
        )
        st.markdown(
            c.callout(
                "What this project is not",
                "It is not a security product, a fraud detector, a bank tool or a "
                "substitute for official reporting. It cannot confirm that a message "
                "is a crime, and a not-flagged result is not proof of safety.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    with facts:
        with st.container(key="side-card"):
            st.markdown(
                f"""
<div class="cs-card-title">Project facts</div>
<div class="cs-facts">
  <div><span>Developer</span><b>Charan A M</b></div>
  <div><span>Project</span><b>CyberScamDetection</b></div>
  <div><span>Full title</span><b>AI-Based Cyber Scam Detection and Awareness System</b></div>
  <div><span>Type</span><b>Student PBL · educational</b></div>
  <div><span>Version</span><b>{c.esc(__version__)}</b></div>
  <div><span>Interface</span><b>Streamlit · FastAPI · Android</b></div>
  <div><span>Model</span><b>TF-IDF + Logistic Regression</b></div>
  <div><span>Dataset</span><b>UCI SMS Spam Collection</b></div>
  <div><span>Code licence</span><b>MIT</b></div>
</div>
""",
                unsafe_allow_html=True,
            )
            st.link_button(
                "GitHub repository",
                "https://github.com/charan-am/CyberScamDetection",
                width="stretch",
            )

    st.markdown(
        c.section_header(
            "Technology",
            "One shared engine, three interfaces",
            "The Android app and the FastAPI backend call the same analysis service as this website.",
        ),
        unsafe_allow_html=True,
    )
    ml, apps, quality = st.columns(3, gap="medium")
    with ml:
        st.markdown(
            c.callout(
                "Machine learning",
                "Python 3.12 · scikit-learn 1.9.1 · TF-IDF (1–2 grams) · "
                "LogisticRegression · joblib artifact · fixed threshold 0.27",
                "",
            ),
            unsafe_allow_html=True,
        )
    with apps:
        st.markdown(
            c.callout(
                "Interfaces",
                "Streamlit website · FastAPI (/v1 + /v3) · native Java Android app · "
                "Manifest V3 browser extension · Dockerfile",
                "",
            ),
            unsafe_allow_html=True,
        )
    with quality:
        st.markdown(
            c.callout(
                "Verification",
                f"{content.TEST_COUNT} passing Python tests · artifact checksum "
                "verification · API, shared-service and Streamlit AppTest coverage",
                "good",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="cs-arch">{art.architecture_diagram()}</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Architecture: interfaces → shared analysis service → checksummed model "
        "artifact. Script routing sends only Latin-script English text to the classifier."
    )

    st.markdown(
        c.section_header(
            "Data",
            "Dataset attribution",
            "The model was trained on a public, human-labelled corpus. The dataset is not covered by the project's MIT licence.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
The **UCI SMS Spam Collection** contains 5,574 English SMS messages labelled ham
or spam, assembled in 2011 from Grumbletext, Caroline Tagg's PhD corpus, the NUS
SMS Corpus and the SMS Spam Corpus v0.1 Big. After exact normalised de-duplication,
5,144 unique messages were used. The collection is distributed by the UCI Machine
Learning Repository under **CC BY 4.0**.

- Almeida, T. A., Gómez Hidalgo, J. M. and Yamakami, A. (2011). *Contributions to the Study of SMS Spam Filtering: New Collection and Results.* DocEng 2011.
- Dataset page: `archive.ics.uci.edu/dataset/228/sms+spam+collection`
- Full attribution: `THIRD_PARTY_NOTICES.md` and `docs/dataset.md`.
"""
    )
    data_col, repo_col = st.columns(2)
    with data_col:
        st.link_button(
            "UCI SMS Spam Collection",
            "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
            width="stretch",
        )
    with repo_col:
        st.link_button(
            "Project repository",
            "https://github.com/charan-am/CyberScamDetection",
            width="stretch",
        )

    st.markdown(
        c.section_header(
            "Privacy",
            "What happens to a message",
            "Behaviour differs depending on where this interface is running. Both cases are stated below.",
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
                ("Android", "No message persistence, no inbox access, no analytics"),
                ("Transport", "HTTPS for deployed backends; cleartext only for loopback/emulator"),
                ("Sensitive codes", "Never enter a real OTP, PIN, CVV or account number"),
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Limitations",
            "Known limits, stated plainly",
            "These are carried into the interface rather than hidden in documentation.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown("\n".join(f"- {item}" for item in MODEL_LIMITATIONS))
    st.markdown(
        "- The universal engine does not produce a single fraud probability; only the English SMS channel has a validated model.\n"
        "- WhatsApp and email are out of the SMS model's validated domain and are not scored by it.\n"
        "- URL structure and rule indicators are warning signs, not proof of fraud.\n"
        "- OCR and QR decoding depend on optional local libraries; when unavailable, the interface says so and offers a manual fallback.\n"
        "- Advisories are a curated snapshot with provenance, not a live threat feed."
    )
    st.markdown(
        c.callout(
            "Educational prototype",
            "This is a student PBL demonstration and portfolio project, not a "
            "commercial security service. It is provided for learning and awareness.",
            "",
        ),
        unsafe_allow_html=True,
    )
    st.caption(present.disclaimer_text())
