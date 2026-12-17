"""Curated cyber-safety advisories with explicit provenance and freshness.

This is **not** a live threat feed. Each entry is evergreen guidance tied to a
named official source. ``last_checked`` records when this project last requested
the source URL; it does not mean the source published a new threat on that date.
Entries whose source could not be reached are reported as ``unavailable`` rather
than given invented content.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

__all__ = [
    "Advisory",
    "ADVISORIES",
    "SNAPSHOT_DATE",
    "STALE_AFTER_DAYS",
    "advisories",
    "advisory_status",
]

SNAPSHOT_DATE = "2026-12-11"
STALE_AFTER_DAYS = 120
_TODAY = date(2026, 12, 11)


@dataclass(frozen=True)
class Advisory:
    id: str
    title: str
    topic: str
    summary: str
    actions: tuple[str, ...]
    source_name: str
    source_url: str
    last_checked: str
    check_status: str  # reachable | unavailable | not_live
    note: str
    published: str | None = None


ADVISORIES: tuple[Advisory, ...] = (
    Advisory(
        "upi-collect",
        "UPI collect requests: approving is paying",
        "payments",
        "A collect request asks you to authorise a debit. A QR code or payee name is not proof of legitimacy. Receiving money never requires approval, a PIN or a QR scan.",
        (
            "Decline collect requests you did not create.",
            "Check the payee in your own UPI app before paying.",
            "Call 1930 immediately if money has left your account.",
        ),
        "NPCI — UPI safety",
        "https://www.npci.org.in/what-we-do/upi/upi-safety",
        SNAPSHOT_DATE,
        "reachable",
        "Evergreen guidance page; this entry is not a live fraud alert.",
    ),
    Advisory(
        "otp-never-share",
        "No genuine support agent needs your OTP",
        "accounts",
        "An OTP proves control of your phone. Sharing it can authorise a payment or account change. Banks, couriers and government offices do not ask for it.",
        (
            "Never read an OTP to a caller.",
            "Hang up and use the number on your card or official app.",
            "If you shared one, change passwords and call 1930 when money moved.",
        ),
        "National Cyber Crime Reporting Portal",
        "https://cybercrime.gov.in/",
        SNAPSHOT_DATE,
        "reachable",
        "Official Government of India portal; content is loaded client-side.",
    ),
    Advisory(
        "digital-arrest",
        "There is no 'digital arrest' over a video call",
        "impersonation",
        "Fraudsters impersonate police, CBI or customs, claim a parcel or Aadhaar is linked to a crime, and demand secrecy and money. Real agencies do not operate this way.",
        (
            "Disconnect the call.",
            "Do not pay or share identity documents.",
            "Verify through the named agency's official website or a local police station, then report.",
        ),
        "National Cyber Crime Reporting Portal",
        "https://cybercrime.gov.in/",
        SNAPSHOT_DATE,
        "reachable",
        "Evergreen public-awareness guidance; no live case data is claimed.",
    ),
    Advisory(
        "phishing-domains",
        "Read the registered domain, not the padlock",
        "phishing",
        "Attackers put brand names in subdomains or lookalike domains. HTTPS encrypts the connection but does not establish ownership.",
        (
            "Open the official app or type the known address yourself.",
            "Read the label immediately before the public suffix.",
            "Never enter credentials after following a link in a message.",
        ),
        "CERT-In",
        "https://www.cert-in.org.in/",
        SNAPSHOT_DATE,
        "reachable",
        "National CERT portal; guidance entry, not a live incident report.",
    ),
    Advisory(
        "job-fee",
        "Legitimate jobs do not charge a joining fee",
        "jobs",
        "Advance-fee job and task schemes ask for registration, training or deposit payments. Small early payouts are used to build trust before a larger demand.",
        (
            "Do not pay to work.",
            "Verify the employer on its official careers page.",
            "Stop if a task asks you to deposit money to unlock a payout.",
        ),
        "National Cyber Crime Reporting Portal",
        "https://cybercrime.gov.in/",
        SNAPSHOT_DATE,
        "reachable",
        "Evergreen guidance; specific schemes change constantly.",
    ),
    Advisory(
        "investment-guarantee",
        "Guaranteed high returns are a warning sign",
        "investment",
        "Fake trading apps and messaging groups can display invented profits and block withdrawals. Registration and risk disclosures can be checked with the regulator.",
        (
            "Do not invest through an unsolicited link.",
            "Verify registration with SEBI or the relevant regulator.",
            "Treat any demand for a 'release tax' before withdrawal as fraud.",
        ),
        "SEBI investor education",
        "https://investor.sebi.gov.in/",
        SNAPSHOT_DATE,
        "not_live",
        "Pointer to the regulator's investor-education site; no live market data is reproduced.",
    ),
    Advisory(
        "recovery-scam",
        "Beware paid 'recovery agents' after a fraud",
        "reporting",
        "A second fraud often targets victims who are desperate to recover money. Official reporting is free and does not guarantee an outcome.",
        (
            "Never pay an upfront fee for a guaranteed recovery.",
            "Use 1930 and cybercrime.gov.in.",
            "Keep the acknowledgement number and transaction references.",
        ),
        "National Cyber Crime Reporting Portal",
        "https://cybercrime.gov.in/",
        SNAPSHOT_DATE,
        "reachable",
        "Evergreen caution; not a statement about any named individual or company.",
    ),
    Advisory(
        "rbi-sachet",
        "Check an investment entity before depositing",
        "investment",
        "RBI Sachet publishes alerts and lists about unauthorised deposit-taking and unauthorised forex platforms. The project could not retrieve a rendered page in this environment.",
        (
            "Search the entity on the official Sachet portal.",
            "Do not rely on screenshots or certificates sent by the seller.",
            "Report suspected unauthorised schemes to the regulator and 1930.",
        ),
        "RBI Sachet",
        "https://sachet.rbi.org.in/",
        SNAPSHOT_DATE,
        "unavailable",
        "The source URL did not return content to this environment; no specific alert is displayed.",
    ),
)


def advisories() -> tuple[Advisory, ...]:
    return ADVISORIES


def advisory_status(advisory: Advisory, today: date | None = None) -> str:
    """Return current | aging | stale | unavailable, without inventing freshness."""
    if advisory.check_status == "unavailable":
        return "unavailable"
    current = today or _TODAY
    try:
        checked = date.fromisoformat(advisory.last_checked)
    except ValueError:
        return "unknown"
    age = (current - checked).days
    if age > STALE_AFTER_DAYS * 2:
        return "stale"
    if age > STALE_AFTER_DAYS:
        return "aging"
    return "current"
