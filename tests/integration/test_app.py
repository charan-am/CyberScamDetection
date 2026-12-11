"""Integration tests that drive the real redesigned Streamlit app through AppTest."""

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

PAGE_TITLES = {
    "Home": "Think Before",
    "Message Detection": "Check a suspicious message",
    "Cyber Awareness": "Know the pattern before you respond",
    "Mobile Protection": "Protection in the moment you receive the message",
    "Model Performance": "Performance, measured once on held-out data",
    "About": "An explainable SMS safety aid, built honestly",
}


def _app() -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=180).run()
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


def _analyze(at: AppTest, text: str) -> AppTest:
    _go(at, "Message Detection")
    at.text_area[0].set_value(text).run()
    at.get_by_key("analyze-message").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    return at


def test_navigation_reaches_all_six_pages():
    at = _app()
    for page, title in PAGE_TITLES.items():
        _go(at, page)
        assert title in _rendered(at), page


def test_homepage_has_hero_stats_and_feature_cards():
    at = _app()
    rendered = _rendered(at)
    assert "Think Before" in rendered
    assert "You Click." in rendered
    assert "98.45%" in rendered
    assert "5,144" in rendered
    assert "Awareness categories" in rendered
    assert "AI message detection" in rendered
    assert "Cyber awareness" in rendered
    assert "Android mobile protection" in rendered
    assert "Model analytics" in rendered
    assert "These are held-out research measurements" in rendered


def test_hero_call_to_action_opens_detection():
    at = _app()
    at.get_by_key("hero-analyze").click().run()
    assert not at.exception
    assert at.pills[0].value == "Message Detection"
    assert "Check a suspicious message" in _rendered(at)


def test_spam_message_receives_prediction_and_three_layers():
    at = _analyze(_app(), SPAM_TEXT)
    rendered = _rendered(at)
    assert "Likely spam" in rendered
    assert "Model flagged" in rendered
    assert "Layer 1" in rendered
    assert "Layer 2" in rendered
    assert "Layer 3" in rendered
    assert "Why the model decided this" in rendered
    assert "Rule-based message characteristics" in rendered
    assert "Cyber awareness and safety guidance" in rendered


def test_rule_indicators_are_labelled_as_rules_not_predictions():
    at = _analyze(_app(), SPAM_TEXT)
    rendered = _rendered(at)
    assert "cs-rule-badge" in rendered
    assert "not part of the model's decision" in rendered
    assert "do not prove" in rendered


def test_gauge_shows_signal_threshold_and_disclaimer():
    at = _analyze(_app(), SPAM_TEXT)
    rendered = _rendered(at)
    assert "Model Spam Signal" in rendered
    assert "Lower model signal" in rendered
    assert "Higher model signal" in rendered
    assert "threshold 2.7" in rendered
    assert "linear rescaling" in rendered


def test_ham_message_is_not_flagged():
    at = _analyze(_app(), HAM_TEXT)
    rendered = _rendered(at)
    assert "No spam pattern detected" in rendered
    assert "not a guarantee" in rendered
    assert "Model not flagged" in rendered


def test_insufficient_vocabulary_is_shown_as_weak_evidence():
    at = _analyze(_app(), "zxqv blorf quux")
    rendered = _rendered(at)
    assert "recognised none of these words" in rendered


def test_empty_message_shows_validation_warning():
    at = _go(_app(), "Message Detection")
    at.get_by_key("analyze-message").click().run()
    assert not at.exception
    assert any("Enter a message" in w.value for w in at.warning)
    assert not at.error


def test_whitespace_only_message_is_rejected():
    at = _go(_app(), "Message Detection")
    at.text_area[0].set_value("   \n  ").run()
    at.get_by_key("analyze-message").click().run()
    assert not at.exception
    assert at.warning


def test_clear_button_removes_result_and_message():
    at = _analyze(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)
    at.get_by_key("clear-message").click().run()
    assert not at.exception
    assert at.text_area[0].value == ""
    assert "Likely spam" not in _rendered(at)


def test_example_button_loads_message_and_then_analyzes():
    at = _go(_app(), "Message Detection")
    at.get_by_key("example-lottery").click().run()
    assert "KBC lucky draw" in at.text_area[0].value
    at.get_by_key("analyze-message").click().run()
    assert not at.exception
    assert "Likely spam" in _rendered(at)


def test_example_button_invalidates_old_result():
    at = _analyze(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)
    at.get_by_key("example-ordinary").click().run()
    assert not at.exception
    assert "Likely spam" not in _rendered(at)
    assert "Model Spam Signal" not in _rendered(at)


def test_editing_message_invalidates_previous_prediction():
    at = _analyze(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)

    at.text_area[0].set_value(HAM_TEXT).run()
    assert "Likely spam" not in _rendered(at)
    assert "Model Spam Signal" not in _rendered(at)

    at.get_by_key("analyze-message").click().run()
    assert "No spam pattern detected" in _rendered(at)


def test_clearing_message_invalidates_previous_prediction():
    at = _analyze(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)

    at.text_area[0].set_value("").run()
    assert "Likely spam" not in _rendered(at)
    assert "Model Spam Signal" not in _rendered(at)


def test_consecutive_messages_never_show_stale_result():
    at = _analyze(_app(), SPAM_TEXT)
    assert "Likely spam" in _rendered(at)

    at.text_area[0].set_value(HAM_TEXT).run()
    at.get_by_key("analyze-message").click().run()
    rendered = _rendered(at)
    assert "No spam pattern detected" in rendered
    assert "Likely spam" not in rendered


def test_kannada_message_is_routed_to_honest_unsupported_notice():
    at = _analyze(_app(), "ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗಿದೆ, ಈ ಲಿಂಕ್ ಒತ್ತಿ OTP ಕಳುಹಿಸಿ")
    rendered = _rendered(at)
    assert "Kannada message detection is not available yet" in rendered
    assert "not scored" in rendered
    assert "Model Spam Signal" not in rendered
    assert "Likely spam" not in rendered


def test_other_script_gets_unsupported_notice():
    at = _analyze(_app(), "உங்கள் கணக்கு முடக்கப்பட்டது, இந்த இணைப்பைத் திறக்கவும்")
    rendered = _rendered(at)
    assert "not support" in rendered
    assert "not scored" in rendered


def test_numeric_only_message_is_not_scored():
    at = _analyze(_app(), "12345 67890")
    rendered = _rendered(at)
    assert "no letters" in rendered.lower()
    assert "not scored" in rendered
    assert "Model Spam Signal" not in rendered


def test_emoji_only_message_is_not_scored():
    at = _analyze(_app(), "😀😀😀")
    rendered = _rendered(at)
    assert "not scored" in rendered
    assert "Model Spam Signal" not in rendered


def test_mixed_script_message_is_not_scored():
    at = _analyze(_app(), "Your KYC is pending call now आपका खाता बंद हो जाएगा")
    rendered = _rendered(at)
    assert "mix" in rendered.lower()
    assert "not scored" in rendered
    assert "Model Spam Signal" not in rendered
    assert "Likely spam" not in rendered


def test_awareness_page_renders_seven_interactive_categories():
    at = _go(_app(), "Cyber Awareness")
    rendered = _rendered(at)
    assert rendered.count('class="cs-aw-card cs-aw-category"') == 7
    assert 'class="cs-aw-card cs-aw-emergency"' in rendered
    for title in (
        "UPI payment scams",
        "OTP and verification-code scams",
        "Phishing links and fake apps",
        "Fake job and task scams",
        "Lottery and prize scams",
        "Investment and trading scams",
        "Bank impersonation and KYC fraud",
    ):
        assert title in rendered
    assert "Warning signs" in rendered
    assert "How to protect yourself" in rendered
    assert "National Cyber Crime Reporting Portal" in rendered
    assert "1930" in rendered


def test_awareness_kannada_switch_preserves_review_disclaimer():
    at = _go(_app(), "Cyber Awareness")
    at.segmented_control[0].set_value("ಕನ್ನಡ (Kannada)").run()
    assert not at.exception
    warnings = "\n".join(w.value for w in at.warning)
    assert "ಪರಿಶೀಲಿಸಿಲ್ಲ" in warnings
    rendered = _rendered(at)
    assert "ಕನ್ನಡ" in rendered
    captions = "\n".join(c.value for c in at.caption)
    assert "Kannada ML classification is not available" in captions


def test_performance_page_reports_real_metrics_from_reports():
    at = _go(_app(), "Model Performance")
    rendered = _rendered(at)
    for value in ("0.9845", "0.8986", "0.9841", "0.9394", "0.9981", "0.9889"):
        assert value in rendered, value
    assert "True negative" in rendered
    assert "False positive" in rendered
    assert "False negative" in rendered
    assert "True positive" in rendered
    assert "Majority class (always ham)" in rendered
    assert "Single-keyword rule" in rendered
    assert "Train / validation / test" in rendered
    assert "Artifact SHA-256" in rendered
    assert "Dataset SHA-256" in rendered
    assert "Real-world performance can differ" in rendered


def test_performance_page_keeps_held_out_and_real_world_distinct():
    at = _go(_app(), "Model Performance")
    rendered = _rendered(at)
    assert "held-out" in rendered.lower()
    assert "not a guarantee" in rendered.lower()
    assert "0–10 gauge is a display rescaling" in rendered


def test_mobile_page_describes_real_workflow_and_honest_status():
    at = _go(_app(), "Mobile Protection")
    rendered = _rendered(at)
    assert "Receive SMS" in rendered
    assert "Share" in rendered
    assert "Illustration · not a screenshot" in rendered
    assert "No SMS-inbox permission" in rendered
    assert "no background scanning" in rendered.lower()
    assert "Physical phone" in rendered
    assert "Not tested — emulator only" in rendered
    assert "Public HTTPS backend" in rendered
    assert "Not deployed by this project" in rendered
    # The download is shown only when the local debug APK actually exists.
    if rendered.count("No public APK is published") == 0:
        assert [button.label for button in at.download_button] == ["Download debug APK"]
    else:
        assert not at.download_button


def test_mobile_page_does_not_claim_background_monitoring():
    at = _go(_app(), "Mobile Protection")
    rendered = _rendered(at).lower()
    assert "no background scanning" in rendered
    assert "automatic background sms monitoring is available" not in rendered
    assert "never reads your inbox" in rendered


def test_about_page_has_developer_licences_and_privacy():
    at = _go(_app(), "About")
    rendered = _rendered(at)
    assert "Charan A M" in rendered
    assert "CyberScamDetection" in rendered
    assert "AI-Based Cyber Scam Detection and Awareness System" in rendered
    assert "https://github.com/charan-am/CyberScamDetection" in rendered
    assert "UCI SMS Spam Collection" in rendered
    assert "CC BY 4.0" in rendered
    assert "MIT" in rendered
    assert "Streamlit Community Cloud" in rendered
    assert "not been independently verified" in rendered
    assert "runs entirely on the local machine" not in rendered.lower()


def test_footer_has_author_and_emergency_reporting():
    at = _app()
    rendered = _rendered(at)
    assert "Developed by Charan A M" in rendered
    assert "Money already transferred?" in rendered
    assert "cybercrime.gov.in" in rendered
    assert "1930" in rendered


def test_quick_facts_sidebar_is_removed():
    at = _app()
    assert "Quick facts" not in _rendered(at)
    assert not at.sidebar.markdown
    assert not at.sidebar.button
