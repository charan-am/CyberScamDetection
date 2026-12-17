"""Incident Response Centre: a locally generated, sanitised action plan.

The module accepts only structured choices. It deliberately does not collect
free-form victim statements, OTPs, account numbers or images. Nothing is stored
or sent; the caller may display or download the generated text.

No recovery is guaranteed. Official reporting is free, and anyone demanding an
upfront fee to recover money should be treated as a second fraud.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone

__all__ = [
    "Resource",
    "IncidentPlan",
    "INCIDENT_TYPES",
    "RESOURCES",
    "build_plan",
    "checklist_text",
]

INCIDENT_TYPES = {
    "upi_fraud": "Money taken by UPI, QR or collect request",
    "otp_shared": "I shared an OTP, PIN or password",
    "phishing": "I entered details on a suspicious link",
    "fake_job": "Fake job, task or registration-fee scheme",
    "investment": "Fake investment or trading platform",
    "account_hacked": "My account or phone was taken over",
    "sextortion": "Threat to share private images or chats",
    "other": "Another cyber-fraud incident",
}

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


@dataclass(frozen=True)
class Resource:
    name: str
    url: str
    phone: str | None
    note: str


RESOURCES: tuple[Resource, ...] = (
    Resource(
        "National Cyber Crime Reporting Portal",
        "https://cybercrime.gov.in/",
        None,
        "Official Government of India complaint portal. Keep the acknowledgement number.",
    ),
    Resource(
        "National cyber-fraud helpline",
        "tel:1930",
        "1930",
        "Call immediately if money has left your account. Free official helpline.",
    ),
    Resource(
        "RBI Sachet",
        "https://sachet.rbi.org.in/",
        None,
        "Check or report unauthorised deposit-taking and investment entities.",
    ),
    Resource(
        "CERT-In",
        "https://www.cert-in.org.in/",
        None,
        "National computer emergency response team; guidance and incident reporting.",
    ),
    Resource(
        "NPCI",
        "https://www.npci.org.in/",
        None,
        "UPI operator information and payment-safety guidance.",
    ),
    Resource(
        "SEBI investor education",
        "https://investor.sebi.gov.in/",
        None,
        "Verify registered intermediaries and read investor warnings.",
    ),
    Resource(
        "Your bank's official fraud desk",
        "https://www.rbi.org.in/",
        None,
        "Use the number printed on your card or the official banking app, not a number from the message.",
    ),
)

_BASE_STEPS = (
    "Stop all contact with the sender or caller. Do not pay any further fee.",
    "Do not delete the evidence: save screenshots, transaction references, phone numbers, UPI IDs or URLs and the timeline.",
    "Do not share an OTP, PIN, CVV, password or screen access with anyone, including a 'recovery agent'.",
)

_BY_TYPE = {
    "upi_fraud": (
        "Call your bank immediately and ask it to freeze the account or card and dispute the transaction.",
        "Call 1930 and file a complaint at cybercrime.gov.in; report the UPI ID, amount and transaction reference.",
        "Check whether a collect request is still pending in your UPI app and decline anything you did not create.",
    ),
    "otp_shared": (
        "Change the password for the affected account from a different, trusted device.",
        "Enable two-factor authentication and revoke unknown logged-in sessions.",
        "Call your bank and 1930 if any money moved; do not wait to see whether the attacker acts.",
    ),
    "phishing": (
        "Change the password for any account whose details you entered, and reuse-check other accounts.",
        "Enable two-factor authentication and review recent login sessions and app permissions.",
        "Report the URL to the organisation it imitates and to cybercrime.gov.in; do not open it again.",
    ),
    "fake_job": (
        "Stop sending money to the recruiter or task platform and save the payment records.",
        "Report the phone number, Telegram/WhatsApp profile and bank/UPI details used.",
        "Verify any company through its official careers page; do not trust documents sent by the recruiter.",
    ),
    "investment": (
        "Stop all deposits. Do not pay a 'tax', 'release fee' or 'verification charge' to withdraw.",
        "Preserve the platform name, app source, group links and transaction records.",
        "Check registration with SEBI or the relevant regulator and report at cybercrime.gov.in.",
    ),
    "account_hacked": (
        "Recover the account through the provider's official recovery flow from a trusted device.",
        "Change passwords, enable two-factor authentication and revoke unknown sessions.",
        "Contact your mobile operator if you suspect a SIM swap, and call 1930 if money moved.",
    ),
    "sextortion": (
        "Do not pay and do not send more images or information.",
        "Preserve the profile URL, messages and payment demands without forwarding private material.",
        "Report the account to the platform and complain at cybercrime.gov.in or call 1930.",
    ),
    "other": (
        "Contact your bank if any payment credential or money may be involved.",
        "Call 1930 and file a complaint at cybercrime.gov.in with the identifiers you preserved.",
        "Change affected passwords and enable two-factor authentication.",
    ),
}


@dataclass(frozen=True)
class IncidentPlan:
    incident_type: str
    title: str
    urgency: str
    money_lost: bool
    steps: tuple[str, ...]
    resources: tuple[Resource, ...]
    generated_at: str
    disclaimer: str

    @property
    def immediate(self) -> bool:
        return self.urgency == "immediate"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def build_plan(incident_type: object, *, money_lost: bool = False) -> IncidentPlan:
    """Build a structured plan for one incident type. No free text is accepted."""
    if not isinstance(incident_type, str) or incident_type not in INCIDENT_TYPES:
        raise ValueError("Choose one of the listed incident types.")
    if not isinstance(money_lost, bool):
        raise ValueError("money_lost must be true or false.")

    steps: list[str] = list(_BASE_STEPS)
    steps.extend(_BY_TYPE[incident_type])
    if money_lost:
        steps.insert(
            0,
            "Call 1930 now and ask your bank to freeze the affected account or card. "
            "Early reporting gives the best chance of a freeze, but recovery is never guaranteed.",
        )
        urgency = "immediate"
    elif incident_type in {"otp_shared", "account_hacked", "sextortion"}:
        urgency = "high"
    else:
        urgency = "prompt"

    resources = list(RESOURCES[:4])
    if incident_type == "investment":
        resources.append(RESOURCES[5])
    if incident_type in {"upi_fraud", "otp_shared"}:
        resources.append(RESOURCES[4])

    return IncidentPlan(
        incident_type=incident_type,
        title=INCIDENT_TYPES[incident_type],
        urgency=urgency,
        money_lost=money_lost,
        steps=tuple(steps),
        resources=tuple(resources),
        generated_at=_now(),
        disclaimer=(
            "This is locally generated safety guidance, not legal advice or a "
            "recovery service. No outcome is guaranteed. Official reporting is "
            "free; never pay someone who promises to recover your money."
        ),
    )


def checklist_text(plan: IncidentPlan) -> str:
    """Return a plain-text checklist with no personal data added."""
    lines = [
        "CyberScamDetection — Incident Response Checklist",
        f"Generated: {plan.generated_at}",
        f"Incident: {plan.title}",
        f"Priority: {plan.urgency.upper()}",
        "",
        "Actions",
    ]
    lines.extend(f"{index}. {step}" for index, step in enumerate(plan.steps, start=1))
    lines.extend(["", "Official resources"])
    for resource in plan.resources:
        phone = f" | phone {resource.phone}" if resource.phone else ""
        lines.append(f"- {resource.name}: {resource.url}{phone}")
    lines.extend(
        [
            "",
            "Disclaimer",
            plan.disclaimer,
            "",
            "This checklist contains only the choices you made. No account number, "
            "OTP, image or free-text statement is included.",
        ]
    )
    text = "\n".join(lines)
    return _CONTROL_RE.sub("", text)[:8000]
