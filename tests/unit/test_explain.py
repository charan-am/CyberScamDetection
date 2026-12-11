import pytest

from scamdetector import config
from scamdetector.explain import detect_signals, top_contributions


@pytest.mark.unit
def test_contributions_are_signed_and_ranked(tiny_pipeline):
    positive, negative = top_contributions(tiny_pipeline, "win free prize", k=5)
    assert positive, "expected at least one spam-leaning term"
    assert positive[0].weight > 0
    assert all(item.weight > 0 for item in positive)
    assert all(item.weight < 0 for item in negative)
    assert positive == sorted(positive, key=lambda item: -item.weight)
    assert negative == sorted(negative, key=lambda item: item.weight)


@pytest.mark.unit
def test_unknown_vocabulary_returns_no_terms(tiny_pipeline):
    positive, negative = top_contributions(tiny_pipeline, "zzz qqq", k=5)
    assert positive == [] and negative == []


@pytest.mark.unit
def test_known_ham_word_leans_negative(tiny_pipeline):
    _, negative = top_contributions(tiny_pipeline, "station tomorrow", k=5)
    assert {item.term for item in negative} & {"station", "tomorrow"}


@pytest.mark.unit
def test_detects_link_phone_amount_and_code_request():
    text = "URGENT! Share your OTP, pay Rs 5000 at http://x.example or call 9876543210"
    codes = {signal.code for signal in detect_signals(text)}
    assert {"url", "phone", "amount", "urgency", "otp"} <= codes


@pytest.mark.unit
def test_detects_shortened_links():
    codes = {signal.code for signal in detect_signals("claim at bit.ly/abc")}
    assert "short_url" in codes


@pytest.mark.unit
def test_detects_caps_abuse():
    codes = {signal.code for signal in detect_signals("CONGRATULATIONS YOU HAVE WON A FREE PRIZE TODAY")}
    assert "caps" in codes


@pytest.mark.unit
def test_plain_message_has_no_signals():
    assert detect_signals("see you at lunch") == []


@pytest.mark.unit
def test_substrings_do_not_create_false_sensitive_term_signals():
    codes = {signal.code for signal in detect_signals("This is a stupid shopping trip")}
    assert "otp" not in codes
    assert "payment" not in codes


@pytest.mark.unit
def test_won_inside_wonderful_is_not_a_prize_signal():
    codes = {signal.code for signal in detect_signals("I had a wonderful time yesterday")}
    assert "prize" not in codes


@pytest.mark.unit
def test_ordinary_use_of_won_is_not_a_prize_signal():
    codes = {signal.code for signal in detect_signals("I won the inter-college match yesterday")}
    assert "prize" not in codes


@pytest.mark.unit
def test_ordinary_use_of_blocked_is_not_urgency():
    codes = {signal.code for signal in detect_signals("The road is blocked near the market")}
    assert "urgency" not in codes


@pytest.mark.unit
def test_blocked_account_is_urgency():
    codes = {signal.code for signal in detect_signals("Your account will be blocked today")}
    assert "urgency" in codes


@pytest.mark.unit
def test_won_with_money_amount_is_a_prize_signal():
    codes = {signal.code for signal in detect_signals("You won Rs 25,00,000")}
    assert "prize" in codes


@pytest.mark.unit
def test_otp_mention_is_not_labelled_as_a_request():
    signals = [
        signal for signal in detect_signals(
            "Your OTP is 482913. Do not share it with anyone."
        )
        if signal.code == "otp"
    ]
    assert len(signals) == 1
    assert "Mentions" in signals[0].label
    assert "Asks" not in signals[0].label


@pytest.mark.unit
def test_otp_request_is_labelled_as_a_request():
    signals = [
        signal for signal in detect_signals("Share your OTP with our agent now")
        if signal.code == "otp"
    ]
    assert signals
    assert "Asks" in signals[0].label


@pytest.mark.unit
def test_signal_details_are_human_readable():
    for signal in detect_signals("http://x.example"):
        assert signal.label and signal.label[0].isupper()
        assert signal.detail.endswith(".")


@pytest.mark.unit
def test_positive_terms_are_capped_at_k(tiny_pipeline):
    positive, negative = top_contributions(tiny_pipeline, "win free prize claim now meet station", k=2)
    assert len(positive) <= 2 and len(negative) <= 2
