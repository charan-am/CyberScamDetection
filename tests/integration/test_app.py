"""Integration tests that drive the real V3.2 Streamlit app through AppTest.

The suite exercises the four-section navigation, all six scanners inside three
groups, the local assistant, the Academy, the incident checklist, the protection
surfaces and the tabbed Resources evidence. Tabs are all executed by Streamlit,
so widgets inside a tab are testable even when another tab is visually active.
"""

from __future__ import annotations

import html
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[2] / "app" / "streamlit_app.py"

SPAM_TEXT = (
    "Congratulations! Your number won Rs 25,00,000 in the lucky draw. "
    "Pay Rs 6,500 processing fee and share your OTP on WhatsApp within 24 hours."
)
HAM_TEXT = "I will be home late tonight, please start dinner without me."

PAGES = ("Home", "Scan", "Protection", "Resources")

PAGE_MARKERS = {
    "Home": "Stay alert. Stay protected.",
    "Scan": "Check it before you click",
    "Protection": "Set it up once, then check in the moment",
    "Resources": "Guidance, sources and honest limits",
}


def _app() -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=300).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _go(at: AppTest, page: str) -> AppTest:
    at.pills[0].set_value(page).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _rendered(at: AppTest) -> str:
    body = "\n".join(m.value for m in at.markdown)
    captions = "\n".join(c.value for c in at.caption)
    return html.unescape(f"{body}\n{captions}")


def _button(at: AppTest, label: str):
    return next(button for button in at.button if button.label == label)


def _scan_mode(at: AppTest, mode: str) -> AppTest:
    _go(at, "Scan")
    if mode in ("SMS", "WhatsApp", "Email", "Other text"):
        at.radio(key="scan_group").set_value("Messages").run()
        at.radio(key="scan_mode").set_value(mode).run()
    elif mode == "URL":
        at.radio(key="scan_group").set_value("Links").run()
    else:
        at.radio(key="scan_group").set_value("Images & QR").run()
        at.radio(key="scan_mode").set_value(mode).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _resources(at: AppTest, guide: str | None = None) -> AppTest:
    _go(at, "Resources")
    if guide is not None:
        at.get_by_key("resources_guide").set_value(guide).run()
        assert not at.exception, [e.value for e in at.exception]
    return at


def _analyze_sms(at: AppTest, text: str) -> AppTest:
    _go(at, "Scan")
    at.get_by_key("scan_text").set_value(text).run()
    at.get_by_key("v3-analyze-message").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    return at


def test_navigation_reaches_all_four_sections():
    at = _app()
    assert tuple(at.pills[0].options) == PAGES
    for page in PAGES:
        _go(at, page)
        assert PAGE_MARKERS[page] in _rendered(at), page


def test_homepage_is_compact_and_offers_three_scan_groups():
    at = _app()
    rendered = _rendered(at)
    assert "Stay alert. Stay protected." in rendered
    assert "Check a message, link, screenshot or QR code before you pay" in rendered
    labels = [b.label for b in at.button]
    assert "Start a scan" in labels
    assert "Messages · SMS, WhatsApp or email text" in labels
    assert "Links · A web address" in labels
    assert "Images & QR · Screenshot or QR code" in labels
    # The old oversized hero markup must not return (the CSS class remains for
    # other pages that still use it).
    assert 'class="cs-hero"' not in rendered
    assert "Held-out SMS accuracy" not in rendered


def test_quick_scan_buttons_open_the_matching_scanner():
    at = _app()
    at.get_by_key("quick-images-qr").click().run()
    assert not at.exception
    assert at.pills[0].value == "Scan"
    assert at.radio(key="scan_group").value == "Images & QR"
    assert at.radio(key="scan_mode").value == "Screenshot"
    assert PAGE_MARKERS["Scan"] in _rendered(at)


def test_hero_scan_button_opens_sms_scanner():
    at = _app()
    at.get_by_key("home-scan").click().run()
    assert not at.exception
    assert at.pills[0].value == "Scan"
    assert at.radio(key="scan_group").value == "Messages"
    assert at.radio(key="scan_mode").value == "SMS"


def test_home_protection_button_opens_protection():
    at = _app()
    at.get_by_key("home-protection").click().run()
    assert not at.exception
    assert at.pills[0].value == "Protection"


def test_spam_sms_shows_model_and_separate_rule_layers():
    at = _analyze_sms(_app(), SPAM_TEXT)
    rendered = _rendered(at)
    assert "Likely spam" in rendered
    assert "Model flagged" in rendered
    assert "English SMS model — separate layer" in rendered
    assert "Independent rule indicators" in rendered
    assert "Requests an OTP, PIN or password" in rendered
    assert "no single fraud probability" in rendered.lower()
    # Advanced model detail is available but lives in an expander.
    labels = [expander.label for expander in at.expander]
    assert any("SMS model detail" in label for label in labels)


def test_ham_sms_is_not_flagged():
    rendered = _rendered(_analyze_sms(_app(), HAM_TEXT))
    assert "No spam pattern detected" in rendered
    assert "Model not flagged" in rendered


def test_whatsapp_scanner_shows_rules_without_a_model_score():
    at = _scan_mode(_app(), "WhatsApp")
    at.get_by_key("scan_text").set_value("Please share your OTP to verify your account.").run()
    at.get_by_key("v3-analyze-message").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "No model score is shown for this channel" in rendered
    assert "Requests an OTP, PIN or password" in rendered
    assert "Likely spam" not in rendered
    assert "Model Spam Signal" not in rendered


def test_other_chat_text_uses_rules_only():
    at = _scan_mode(_app(), "Other text")
    assert at.text_area[0].label == "Chat text"
    assert "Other text uses the same fixed rules as WhatsApp" in _rendered(at)


def test_email_scanner_is_a_first_class_channel():
    at = _scan_mode(_app(), "Email")
    assert at.text_area[0].label == "Email text"
    assert "Only the SMS scanner receives the trained English model score" in _rendered(at)


def test_three_scan_groups_expose_all_six_scanners():
    at = _go(_app(), "Scan")
    assert tuple(at.radio(key="scan_group").options) == (
        "Messages",
        "Links",
        "Images & QR",
    )
    assert tuple(at.radio(key="scan_mode").options) == (
        "SMS",
        "WhatsApp",
        "Email",
        "Other text",
    )
    _scan_mode(at, "Screenshot")
    assert tuple(at.radio(key="scan_mode").options) == ("Screenshot", "QR")


def test_editing_the_message_invalidates_the_previous_result():
    at = _analyze_sms(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)
    at.get_by_key("scan_text").set_value(HAM_TEXT).run()
    assert "Likely spam" not in _rendered(at)
    assert "Model Spam Signal" not in _rendered(at)
    at.get_by_key("v3-analyze-message").click().run()
    assert "No spam pattern detected" in _rendered(at)


def test_example_button_invalidates_an_old_result():
    at = _analyze_sms(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)
    at.get_by_key("v3-example-ordinary").click().run()
    assert not at.exception
    assert "Likely spam" not in _rendered(at)
    assert "Model Spam Signal" not in _rendered(at)


def test_url_mode_reports_structure_only_and_never_claims_reputation():
    at = _scan_mode(_app(), "URL")
    at.get_by_key("scan_url").set_value("https://sbi-kyc-verify.example/login").run()
    at.get_by_key("v3-analyze-url").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Possible imitation of" in rendered
    assert "Structural analysis only" in rendered
    assert "registered domain" in rendered.lower()


def test_url_mode_consent_off_by_default():
    at = _scan_mode(_app(), "URL")
    assert at.checkbox(key="scan_url_consent").value is False
    assert "Structural analysis only — reputation not checked" in _rendered(at)


def test_screenshot_mode_offers_manual_fallback_copy():
    at = _scan_mode(_app(), "Screenshot")
    assert not at.exception
    rendered = _rendered(at)
    assert "Local OCR only" in rendered
    assert "manual box" in rendered.lower()


def test_qr_mode_states_it_never_pays():
    at = _scan_mode(_app(), "QR")
    assert not at.exception
    rendered = _rendered(at)
    assert "Decode, do not pay" in rendered
    assert "self-declared" in rendered


def test_scan_explainer_separates_reviewed_rules_from_language_hints():
    rendered = _rendered(_go(_app(), "Scan"))
    assert "Reviewed English rules" in rendered
    assert "Keyword hint · not validated" in rendered
    assert "no multilingual model" in rendered.lower()


def test_assistant_answers_otp_question_locally():
    at = _resources(_app(), "Ask the assistant")
    at.get_by_key("assistant_question").set_value("I shared my OTP with a caller").run()
    at.get_by_key("assistant-ask").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "No genuine bank, delivery company, government office or support agent" in rendered
    assert "local knowledge base" in rendered
    assert "System prompt" not in rendered


def test_assistant_states_it_does_not_use_an_external_model():
    at = _resources(_app(), "Ask the assistant")
    rendered = _rendered(at)
    captions = "\n".join(c.value for c in at.caption)
    assert "does not call an external AI model" in rendered
    assert "No external LLM is configured" in captions


def test_incident_checklist_for_money_lost_is_immediate():
    at = _resources(_app(), "Incident Response")
    at.selectbox(key="incident_type").set_value("upi_fraud").run()
    at.checkbox(key="incident_money_lost").set_value(True).run()
    at.get_by_key("incident-generate").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "IMMEDIATE" in rendered
    assert "1930" in rendered
    assert "freeze" in rendered.lower()
    assert "Download checklist (.txt)" in [b.label for b in at.download_button]


def test_protection_exposes_accessibility_and_review_status():
    at = _go(_app(), "Protection")
    assert at.toggle(key="access_large_type").value is False
    at.toggle(key="access_large_type").set_value(True).run()
    assert not at.exception
    at.radio(key="family_language").set_value("हिन्दी (Hindi)").run()
    assert not at.exception
    rendered = _rendered(at)
    assert "review pending" in rendered
    assert "Draft Hindi guidance" in rendered
    assert "No surveillance" in rendered


def test_protection_has_android_extension_privacy_and_install_tabs():
    at = _go(_app(), "Protection")
    labels = [tab.label for tab in at.tabs]
    assert labels == [
        "Android app",
        "Browser extension",
        "Privacy",
        "Install & usage",
        "Family & accessibility",
    ]
    rendered = _rendered(at)
    assert "Manifest V3" in rendered
    assert "Three narrow permissions, explained" in rendered
    assert "Load the unpacked extension" in rendered
    assert "No accounts, no purchases" in rendered


def test_resources_renders_curated_advisories_and_awareness():
    rendered = _rendered(_resources(_app(), "Awareness library"))
    assert "Know the pattern before you respond" in rendered
    assert "cybercrime.gov.in" in rendered
    rendered = _rendered(_resources(_app(), "Advisories"))
    assert "Curated advisories with provenance" in rendered
    assert "UPI collect requests: approving is paying" in rendered
    assert "RBI Sachet" in rendered


def test_resources_separates_research_sources_and_government_guidance():
    rendered = _rendered(_go(_app(), "Resources"))
    assert "Contributions to the study of SMS spam filtering" in rendered
    assert "10.1145/2034691.2034742" in rendered
    assert "UCI SMS Spam Collection" in rendered
    assert "cybercrime.gov.in" in rendered
    assert "CERT-In" in rendered
    assert "Awareness booklets" in rendered
    assert "1930" in rendered


def test_academy_quiz_passes_with_correct_answers_and_explains():
    at = _resources(_app(), "Cyber Academy")
    lesson_id = at.selectbox(key="academy_lesson").value
    assert lesson_id
    from scamdetector import academy

    lesson = academy.get_lesson(lesson_id)
    for question in lesson.quiz:
        at.radio(key=f"quiz-{lesson.id}-{question.id}").set_value(question.correct_index)
    _button(at, "Submit answers").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Passed" in rendered
    assert "Correct" in rendered
    assert "This is not a certification" in rendered


def test_academy_exercise_gives_an_explanation():
    at = _resources(_app(), "Cyber Academy")
    lesson_id = at.selectbox(key="academy_lesson").value
    from scamdetector import academy

    lesson = academy.get_lesson(lesson_id)
    correct = next(option for option in lesson.exercise.options if option.correct)
    at.radio(key=f"exercise-{lesson.exercise.id}-choice").set_value(correct.id)
    _button(at, "Check my answer").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Correct" in rendered
    assert html.escape(lesson.exercise.takeaway) in rendered or lesson.exercise.takeaway in rendered


def test_resources_shows_real_metrics_and_coverage():
    at = _go(_app(), "Resources")
    rendered = _rendered(at)
    for value in ("0.9845", "0.8986", "0.9841", "0.9394"):
        assert value in rendered, value
    assert "What each scanner actually receives in V3.2" in rendered
    assert "WhatsApp text" in rendered
    assert "No WhatsApp-validated model is claimed" in rendered
    assert 'data-label="Honest limit"' in rendered
    assert 'data-label="Status"' in rendered
    labels = [expander.label for expander in at.expander]
    assert "Why there is no universal fraud probability" in labels
    assert "Evaluation boundaries" in labels


def test_resources_keeps_attribution_and_licences():
    rendered = _rendered(_go(_app(), "Resources"))
    assert "Charan A M" in rendered
    assert "What it is, and what it is not" in rendered
    assert "UCI SMS Spam Collection" in rendered
    assert "CC BY 4.0" in rendered
    assert "MIT" in rendered
    assert "Manifest V3" in rendered


def test_footer_keeps_author_and_emergency_reporting():
    rendered = _rendered(_app())
    assert "Charan A M" in rendered
    assert "CyberScamDetection v" in rendered
    assert "Money already transferred?" in rendered
    assert "cybercrime.gov.in" in rendered
    assert "1930" in rendered


def test_no_sidebar_widgets_are_used():
    at = _app()
    assert not at.sidebar.markdown
    assert not at.sidebar.button
