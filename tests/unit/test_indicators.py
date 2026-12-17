"""Unit tests for deterministic scam-pattern indicators."""

from __future__ import annotations

import pytest

from scamdetector.indicators import (
    INDICATOR_LABELS,
    LANGUAGE_COVERAGE,
    detect_indicators,
    top_indicator_codes,
)


def _codes(text: str) -> list[str]:
    return [item.code for item in detect_indicators(text)]


@pytest.mark.unit
@pytest.mark.parametrize("text", ["", "   ", "\n\t", None, 123])
def test_blank_or_non_string_input_returns_no_indicators(text):
    assert detect_indicators(text) == ()


@pytest.mark.unit
def test_otp_request_is_detected_with_evidence_and_high_severity():
    indicators = detect_indicators("Please share your OTP now to verify the account")
    otp = next(item for item in indicators if item.code == "otp_request")
    assert otp.severity == "high"
    assert "otp" in otp.evidence
    assert otp.source == "rule"


@pytest.mark.unit
def test_negated_otp_advice_is_not_flagged_as_a_request():
    text = "Never share your OTP or PIN with anyone, not even bank staff."
    assert "otp_request" not in _codes(text)


@pytest.mark.unit
def test_short_keyword_does_not_match_inside_an_unrelated_word():
    # "pin" must not match inside "shopping"; "upi" must not match inside "stupid".
    assert detect_indicators("I am shopping and feel stupid today") == ()


@pytest.mark.unit
def test_upi_collect_request_is_detected():
    text = "You have a pending collect request on GPay. Approve the UPI request."
    assert "upi_payment" in _codes(text)


@pytest.mark.unit
def test_upi_uri_is_detected():
    assert "upi_payment" in _codes("Open upi://pay?pa=merchant@okaxis&am=500")


@pytest.mark.unit
def test_prize_with_fee_is_detected():
    text = "Congratulations! You won a prize of Rs 25,00,000. Pay the processing fee."
    assert "prize" in _codes(text)


@pytest.mark.unit
def test_prize_without_amount_or_action_is_not_flagged():
    assert "prize" not in _codes("The prize distribution ceremony is tomorrow.")


@pytest.mark.unit
def test_job_with_deposit_is_detected():
    text = "Work from home and earn daily. Pay a registration fee to start data entry."
    assert "job" in _codes(text)


@pytest.mark.unit
def test_investment_promise_is_detected():
    assert "investment" in _codes("Guaranteed returns with our crypto trading signal group.")


@pytest.mark.unit
def test_digital_arrest_impersonation_is_detected():
    text = "This is a CBI officer. A narcotics parcel is in your name. Stay on the video call and do not tell anyone."
    assert "digital_arrest" in _codes(text)


@pytest.mark.unit
def test_parcel_pretext_with_payment_is_detected():
    text = "Your courier parcel is held at customs. Pay the duty charge to release it."
    assert "parcel" in _codes(text)


@pytest.mark.unit
def test_bank_kyc_pretext_is_detected():
    text = "Your SBI account will be blocked. Complete KYC verification now."
    assert "banking_kyc" in _codes(text)


@pytest.mark.unit
def test_urgency_with_payment_is_detected():
    text = "Urgent: pay now to avoid suspension of your service."
    assert "urgent_payment" in _codes(text)


@pytest.mark.unit
def test_credential_request_is_detected():
    text = "Enter your login username and user id to continue."
    assert "credential_request" in _codes(text)


@pytest.mark.unit
def test_password_request_is_labelled_as_a_sensitive_request():
    # A password is more sensitive than a generic credential, so the stricter
    # high-severity OTP-style indicator is the expected one here.
    codes = _codes("Enter your net banking password to continue.")
    assert "otp_request" in codes


@pytest.mark.unit
def test_link_is_detected_once_and_is_informational():
    indicators = detect_indicators("Track it at https://example.com/track and www.example.org")
    links = [item for item in indicators if item.code == "link"]
    assert len(links) == 1
    assert links[0].severity == "info"
    # Evidence shows only the host, never the full address or its query string.
    assert links[0].evidence[0] == "example.com"


@pytest.mark.unit
def test_order_is_stable_and_matches_the_published_label_order():
    text = "Share your OTP at https://x.example to pay the UPI collect request urgently."
    codes = _codes(text)
    positions = [list(INDICATOR_LABELS).index(code) for code in codes]
    assert positions == sorted(positions)


@pytest.mark.unit
def test_top_indicator_codes_prioritises_high_severity():
    indicators = detect_indicators(
        "Share your OTP now and pay via the UPI collect request at https://x.example"
    )
    top = top_indicator_codes(indicators, limit=2)
    assert top[0] == "otp_request"


@pytest.mark.unit
def test_labels_are_defined_for_every_emitted_code():
    for text in (
        "share your OTP",
        "upi://pay?pa=a@b",
        "you won a prize of Rs 10 pay fee",
        "guaranteed returns",
        "work from home registration fee",
        "digital arrest",
        "parcel held pay duty",
        "kyc account blocked",
        "urgent pay now",
        "enter your password",
        "see https://example.com",
    ):
        for item in detect_indicators(text):
            assert item.code in INDICATOR_LABELS
            assert item.label


# ---------------------------------------------------------------------------
# V3.1 indicator expansion: positive, negative and ambiguous cases
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_qr_receive_pretext_is_detected():
    text = "Scan this QR code to receive your refund of Rs 500."
    assert "qr_request" in _codes(text)


@pytest.mark.unit
def test_plain_payment_qr_advice_is_not_the_receive_pretext():
    # Paying a merchant by QR is normal; this rule is about "scan to receive".
    assert "qr_request" not in _codes("Scan the QR code at the shop counter to pay.")


@pytest.mark.unit
def test_fake_customer_care_with_remote_access_is_detected():
    text = "Amazon customer care helpline: install AnyDesk for support and get your refund."
    assert "customer_care" in _codes(text)


@pytest.mark.unit
def test_genuine_customer_care_hours_notice_is_not_flagged():
    assert "customer_care" not in _codes("Our customer care helpline is open 9 AM to 6 PM.")


@pytest.mark.unit
def test_advance_fee_loan_is_detected():
    text = "Pre-approved personal loan approved. Pay the processing fee on WhatsApp for disbursal."
    assert "loan" in _codes(text)


@pytest.mark.unit
def test_genuine_loan_status_message_is_not_flagged():
    assert "loan" not in _codes(
        "Your home loan application is under review. The branch will contact you."
    )


@pytest.mark.unit
def test_marketplace_qr_or_otp_pretext_is_detected():
    text = "I am an army officer from OLX. Scan this QR for the courier charge and send a screenshot."
    codes = _codes(text)
    assert "marketplace" in codes


@pytest.mark.unit
def test_genuine_marketplace_sale_listing_is_not_flagged():
    assert "marketplace" not in _codes(
        "Your OLX ad for the sofa is live. A buyer will contact you through the app."
    )


@pytest.mark.unit
def test_government_scheme_with_fee_or_otp_is_detected():
    text = "PM Kisan government scheme subsidy: pay the registration fee and share OTP to apply."
    assert "government_scheme" in _codes(text)


@pytest.mark.unit
def test_generic_scheme_announcement_without_request_is_not_flagged():
    assert "government_scheme" not in _codes(
        "The government scheme for farmers was announced in the budget."
    )


@pytest.mark.unit
def test_romance_emergency_money_request_is_detected():
    text = "My dear, I love you. I am stranded and need money for a hospital emergency."
    assert "romance_emergency" in _codes(text)


@pytest.mark.unit
def test_affection_without_a_money_request_is_not_flagged():
    assert "romance_emergency" not in _codes("My dear, happy anniversary. I love you.")


@pytest.mark.unit
def test_routine_debit_alert_with_balance_is_not_a_scam():
    text = "Rs 2,500 debited from A/c XX1234 on 01-01. Available balance Rs 10,000."
    assert detect_indicators(text) == ()


@pytest.mark.unit
def test_routine_credit_alert_is_not_a_scam():
    text = "Your salary of Rs 50,000 was credited to your account. Thank you."
    assert detect_indicators(text) == ()


@pytest.mark.unit
def test_debit_alert_with_a_link_is_not_treated_as_routine():
    text = "Rs 2,500 debited. Verify now at https://example.com/verify or your account is blocked."
    assert "link" in _codes(text)


@pytest.mark.unit
def test_genuine_interview_invite_is_not_flagged():
    text = "Interview scheduled tomorrow at 10 AM for the software engineer role. Please carry your resume."
    assert detect_indicators(text) == ()


@pytest.mark.unit
@pytest.mark.parametrize(
    "text",
    [
        "आपका खाता बंद हो जाएगा, केवाईसी अपडेट करें",
        "ನಿಮ್ಮ ಬಹುಮಾನ ಗೆದ್ದಿದ್ದೀರಿ, ಒಟಿಪಿ ಕಳುಹಿಸಿ",
        "aapka account band ho jayega, otp bhejo",
    ],
)
def test_multilingual_hints_are_detected_and_labelled_unvalidated(text):
    indicators = detect_indicators(text)
    assert indicators
    assert all(item.coverage == "multilingual_unvalidated" for item in indicators)


@pytest.mark.unit
def test_multilingual_hint_never_masquerades_as_reviewed_english():
    hint = next(
        item
        for item in detect_indicators("aapka account band ho jayega, otp bhejo")
        if item.coverage == "multilingual_unvalidated"
    )
    assert "keyword hint only" in hint.detail.lower()


@pytest.mark.unit
def test_language_coverage_marks_non_english_as_unvalidated_hints():
    assert LANGUAGE_COVERAGE["en"]["status"] == "reviewed_rules"
    for code in ("hi", "kn", "romanised"):
        assert LANGUAGE_COVERAGE[code]["status"] == "pattern_hint"
