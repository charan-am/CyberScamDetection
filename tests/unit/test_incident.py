"""Unit tests for the locally generated incident checklist."""

from __future__ import annotations

import pytest

from scamdetector import incident


@pytest.mark.unit
def test_every_incident_type_builds_a_plan():
    for incident_type in incident.INCIDENT_TYPES:
        plan = incident.build_plan(incident_type)
        assert plan.incident_type == incident_type
        assert plan.steps
        assert plan.resources
        assert plan.disclaimer


@pytest.mark.unit
def test_unknown_type_is_rejected():
    with pytest.raises(ValueError):
        incident.build_plan("not_a_real_type")


@pytest.mark.unit
def test_non_bool_money_flag_is_rejected():
    with pytest.raises(ValueError):
        incident.build_plan("upi_fraud", money_lost="yes")


@pytest.mark.unit
def test_money_lost_is_immediate_and_mentions_1930():
    plan = incident.build_plan("upi_fraud", money_lost=True)
    assert plan.urgency == "immediate"
    assert plan.immediate is True
    assert "1930" in plan.steps[0]
    assert "freeze" in plan.steps[0].lower()


@pytest.mark.unit
def test_no_money_lost_is_not_immediate_for_a_generic_case():
    plan = incident.build_plan("other")
    assert plan.urgency == "prompt"
    assert plan.immediate is False


@pytest.mark.unit
def test_otp_shared_without_money_is_high_priority():
    assert incident.build_plan("otp_shared").urgency == "high"


@pytest.mark.unit
def test_all_plans_mention_official_resources():
    plan = incident.build_plan("phishing")
    urls = {resource.url for resource in plan.resources}
    assert "https://cybercrime.gov.in/" in urls
    assert any(resource.phone == "1930" for resource in plan.resources)


@pytest.mark.unit
def test_investment_plan_adds_the_regulator_resource():
    plan = incident.build_plan("investment")
    assert any("SEBI" in resource.name for resource in plan.resources)


@pytest.mark.unit
def test_checklist_text_is_sanitised_and_contains_no_personal_fields():
    plan = incident.build_plan("upi_fraud", money_lost=True)
    text = incident.checklist_text(plan)
    assert "1930" in text
    assert "cybercrime.gov.in" in text
    assert "OTP" in text
    # The generated file must not invite or contain personal identifiers.
    assert "account number" not in text.lower() or "no account number" in text.lower()
    assert len(text) <= 8000


@pytest.mark.unit
def test_checklist_strips_control_characters():
    plan = incident.build_plan("other")
    text = incident.checklist_text(plan)
    assert "\x00" not in text
    assert "\x07" not in text


@pytest.mark.unit
def test_disclaimer_makes_no_recovery_guarantee():
    plan = incident.build_plan("upi_fraud", money_lost=True)
    lowered = plan.disclaimer.lower()
    assert "not" in lowered
    assert "guarantee" in lowered
    assert "free" in lowered
