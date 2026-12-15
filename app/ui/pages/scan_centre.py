"""V3 Scan Centre: SMS, WhatsApp, email, URL, screenshot OCR and QR."""

from __future__ import annotations

import hashlib

import streamlit as st

from scamdetector import config, present
from scamdetector.engine import InputValidationError, UniversalAnalysis, analyze_input
from scamdetector.indicators import LANGUAGE_COVERAGE
from scamdetector.predict import ArtifactError

from .. import art, components as c, content, v3components as v3

_MODE_KEY = "scan_mode"
_GROUP_KEY = "scan_group"
#: Three public groups, six scanners. SMS, WhatsApp, other chat text and email
#: share one text box and one result renderer, but the channel label is kept
#: explicit so the UI never implies the SMS model was applied to the others.
_GROUPS = {
    "Messages": ("SMS", "WhatsApp", "Email", "Other text"),
    "Links": ("URL",),
    "Images & QR": ("Screenshot", "QR"),
}
_MODES = tuple(mode for modes in _GROUPS.values() for mode in modes)
_KIND_BY_MODE = {
    "SMS": "sms",
    "WhatsApp": "whatsapp",
    "Email": "email",
    "Other text": "whatsapp",
}
_PLACEHOLDER_BY_MODE = {
    "SMS": "Paste the SMS here…",
    "WhatsApp": "Paste the WhatsApp message here…",
    "Email": "Paste the email text here…",
    "Other text": "Paste the chat message here…",
}


def _outcome(result: UniversalAnalysis) -> tuple[str, str, str, str]:
    """Return (headline, why, next action, tone) in plain language.

    The wording never asserts that an input is safe. ``tone`` only changes the
    accent colour; text and icons carry the meaning.
    """
    high = sum(1 for item in result.indicators if item.severity == "high")
    medium = sum(1 for item in result.indicators if item.severity == "medium")
    flagged = bool(result.model is not None and result.model.flagged)
    action = (
        result.safety_actions[0]
        if result.safety_actions
        else "Do not pay or share a code until you verify the sender independently."
    )

    if flagged or high:
        headline = "Possible scam — please be careful."
        if flagged:
            why = (
                "The English SMS model flagged this text"
                + (f" and {high} strong rule warning sign(s) also matched." if high else ".")
                + " This is a warning, not a final verdict."
            )
        else:
            why = (
                f"{high} strong warning sign(s) matched fixed rules"
                + (f", plus {medium} weaker sign(s)." if medium else ".")
                + " A rule match is not proof of fraud, but it deserves a pause."
            )
        tone = "danger"
    elif medium:
        headline = "Some warning signs — check before you act."
        why = (
            f"{medium} warning sign(s) matched fixed rules. None of them proves fraud, "
            "and this project cannot confirm who sent the message."
        )
        tone = "warn"
    else:
        headline = "No obvious scam pattern found — still verify."
        why = (
            "Fixed rules found no OTP, payment, prize, job, investment, impersonation "
            "or link pattern. Absence of a pattern is not proof that a message is safe."
        )
        tone = "warn"
    return headline, why, action, tone


def _set_example(text: str) -> None:
    st.session_state.scan_text = text
    st.session_state.pop("scan_result", None)
    st.session_state.pop("scan_result_input", None)


def _clear(kind: str | None = None) -> None:
    for key in ("scan_result", "scan_result_input", "scan_manual_result", "scan_manual_input"):
        st.session_state.pop(key, None)
    if kind == "message":
        st.session_state.scan_text = ""
    if kind == "url":
        st.session_state.scan_url = ""


def _invalidate() -> None:
    for key in ("scan_result", "scan_result_input", "scan_manual_result", "scan_manual_input"):
        st.session_state.pop(key, None)


def _run(kind: str, text: str = "", image: bytes | None = None, *, consent: bool = False, assume_sms: bool = False) -> UniversalAnalysis | None:
    try:
        with st.spinner("Analysing in memory…"):
            st.markdown(
                f'<div class="cg-loader">{art.loader(58)}'
                '<div class="cg-loader-text">Running local checks…</div></div>',
                unsafe_allow_html=True,
            )
            result = analyze_input(
                kind,
                text=text,
                image=image,
                consent_reputation=consent,
                assume_sms=assume_sms,
            )
        return result
    except InputValidationError as exc:
        st.warning(str(exc), icon="✏️")
    except ArtifactError as exc:
        st.error(f"The SMS model could not be loaded safely. {exc}", icon="🛑")
    except Exception as exc:  # defensive UI guard
        st.error(
            "The input could not be analysed. "
            f"Technical detail: {type(exc).__name__}.",
            icon="🛑",
        )
    return None


def _render_result(result: UniversalAnalysis) -> None:
    # 1. Outcome first: plain-language result, then why, then the next action.
    headline, why, action, tone = _outcome(result)
    st.markdown(
        c.outcome_card(headline, why, action, tone),
        unsafe_allow_html=True,
    )
    st.markdown(v3.analysis_overview(result), unsafe_allow_html=True)

    if result.model is not None:
        st.markdown(
            c.result_banner(
                present.label_text(result.model.label),
                result.model.flagged,
                present.result_caveat(result.model.label),
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            c.callout(
                "No model score is shown for this channel",
                result.model_note,
                "warn",
            ),
            unsafe_allow_html=True,
        )

    # 2. Indicators are the "why" that a reader can check themselves.
    st.markdown(
        c.layer_header(
            2,
            "Independent rule indicators",
            "Deterministic checks. They are not part of any model decision and do not prove fraud.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.indicator_grid(result.indicators), unsafe_allow_html=True)

    # 3. Next action before metadata and advanced explanations.
    st.markdown(v3.safety_actions(result.safety_actions), unsafe_allow_html=True)

    st.markdown(
        c.layer_header(
            3,
            "What this evidence can and cannot support",
            "Uncertainty is qualitative, not a probability. Read it before acting.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.uncertainty_panel(result.uncertainty), unsafe_allow_html=True)

    # 4. Model detail is advanced context, not the headline.
    if result.model is not None:
        with st.expander("SMS model detail — score, threshold and word contributions"):
            st.markdown(
                c.layer_header(
                    1,
                    "English SMS model — separate layer",
                    "Only this SMS path has a trained model. The score is uncalibrated and is not a probability.",
                ),
                unsafe_allow_html=True,
            )
            st.markdown(
                c.gauge(
                    present.gauge_score(result.model.raw_score),
                    present.gauge_threshold(result.model.threshold),
                    present.gauge_heading(),
                    present.gauge_ends(),
                    present.score_caption(result.model.raw_score, result.model.threshold),
                ),
                unsafe_allow_html=True,
            )
            left, right = st.columns(2, gap="medium")
            with left:
                st.markdown(
                    c.contribution_bars("Toward spam", result.model.top_positive, "pos"),
                    unsafe_allow_html=True,
                )
            with right:
                st.markdown(
                    c.contribution_bars("Toward ham", result.model.top_negative, "neg"),
                    unsafe_allow_html=True,
                )

    if result.url_reports:
        st.markdown(
            c.section_header(
                "URL structure",
                "The link was inspected as text, never opened",
                "No DNS lookup, HTTP request, redirect or page download was performed by this project.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(v3.url_reports(result.url_reports), unsafe_allow_html=True)
        st.markdown(v3.reputation_panel(result.reputation), unsafe_allow_html=True)

    if result.qr is not None:
        st.markdown(
            c.section_header(
                "QR payload",
                "Inert text and conservative UPI field parsing",
                "The payload is not clickable, no payment is initiated and the payee is not verified.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(v3.qr_panel(result.qr), unsafe_allow_html=True)

    if result.ocr is not None:
        st.markdown(
            c.section_header(
                "Screenshot text",
                "Extracted locally for you to correct",
                "Review OCR output carefully. Digits, links and names are the most common errors.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(v3.ocr_panel(result.ocr), unsafe_allow_html=True)

    if result.categories:
        st.markdown(
            c.section_header(
                "Related awareness",
                "Reading matched to the patterns found",
                "These are curated topics, not a predicted scam category for this input.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            c.awareness_grid(result.categories, open_all=False),
            unsafe_allow_html=True,
        )
    elif result.awareness_links:
        links = " · ".join(
            f'<a href="{c.esc(href)}">{c.esc(label)}</a>'
            for label, href in result.awareness_links
        )
        st.markdown(
            c.callout(
                "General safety applies",
                "No specific awareness category matched. Never share an OTP, PIN, "
                "CVV or password; verify links independently; report fraud at "
                "cybercrime.gov.in or call 1930.",
                "good",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="cs-v3-links">{links}</div>', unsafe_allow_html=True)

    with st.expander("Evidence ledger (every finding, labelled by source)"):
        st.markdown(v3.evidence_table(result.evidence), unsafe_allow_html=True)
    with st.expander("Limits of this analysis"):
        st.markdown("\n".join(f"- {item}" for item in result.limitations))
        st.caption(present.disclaimer_text())


def _message_mode(mode: str) -> None:
    kind = _KIND_BY_MODE[mode]
    st.markdown(
        c.callout(
            "Privacy: keep real codes out",
            "Do not paste a real OTP, PIN, CVV, card number or account number. "
            "Text is analysed in memory for this session; this project does not "
            "store or log it.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "Only the SMS scanner receives the trained English model score. WhatsApp, "
        "other chat text and email use the independent rules and URL structure only."
    )
    if "scan_text" not in st.session_state:
        st.session_state.scan_text = ""
    field_label = "Chat text" if mode == "Other text" else f"{mode} text"
    text = st.text_area(
        field_label,
        key="scan_text",
        height=190,
        max_chars=config.MAX_MESSAGE_CHARS,
        placeholder=_PLACEHOLDER_BY_MODE[mode],
        on_change=_invalidate,
    )
    st.markdown(
        f'<div class="cs-charcount"><b>{len(text or "")}</b> / {config.MAX_MESSAGE_CHARS} characters</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="cs-subhead">Try an example</div>', unsafe_allow_html=True)
    for row in range(0, len(content.EXAMPLES), 3):
        columns = st.columns(3, gap="small")
        for column, example in zip(columns, content.EXAMPLES[row : row + 3]):
            with column:
                st.button(
                    example["label"],
                    key=f"v3-example-{example['key']}",
                    on_click=_set_example,
                    args=(example["text"],),
                    width="stretch",
                )

    analyze = st.button(f"Analyze {mode} message", type="primary", key="v3-analyze-message", width="stretch")
    current = (text or "").strip()
    if analyze:
        result = _run(kind, current)
        if result is not None:
            st.session_state.scan_result = result
            st.session_state.scan_result_input = (mode, current)

    result = st.session_state.get("scan_result")
    stored = st.session_state.get("scan_result_input")
    if result is not None and stored == (mode, current) and current:
        _render_result(result)
    else:
        st.markdown(
            c.callout(
                "Ready when you are",
                "The result separates the model (SMS only), independent rules, URL "
                "structure and awareness guidance. Nothing is merged into one score.",
                "",
            ),
            unsafe_allow_html=True,
        )


def _url_mode() -> None:
    st.markdown(
        c.callout(
            "Never visits the link",
            "The address is parsed as text. This project performs no DNS lookup, "
            "HTTP request, redirect or content download. HTTPS is not treated as trust.",
            "good",
        ),
        unsafe_allow_html=True,
    )
    if "scan_url" not in st.session_state:
        st.session_state.scan_url = ""
    url = st.text_input(
        "Web address",
        key="scan_url",
        placeholder="https://example.com/login",
        on_change=_invalidate,
    )
    consent = st.checkbox(
        "Allow one external reputation check (optional)",
        key="scan_url_consent",
        help=(
            "Off by default. If enabled and the server has a provider configured, "
            "the URL is sent to that provider. The URL is never fetched by this project."
        ),
    )
    if not consent:
        st.caption("Structural analysis only — reputation not checked.")
    analyze = st.button("Analyze URL", type="primary", key="v3-analyze-url", width="stretch")
    current = (url or "").strip()
    if analyze:
        result = _run("url", current, consent=consent)
        if result is not None:
            st.session_state.scan_result = result
            st.session_state.scan_result_input = (("url", consent), current)

    result = st.session_state.get("scan_result")
    stored = st.session_state.get("scan_result_input")
    if result is not None and stored == (("url", consent), current) and current:
        _render_result(result)
    else:
        st.markdown(
            c.callout(
                "What structure can reveal",
                "Lookalike domains, embedded credentials, raw IPs, shorteners, "
                "punycode and unusual ports are warning signs. Their absence is not "
                "proof of safety.",
                "",
            ),
            unsafe_allow_html=True,
        )


def _screenshot_mode() -> None:
    st.markdown(
        c.callout(
            "Local OCR only",
            "The image is validated for type, bytes and pixel count, then processed "
            "locally. Nothing is uploaded to a cloud OCR service or retained after "
            "extraction; the OCR library removes its temporary file immediately.",
            "good",
        ),
        unsafe_allow_html=True,
    )
    upload = st.file_uploader(
        "Upload a screenshot",
        type=["png", "jpg", "jpeg", "webp", "bmp"],
        key="scan_screenshot",
        help="Maximum 8 MB and 24 million pixels. Malformed images are rejected.",
    )
    extract = st.button(
        "Extract text",
        type="primary",
        key="v3-extract-screenshot",
        width="stretch",
    )
    data = upload.getvalue() if upload is not None else b""
    digest = hashlib.sha256(data).hexdigest() if data else ""
    if extract and data:
        with st.spinner("Reading the image locally"):
            from scamdetector.ocr import run_ocr

            extracted = run_ocr(data)
        if extracted.status == "invalid":
            st.warning(extracted.note)
        else:
            st.session_state.scan_ocr_result = extracted
            st.session_state.scan_ocr_digest = digest
            st.session_state.pop("scan_manual_result", None)
            st.session_state.pop("scan_manual_input", None)

    extracted = st.session_state.get("scan_ocr_result")
    stored_digest = st.session_state.get("scan_ocr_digest")
    if extracted is None or stored_digest != digest or not digest:
        st.markdown(
            c.callout(
                "No image processed yet",
                "Upload a screenshot and extract its text. You review and correct the "
                "text before any scan runs. If OCR is unavailable, the manual box keeps "
                "the scanner usable.",
                "",
            ),
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        c.section_header(
            "Screenshot text",
            "Extracted locally for you to correct",
            "Review OCR output carefully. Digits, links and names are the most common errors.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(v3.ocr_panel(extracted), unsafe_allow_html=True)

    st.markdown(
        c.section_header(
            "Review before analysis",
            "Correct the text, then choose the channel",
            "The scan uses the corrected text below, not the raw OCR output. Nothing "
            "is stored outside this session.",
        ),
        unsafe_allow_html=True,
    )
    corrected_key = f"scan_corrected_text_{digest[:12]}"
    for stale_key in [
        key
        for key in st.session_state
        if key.startswith("scan_corrected_text_") and key != corrected_key
    ]:
        del st.session_state[stale_key]
    corrected = st.text_area(
        "Corrected text",
        value=extracted.text,
        key=corrected_key,
        height=190,
        max_chars=config.MAX_MESSAGE_CHARS,
        placeholder="Type or paste what the screenshot says",
    )
    manual_channel = st.selectbox(
        "Analyse corrected text as",
        list(_KIND_BY_MODE),
        key="scan_manual_channel",
    )
    st.caption(
        "Only SMS is scored by the trained English model. WhatsApp and e-mail use "
        "rules and URL structure only."
    )
    if st.button("Analyze corrected text", key="v3-analyze-corrected", type="primary"):
        manual = _run(_KIND_BY_MODE[manual_channel], (corrected or "").strip())
        if manual is not None:
            st.session_state.scan_manual_result = manual
            st.session_state.scan_manual_input = (manual_channel, (corrected or "").strip())
    manual_result = st.session_state.get("scan_manual_result")
    manual_stored = st.session_state.get("scan_manual_input")
    if manual_result is not None and manual_stored == (manual_channel, (corrected or "").strip()):
        st.markdown("<div class='cs-mt'></div>", unsafe_allow_html=True)
        _render_result(manual_result)
    else:
        st.markdown(
            c.callout(
                "Nothing has been scanned yet",
                "Correct the extracted text above, then press Analyze corrected text. "
                "No image is sent to a model.",
                "",
            ),
            unsafe_allow_html=True,
        )


def _qr_mode() -> None:
    st.markdown(
        c.callout(
            "Decode, do not pay",
            "A QR code is inert data. This project never opens the payload, starts a "
            "payment or verifies the payee. A payee name in a QR is self-declared.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
    upload = st.file_uploader(
        "Upload a QR image",
        type=["png", "jpg", "jpeg", "webp", "bmp"],
        key="scan_qr",
        help="Maximum 8 MB and 24 million pixels.",
    )
    consent = st.checkbox(
        "Allow an external reputation check if the QR contains a URL",
        key="scan_qr_consent",
        help="Off by default. Only a web URL is eligible; UPI payloads are never sent.",
    )
    analyze = st.button("Decode QR", type="primary", key="v3-analyze-qr", width="stretch")
    data = upload.getvalue() if upload is not None else b""
    digest = hashlib.sha256(data).hexdigest() if data else ""
    if analyze and data:
        result = _run("qr", image=data, consent=consent)
        if result is not None:
            st.session_state.scan_result = result
            st.session_state.scan_result_input = (("qr", consent), digest)

    result = st.session_state.get("scan_result")
    stored = st.session_state.get("scan_result_input")
    if result is not None and stored == (("qr", consent), digest) and digest:
        _render_result(result)
    else:
        st.markdown(
            c.callout(
                "No QR processed yet",
                "If no local decoder is installed, the result says so explicitly and "
                "you can paste the payload manually. Nothing is uploaded.",
                "",
            ),
            unsafe_allow_html=True,
        )


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Scan · three groups, separate evidence",
            "Check it before you click",
            "Messages (SMS, WhatsApp, email or other text), a link, or an image/QR "
            "code. Each scanner labels what it can and cannot tell you, and only "
            "SMS receives the trained English model score.",
        ),
        unsafe_allow_html=True,
    )
    with st.expander("What each scanner can and cannot do"):
        st.markdown(v3.channel_matrix(), unsafe_allow_html=True)
        st.markdown(
            c.defs(
                [
                    (
                        entry["label"],
                        "Reviewed English rules"
                        if entry["status"] == "reviewed_rules"
                        else "Keyword hint · not validated",
                    )
                    for entry in LANGUAGE_COVERAGE.values()
                ]
            ),
            unsafe_allow_html=True,
        )
        st.caption(
            "Only English rule patterns have positive and negative tests. Hindi, "
            "Kannada and romanised patterns are keyword hints; no multilingual model "
            "was trained or evaluated."
        )

    # An earlier tab may still hold a mode but no group. Infer the group so a
    # deep link such as ?page=scan opens the scanner the visitor last used.
    if st.session_state.get(_GROUP_KEY) not in _GROUPS:
        previous = st.session_state.get(_MODE_KEY)
        inferred = next(
            (name for name, modes in _GROUPS.items() if previous in modes),
            "Messages",
        )
        st.session_state[_GROUP_KEY] = inferred

    group = st.radio(
        "What do you have?",
        list(_GROUPS),
        key=_GROUP_KEY,
        horizontal=True,
        label_visibility="collapsed",
    )
    options = _GROUPS[group]
    if len(options) > 1:
        if st.session_state.get(_MODE_KEY) not in options:
            st.session_state[_MODE_KEY] = options[0]
        mode = st.radio(
            "Input type",
            list(options),
            key=_MODE_KEY,
            horizontal=True,
            label_visibility="collapsed",
        )
    else:
        mode = options[0]
    if group == "Messages":
        st.caption(
            "Other text uses the same fixed rules as WhatsApp. No model score is "
            "produced for WhatsApp, other chat text or email."
        )
    st.markdown("<div class='cs-mt'></div>", unsafe_allow_html=True)
    if mode in _KIND_BY_MODE:
        _message_mode(mode)
    elif mode == "URL":
        _url_mode()
    elif mode == "Screenshot":
        _screenshot_mode()
    else:
        _qr_mode()

    st.markdown(
        c.callout(
            "Official reporting, if money has moved",
            "Call 1930 immediately and file a complaint at cybercrime.gov.in. "
            "Keep screenshots and transaction references. No recovery is guaranteed.",
            "danger",
        ),
        unsafe_allow_html=True,
    )
