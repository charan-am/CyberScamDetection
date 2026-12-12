"""AI Assistant page: a local, curated cyber-safety guide."""

from __future__ import annotations

import streamlit as st

from scamdetector import assistant

from .. import components as c, v3components as v3

_SUGGESTIONS = (
    ("OTP request", "Someone is asking me for an OTP on a phone call"),
    ("UPI collect request", "I received a UPI collect request I did not create"),
    ("Phishing link", "A link says my bank account will be blocked today"),
    ("Digital arrest", "A caller says he is from CBI and wants money on a video call"),
    ("Fake job", "A work from home job is asking for a registration fee"),
    ("Report fraud", "How do I report cyber fraud and what is 1930?"),
)


def _set_question(text: str) -> None:
    st.session_state.assistant_question = text


def _ask_callback() -> None:
    """Append one answer. Runs before widgets are instantiated, so the text
    area state can be cleared safely here."""
    question = (st.session_state.get("assistant_question") or "").strip()
    if not question:
        st.session_state.assistant_error = "Type a question first."
        return
    reply = assistant.ask(question)
    history = list(st.session_state.get("assistant_history", []))
    history.append((question, reply))
    st.session_state.assistant_history = history[-10:]
    st.session_state.assistant_question = ""
    st.session_state.assistant_error = ""


def _clear_callback() -> None:
    st.session_state.assistant_history = []
    st.session_state.assistant_question = ""
    st.session_state.assistant_error = ""


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "AI CyberGuardian · Assistant",
            "Ask a cyber-safety question, get curated guidance",
            "A local knowledge-based assistant grounded in official Indian reporting "
            "channels and plain safety steps. It does not call an external AI model, "
            "so it works without paid API keys.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.callout(
            "How this assistant works",
            "Your question is matched against a fixed, bundled knowledge base. It "
            "cannot be prompt-injected into changing rules, because there is no "
            "language model to instruct. It is also not a live adviser and does not "
            "know the details of your case.",
            "good",
        ),
        unsafe_allow_html=True,
    )

    if "assistant_history" not in st.session_state:
        st.session_state.assistant_history = []
    if "assistant_question" not in st.session_state:
        st.session_state.assistant_question = ""

    st.markdown('<div class="cs-subhead">Common questions</div>', unsafe_allow_html=True)
    for row in range(0, len(_SUGGESTIONS), 3):
        columns = st.columns(3, gap="small")
        for column, (label, question) in zip(columns, _SUGGESTIONS[row : row + 3]):
            with column:
                st.button(
                    label,
                    key=f"assistant-suggest-{label}",
                    on_click=_set_question,
                    args=(question,),
                    width="stretch",
                )

    with st.container(key="assistant-card"):
        question = st.text_area(
            "Your question",
            key="assistant_question",
            height=110,
            max_chars=1000,
            placeholder="For example: A courier message says my parcel is held and asks for Rs 25. Is that a scam?",
            label_visibility="collapsed",
        )
        ask_col, clear_col = st.columns([1.5, 1])
        with ask_col:
            st.button(
                "Ask the local assistant",
                type="primary",
                key="assistant-ask",
                on_click=_ask_callback,
                width="stretch",
            )
        with clear_col:
            st.button(
                "Clear conversation",
                key="assistant-clear",
                on_click=_clear_callback,
                width="stretch",
            )

    if st.session_state.get("assistant_error"):
        st.warning(st.session_state.assistant_error, icon="✏️")

    history = st.session_state.assistant_history
    if history:
        for index, (asked, reply) in enumerate(reversed(history)):
            st.markdown(
                f'<div class="cs-v3-assistant-question"><span>You asked</span>{c.esc(asked)}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(v3.assistant_panel(reply), unsafe_allow_html=True)
            if index == 0:
                st.caption(
                    "Conversation history is kept in this browser session only and is "
                    "not written to a database or log."
                )
    else:
        st.markdown(
            c.callout(
                "Start with what happened",
                "Describe the message, call or payment request in your own words. Do "
                "not include a real OTP, PIN, password or full card number.",
                "",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Boundaries",
            "What the assistant will not do",
            "Honesty is part of the product. These limits are deliberate.",
        ),
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(
            c.callout(
                "It will not",
                "Diagnose your specific case, promise recovery, contact anyone for "
                "you, or tell you that a message is definitely safe. It does not "
                "collect credentials or install anything.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            c.callout(
                "Official help",
                "Call 1930 if money has left your account. File a complaint at "
                "cybercrime.gov.in. Keep transaction references and unaltered "
                "screenshots.",
                "danger",
            ),
            unsafe_allow_html=True,
        )
    st.caption(
        "No external LLM is configured or claimed by this deployment. The assistant "
        "is a retrieval system over curated content."
    )
