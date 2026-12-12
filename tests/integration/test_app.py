"""Integration tests that drive the real V3 Streamlit app through AppTest.

The suite exercises the eight-section navigation, each scanner channel's honest
labels, the local assistant, the academy, the incident checklist and the
accessibility/protection surfaces.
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

PAGES = (
    "Home",
    "Scan Centre",
    "AI Assistant",
    "Protection",
    "Cyber Academy",
    "Incident Response",
    "Analytics",
    "About",
)

PAGE_MARKERS = {
    "Home": "Check the message.",
    "Scan Centre": "One place to check a message, link, screenshot or QR",
    "AI Assistant": "Ask a cyber-safety question, get curated guidance",
    "Protection": "Protection for the moment, and for the family",
    "Cyber Academy": "Learn the pattern, then prove you can spot it",
    "Incident Response": "I think I have been scammed",
    "Analytics": "Performance, measured once on held-out data",
    "About": "AI CyberGuardian, built honestly",
}


def _app() -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=240).run()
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


def _analyze_sms(at: AppTest, text: str) -> AppTest:
    _go(at, "Scan Centre")
    at.get_by_key("scan_text").set_value(text).run()
    at.get_by_key("v3-analyze-message").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    return at


def test_navigation_reaches_all_eight_sections():
    at = _app()
    for page in PAGES:
        _go(at, page)
        assert PAGE_MARKERS[page] in _rendered(at), page


def test_homepage_has_hero_stats_and_entry_points():
    rendered = _rendered(_app())
    assert "AI CyberGuardian" in rendered
    assert "Check the message." in rendered
    assert "Keep the money." in rendered
    assert "98.45%" in rendered
    assert "6" in rendered
    assert "No single probability is claimed across channels" in rendered
    for label in ("Scan Centre", "AI Assistant", "Protection", "Cyber Academy", "Incident Response", "Analytics"):
        assert label in rendered


def test_hero_scan_button_opens_the_scan_centre():
    at = _app()
    at.get_by_key("hero-scan").click().run()
    assert not at.exception
    assert at.pills[0].value == "Scan Centre"
    assert PAGE_MARKERS["Scan Centre"] in _rendered(at)


def test_spam_sms_shows_model_and_separate_rule_layers():
    at = _analyze_sms(_app(), SPAM_TEXT)
    rendered = _rendered(at)
    assert "Likely spam" in rendered
    assert "Model flagged" in rendered
    assert "English SMS model — separate layer" in rendered
    assert "Independent rule indicators" in rendered
    assert "Requests an OTP, PIN or password" in rendered
    assert "no single fraud probability" in rendered.lower()


def test_ham_sms_is_not_flagged():
    rendered = _rendered(_analyze_sms(_app(), HAM_TEXT))
    assert "No spam pattern detected" in rendered
    assert "Model not flagged" in rendered


def test_whatsapp_channel_shows_rules_without_a_model_score():
    at = _go(_app(), "Scan Centre")
    at.selectbox(key="scan_channel").set_value("WhatsApp text").run()
    at.get_by_key("scan_text").set_value("Please share your OTP to verify your account.").run()
    at.get_by_key("v3-analyze-message").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "No model score is shown for this channel" in rendered
    assert "Requests an OTP, PIN or password" in rendered
    assert "Likely spam" not in rendered
    assert "Model Spam Signal" not in rendered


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
    at = _go(_app(), "Scan Centre")
    at.radio(key="scan_mode").set_value("URL").run()
    at.get_by_key("scan_url").set_value("https://sbi-kyc-verify.example/login").run()
    at.get_by_key("v3-analyze-url").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Possible imitation of" in rendered
    assert "Structural analysis only" in rendered
    assert "registered domain" in rendered.lower()


def test_url_mode_consent_off_by_default():
    at = _go(_app(), "Scan Centre")
    at.radio(key="scan_mode").set_value("URL").run()
    assert at.checkbox(key="scan_url_consent").value is False
    assert "Structural analysis only — reputation not checked" in _rendered(at)


def test_screenshot_mode_offers_manual_fallback_copy():
    at = _go(_app(), "Scan Centre")
    at.radio(key="scan_mode").set_value("Screenshot").run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Local OCR only" in rendered
    assert "manual box" in rendered.lower()


def test_qr_mode_states_it_never_pays():
    at = _go(_app(), "Scan Centre")
    at.radio(key="scan_mode").set_value("QR").run()
    assert not at.exception
    rendered = _rendered(at)
    assert "Decode, do not pay" in rendered
    assert "self-declared" in rendered


def test_assistant_answers_otp_question_locally():
    at = _go(_app(), "AI Assistant")
    at.get_by_key("assistant_question").set_value("I shared my OTP with a caller").run()
    at.get_by_key("assistant-ask").click().run()
    assert not at.exception
    rendered = _rendered(at)
    assert "No genuine bank, delivery company, government office or support agent" in rendered
    assert "local knowledge base" in rendered
    assert "System prompt" not in rendered


def test_assistant_states_it_does_not_use_an_external_model():
    at = _go(_app(), "AI Assistant")
    rendered = _rendered(at)
    captions = "\n".join(c.value for c in at.caption)
    assert "does not call an external AI model" in rendered
    assert "No external LLM is configured" in captions


def test_incident_checklist_for_money_lost_is_immediate():
    at = _go(_app(), "Incident Response")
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
    # Kannada and Hindi guidance must show review status, not hide it.
    at.radio(key="family_language").set_value("हिन्दी (Hindi)").run()
    assert not at.exception
    rendered = _rendered(at)
    assert "review pending" in rendered
    assert "Draft Hindi guidance" in rendered
    assert "No surveillance" in rendered


def test_protection_renders_curated_advisories_and_awareness():
    rendered = _rendered(_go(_app(), "Protection"))
    assert "Curated advisories with provenance" in rendered
    assert "UPI collect requests: approving is paying" in rendered
    assert "cybercrime.gov.in" in rendered
    assert "RBI Sachet" in rendered


def test_academy_quiz_passes_with_correct_answers_and_explains():
    at = _go(_app(), "Cyber Academy")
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
    at = _go(_app(), "Cyber Academy")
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


def test_analytics_shows_real_metrics_and_v3_coverage():
    at = _go(_app(), "Analytics")
    rendered = _rendered(at)
    for value in ("0.9845", "0.8986", "0.9841", "0.9394", "0.9981", "0.9889"):
        assert value in rendered, value
    assert "What each channel actually receives in V3" in rendered
    assert "WhatsApp text" in rendered
    assert "No WhatsApp-validated model is claimed" in rendered
    # The narrow-viewport card layout relies on these labels being present.
    assert 'data-label="Honest limit"' in rendered
    assert 'data-label="Status"' in rendered
    labels = [expander.label for expander in at.expander]
    assert "Why there is no universal fraud probability" in labels
    assert "Evaluation boundaries" in labels


def test_about_page_is_updated_and_keeps_licences():
    rendered = _rendered(_go(_app(), "About"))
    assert "Charan A M" in rendered
    assert "AI CyberGuardian, built honestly" in rendered
    assert "UCI SMS Spam Collection" in rendered
    assert "CC BY 4.0" in rendered
    assert "MIT" in rendered
    assert "Manifest V3 browser extension" in rendered


def test_footer_keeps_author_and_emergency_reporting():
    rendered = _rendered(_app())
    assert "Developed by Charan A M" in rendered
    assert "Money already transferred?" in rendered
    assert "cybercrime.gov.in" in rendered
    assert "1930" in rendered


def test_no_sidebar_widgets_are_used():
    at = _app()
    assert not at.sidebar.markdown
    assert not at.sidebar.button
