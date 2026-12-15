"""Resources: everyday guidance plus clearly separated evidence.

The page keeps three kinds of information apart:

* practical safety guidance and first-hour incident steps (our own writing);
* external research and government guidance (linked, never copied as our own);
* this project's own measurements, dataset attribution and limitations.

The old Learn and About deep links both open this section.
"""

from __future__ import annotations

import streamlit as st

from scamdetector import __version__, advisories, present
from scamdetector.service import MODEL_LIMITATIONS

from .. import art, components as c, content, data as repo_data
from .. import v3components as v3
from . import academy_page, assistant_page, awareness_page, incident_page

_GUIDES = (
    "Ask the assistant",
    "Cyber Academy",
    "Awareness library",
    "Advisories",
    "Incident Response",
)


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


def _external_sources() -> None:
    st.markdown(
        c.section_header(
            "Research",
            "External research and datasets",
            "These links open the publisher or the dataset archive. They are not "
            "hosted by this project and their findings are not a claim about this app.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.research_cards(
            [
                (
                    "Peer-reviewed paper",
                    "Contributions to the study of SMS spam filtering",
                    "Almeida, Gómez Hidalgo and Yamakami (2011), DocEng 2011, "
                    "pp. 259–262. The paper that introduced the SMS Spam Collection. "
                    "DOI 10.1145/2034691.2034742.",
                    "https://doi.org/10.1145/2034691.2034742",
                    "Open the DOI record",
                ),
                (
                    "Dataset",
                    "UCI SMS Spam Collection",
                    "5,574 English SMS messages labelled ham or spam, distributed by "
                    "the UCI Machine Learning Repository under CC BY 4.0. This project "
                    "normalises exact duplicates before splitting.",
                    "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
                    "Open the dataset page",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Government guidance",
            "Official Indian reporting and awareness channels",
            "Use these official channels for reporting or for current national guidance. "
            "This project does not speak for any government body.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.research_cards(
            [
                (
                    "Reporting portal",
                    "cybercrime.gov.in",
                    "The Government of India's National Cyber Crime Reporting Portal. "
                    "File a complaint and keep the acknowledgement number.",
                    "https://cybercrime.gov.in/",
                    "Open the reporting portal",
                ),
                (
                    "Financial fraud helpline",
                    "Call 1930",
                    "The national cyber-fraud helpline for money already transferred. "
                    "Call immediately, then inform your bank.",
                    "tel:1930",
                    "Call 1930",
                ),
                (
                    "CERT-In",
                    "Awareness booklets",
                    "The Indian Computer Emergency Response Team publishes free "
                    "awareness booklets, including senior-citizen and AI safety guides, "
                    "in English and Indian languages.",
                    "https://www.cert-in.org.in/AwarenessBooklets.jsp",
                    "Open the CERT-In booklets",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )


def _own_evidence() -> None:
    st.markdown(
        c.section_header(
            "This project",
            "Dataset attribution and our own measurements",
            "Kept separate from the external research above. Nothing here is a "
            "third-party accuracy claim.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
The **UCI SMS Spam Collection** was assembled in 2011 from Grumbletext, Caroline
Tagg's PhD corpus, the NUS SMS Corpus and the SMS Spam Corpus v0.1 Big. After
exact normalised de-duplication, 5,144 unique messages were split into training,
validation and a single held-out test set. The dataset is **CC BY 4.0** and is not
covered by this project's MIT licence. Full attribution is in
`THIRD_PARTY_NOTICES.md` and `docs/dataset.md`.
"""
    )

    st.markdown(
        c.section_header(
            "Coverage",
            "What each scanner actually receives",
            "The validated model is narrow. The other channels are useful, but "
            "they are not the same kind of evidence.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.channel_matrix(), unsafe_allow_html=True)

    try:
        metrics = repo_data.metrics()
        test = metrics["test"]
        st.markdown(
            c.metric_cards(
                [
                    ("Accuracy", present.format_metric(test["accuracy"]), "English SMS test split"),
                    ("Precision", present.format_metric(test["precision"]), "Flagged messages that were spam"),
                    ("Recall", present.format_metric(test["recall"]), "Spam messages that were found"),
                    ("F1 (spam)", present.format_metric(test["f1"]), "Harmonic mean of precision and recall"),
                ]
            ),
            unsafe_allow_html=True,
        )
        st.caption(
            f"Own measurement, read from reports/metrics.json: {int(test['rows'])} held-out "
            "English SMS messages, evaluated once. These figures do not estimate "
            "performance on modern Indian UPI, OTP, KYC, job, investment or "
            "digital-arrest messages, and they are not a promise of live accuracy."
        )
    except Exception as exc:  # metrics file absent in a source checkout
        st.info("The evaluation report is not available in this checkout.")
        st.caption(f"Detail: {type(exc).__name__}")

    st.markdown(
        c.callout(
            "What the numbers cover",
            "Only the English SMS classifier has held-out measurements. WhatsApp, "
            "other chat text, email, URL, screenshot OCR and QR results come from "
            "separate rules, structure checks or local extraction. They never receive "
            "the SMS model's score, and this project does not publish one universal "
            "fraud probability.",
            "warn",
        ),
        unsafe_allow_html=True,
    )

    with st.expander("Why there is no universal fraud probability"):
        st.markdown(
            """
A single probability across SMS, WhatsApp, other chat text, email, URLs,
screenshots and QR codes would imply a validated model for every channel. No such
model exists in this project. Only the English SMS classifier has held-out
measurements. The other channels return deterministic indicators, structural URL
findings, local OCR/QR results and curated guidance. Their uncertainty is stated
qualitatively.

This is a deliberate safety choice: a confident-looking universal score would be
easy to misread as evidence of fraud when it is not.
"""
        )

    with st.expander("Evaluation boundaries"):
        st.markdown(
            """
- Metrics above come from the held-out test split of the 2011 UCI English SMS corpus.
- They do not estimate performance on modern Indian UPI, OTP, KYC, job, investment or digital-arrest messages.
- WhatsApp, other chat text and email are out of the model's validated domain; no score is shown for them.
- URL analysis is structural. It never fetches the URL and cannot prove that a site is safe.
- OCR and QR depend on optional local libraries; when absent, the app says so and offers a manual fallback.
"""
        )

    st.link_button(
        "Read the full attribution in the repository",
        "https://github.com/charan-am/CyberScamDetection/blob/master/THIRD_PARTY_NOTICES.md",
        width="stretch",
    )


def _how_it_works() -> None:
    story, facts = st.columns([1.35, 1], gap="large")
    with story:
        st.markdown(
            c.section_header(
                "The project",
                "What it is, and what it is not",
                "A student PBL demonstration and an AI/ML engineering portfolio project.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            """
This project shows how a classical text classifier can be inspected rather than
just deployed. The model, deterministic rules, URL structure, OCR/QR output and
awareness guidance stay visibly separate, and every interface states what it can
and cannot support.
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
  <div><span>Release</span><b>CG Smart Shield v{c.esc(__version__)}</b></div>
  <div><span>Type</span><b>Student PBL · educational</b></div>
  <div><span>Model</span><b>TF-IDF + Logistic Regression</b></div>
  <div><span>Validated channel</span><b>English SMS only</b></div>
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
            "The website, the FastAPI service, the Android app and the browser check "
            "share the same analysis layer.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="cs-arch">{art.architecture_diagram()}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("Website", "Streamlit, four sections"),
                ("Service", "FastAPI /v1 and /v3, checksummed artifact"),
                ("Android", "Native Java app, Share & Analyze and text selection"),
                ("Browser", "Manifest V3 CG Shield check"),
                ("Automated Python tests at this release", str(content.TEST_COUNT)),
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
        "- WhatsApp, other chat text and email are out of the SMS model's validated domain and are not scored by it.\n"
        "- URL structure and rule indicators are warning signs, not proof of fraud.\n"
        "- Kannada, Hindi and romanised patterns are keyword hints, not evaluated multilingual models.\n"
        "- OCR and QR decoding depend on optional local libraries; when unavailable, the interface says so and offers a manual fallback.\n"
        "- Advisories are a curated snapshot with provenance, not a live threat feed."
    )
    st.caption(present.disclaimer_text())


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Resources · understand and act",
            "Guidance, sources and honest limits",
            "Everyday safety steps, verified external references, official Indian "
            "reporting channels and this project's own measurements — each kept "
            "visibly separate.",
        ),
        unsafe_allow_html=True,
    )

    safety, sources, works = st.tabs(["Everyday safety", "Research & sources", "How it works"])
    with safety:
        guide = st.pills(
            "Safety guide",
            list(_GUIDES),
            key="resources_guide",
            default="Awareness library",
            label_visibility="collapsed",
            width="stretch",
            wrap=True,
        )
        if guide == "Ask the assistant":
            assistant_page.render(go)
        elif guide == "Cyber Academy":
            academy_page.render(go)
        elif guide == "Advisories":
            _advisories()
        elif guide == "Incident Response":
            incident_page.render(go)
        else:
            awareness_page.render(go)
    with sources:
        _external_sources()
        _own_evidence()
    with works:
        _how_it_works()
