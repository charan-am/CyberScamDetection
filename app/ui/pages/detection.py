"""Message detection page: input, validation, prediction and three result layers."""

from __future__ import annotations

import streamlit as st

from scamdetector import config, present
from scamdetector.predict import ArtifactError, MessageValidationError, validate_message
from scamdetector.service import Analysis, analyze_message

from .. import components as c, content, data as repo_data


def _clear_result() -> None:
    st.session_state.pop("analysis", None)
    st.session_state.pop("analysed_text", None)


def _clear_message() -> None:
    st.session_state.message_input = ""
    _clear_result()


def _load_example(text: str) -> None:
    st.session_state.message_input = text
    _clear_result()


def _render_no_result() -> None:
    st.markdown(
        c.callout(
            "Ready when you are",
            "Enter an SMS or choose an example above. The result separates the "
            "model prediction, independent rule checks and awareness guidance so "
            "you can see what each layer actually says.",
            "",
        ),
        unsafe_allow_html=True,
    )


def _render_categories(analysis: Analysis) -> None:
    categories = list(analysis.categories)
    if categories:
        st.markdown(
            c.awareness_grid(categories, open_all=True),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            c.callout(
                "General safety applies",
                "No specific awareness category matched this message. Never share "
                "an OTP, PIN, CVV or password; verify links independently; and "
                "report suspected fraud at cybercrime.gov.in or by calling 1930.",
                "good",
            ),
            unsafe_allow_html=True,
        )


def _render_prediction(analysis: Analysis) -> None:
    result = analysis.prediction
    if result is None:  # defensive: only called for scored analyses
        return

    st.markdown(
        c.result_banner(
            present.label_text(result.label), result.flagged, present.result_caveat(result.label)
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.gauge(
            present.gauge_score(result.raw_score),
            present.gauge_threshold(result.threshold),
            present.gauge_heading(),
            present.gauge_ends(),
            present.score_caption(result.raw_score, result.threshold),
        ),
        unsafe_allow_html=True,
    )

    if analysis.non_english_warning:
        st.warning(
            "This message is routed as Latin script, but it does not look like "
            "English. The model was trained on English SMS only, so treat this "
            "prediction as unreliable.",
            icon="⚠️",
        )

    st.markdown(
        c.layer_header(
            1,
            "Why the model decided this",
            "Part of the model layer: exact additive term contributions for this one message. Positive terms push towards spam; negative terms push away from it.",
        ),
        unsafe_allow_html=True,
    )
    st.caption(present.explanation_intro())
    if analysis.insufficient_vocabulary:
        st.markdown(
            c.callout(
                "The model recognised none of these words",
                "Very few or none of the message's terms exist in the model's "
                "training vocabulary, so this score is weak evidence. Treat it "
                "with extra caution and rely on the rule checks and your own "
                "verification.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown(
            c.contribution_bars("Toward spam", result.top_positive, "pos"),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            c.contribution_bars("Toward ham", result.top_negative, "neg"),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.layer_header(
            2,
            "Rule-based message characteristics",
            "Fixed keyword and pattern checks. These are not part of the model's decision and do not prove that a message is a scam.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(c.signal_cards(analysis.signals), unsafe_allow_html=True)

    st.markdown(
        c.layer_header(
            3,
            "Cyber awareness and safety guidance",
            "Suggested reading and next steps based on patterns in the text. Not a predicted scam category and not confirmation of fraud.",
        ),
        unsafe_allow_html=True,
    )
    _render_categories(analysis)
    st.caption(present.disclaimer_text())

    st.markdown("<div class='cs-mt'></div>", unsafe_allow_html=True)
    again, clear = st.columns([1, 1])
    with again:
        st.button(
            "Analyze another message",
            key="analyze-another",
            on_click=_clear_message,
            type="primary",
            width="stretch",
        )
    with clear:
        st.button("Clear result", key="clear-after-result", on_click=_clear_result, width="stretch")


def _render_unsupported(analysis: Analysis) -> None:
    st.markdown(
        f'<div class="cs-result-banner cs-ham" role="status">'
        f'<div class="cs-result-kicker">Not scored · script routing</div>'
        f'<div class="cs-result-head"><h2>Message not scored</h2>'
        f'<span class="cs-result-badge cs-ham">No prediction shown</span></div>'
        f'<p class="cs-result-caveat">{c.esc(analysis.reason or "This message was not sent to the English SMS model.")}</p>'
        f"</div>",
        unsafe_allow_html=True,
    )
    if analysis.script == "kn":
        st.caption(
            "Kannada awareness guidance is available below and in Cyber Awareness. "
            "The Kannada content is still awaiting native-speaker review."
        )
    elif analysis.script == "mixed":
        st.caption(
            "The message mixes writing systems, so it cannot be routed to an "
            "English SMS model. Awareness guidance remains available below."
        )

    st.markdown(
        c.layer_header(
            2,
            "Rule-based message characteristics",
            "Only language-independent patterns (links, numbers, amounts) can be recognised on this message.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(c.signal_cards(analysis.signals), unsafe_allow_html=True)

    st.markdown(
        c.layer_header(
            3,
            "Cyber awareness and safety guidance",
            "General reading, not a judgement about this message.",
        ),
        unsafe_allow_html=True,
    )
    _render_categories(analysis)
    st.caption(present.disclaimer_text())

    st.button(
        "Try an English example",
        key="try-english-example",
        on_click=_load_example,
        args=(content.EXAMPLES[0]["text"],),
    )


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Layer 1 · Detection",
            "Check a suspicious message",
            "Paste an SMS or insert an example. The text is analysed in memory by "
            "the shared service; the result is never produced from a previous message.",
        ),
        unsafe_allow_html=True,
    )

    main, side = st.columns([2.15, 1], gap="large")
    with main:
        with st.container(key="message-card"):
            st.markdown(
                '<div class="cs-card-title">Message to review</div>'
                '<div class="cs-card-sub">Paste the full SMS. Links stay as plain text and are never opened.</div>',
                unsafe_allow_html=True,
            )
            if "message_input" not in st.session_state:
                st.session_state.message_input = ""
            message = st.text_area(
                "Message text",
                key="message_input",
                height=200,
                max_chars=config.MAX_MESSAGE_CHARS,
                placeholder="Paste the suspicious SMS here…",
                label_visibility="collapsed",
                on_change=_clear_result,
            )
            count = len(message or "")
            st.markdown(
                f'<div class="cs-charcount"><b>{count}</b> / {config.MAX_MESSAGE_CHARS} characters</div>',
                unsafe_allow_html=True,
            )

            st.markdown('<div class="cs-subhead">Try an example</div>', unsafe_allow_html=True)
            for row in range(0, len(content.EXAMPLES), 3):
                cols = st.columns(3, gap="small")
                for column, example in zip(cols, content.EXAMPLES[row : row + 3]):
                    with column:
                        st.button(
                            example["label"],
                            key=f"example-{example['key']}",
                            on_click=_load_example,
                            args=(example["text"],),
                            width="stretch",
                        )

            st.markdown("<div class='cs-mt'></div>", unsafe_allow_html=True)
            analyze_col, clear_col = st.columns([1.4, 1], gap="small")
            with analyze_col:
                analyse = st.button(
                    "Analyze message",
                    type="primary",
                    key="analyze-message",
                    width="stretch",
                )
            with clear_col:
                st.button("Clear", key="clear-message", on_click=_clear_message, width="stretch")

            if not (message or "").strip():
                st.caption("Enter a message to analyze. Empty input is rejected before the model runs.")

        st.markdown(
            c.callout(
                "Privacy: keep sensitive codes out",
                "Do not paste a real OTP, PIN, CVV, card number or bank account "
                "number. The analysis does not need them and this site will never "
                "ask for them. Messages are processed in memory for this session.",
                "warn",
            ),
            unsafe_allow_html=True,
        )

        if analyse:
            try:
                validate_message(message)
                with st.spinner("Scanning the message…"):
                    analysis = analyze_message(message)
                st.session_state.analysis = analysis
                st.session_state.analysed_text = analysis.text
            except MessageValidationError as exc:
                _clear_result()
                st.warning(str(exc), icon="✏️")
            except ArtifactError as exc:
                _clear_result()
                st.error(f"The model could not be loaded safely. {exc}", icon="🛑")
            except Exception as exc:  # pragma: no cover - defensive UI guard
                _clear_result()
                st.error(
                    "Something went wrong while analysing the message. "
                    f"Technical detail: {type(exc).__name__}.",
                    icon="🛑",
                )

        # Never show a result that belongs to a different message. The text-area
        # callback clears state on edit; this comparison is a second guard for
        # programmatic changes, example insertion and Streamlit reruns.
        analysed_text = st.session_state.get("analysed_text")
        current_text = (message or "").strip()
        state_matches = bool(current_text) and analysed_text == current_text
        analysis = st.session_state.get("analysis")

        if state_matches and analysis is not None:
            if analysis.scored:
                _render_prediction(analysis)
            else:
                _render_unsupported(analysis)
        else:
            _render_no_result()

    with side:
        with st.container(key="side-card-what"):
            st.markdown(
                f"""
<div class="cs-card-title">What you will see</div>
<ol class="cs-side-list">
  <li><b>Layer 1</b> The model's flagged / not-flagged result and 0–10 signal.</li>
  <li><b>Layer 2</b> Exact words that influenced this decision.</li>
  <li><b>Layer 3</b> Independent rule checks — clearly labelled, never merged with the model.</li>
  <li><b>Guidance</b> Curated next steps and where to report.</li>
</ol>
<div class="cs-divider"></div>
<div class="cs-card-title">Honest limits</div>
<ul class="cs-side-list">
  <li>English SMS model, trained on 2011 data.</li>
  <li>Kannada and mixed scripts are recognised but not scored.</li>
  <li>The 0–10 signal is uncalibrated — not a probability.</li>
  <li>"No spam pattern" never guarantees safety.</li>
</ul>
""",
                unsafe_allow_html=True,
            )
        with st.container(key="side-card-help"):
            st.markdown(
                '<div class="cs-card-title">Need help now?</div>'
                '<div class="cs-card-sub">If money has already left your account, call 1930 and file a complaint.</div>',
                unsafe_allow_html=True,
            )
            st.link_button(
                "National Cyber Crime Portal",
                "https://cybercrime.gov.in",
                width="stretch",
            )
            st.caption("Helpline: 1930 · official Government of India channels")
