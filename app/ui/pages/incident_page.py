"""Incident Response Centre page."""

from __future__ import annotations

import streamlit as st

from scamdetector import incident

from .. import components as c, v3components as v3


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "AI CyberGuardian · Incident Response",
            "I think I have been scammed",
            "Get a calm, locally generated checklist. Only structured choices are "
            "collected: no account number, OTP, image or free-text statement is "
            "requested or stored.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.callout(
            "If someone is in immediate danger",
            "Call 112 for emergency police help. For money already lost to cyber "
            "fraud, call 1930 and inform your bank. Do not pay anyone who promises "
            "to recover your money for a fee.",
            "danger",
        ),
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.25, 1], gap="large")
    with left:
        with st.container(key="incident-card"):
            st.markdown(
                '<div class="cs-card-title">Tell us what happened</div>'
                '<div class="cs-card-sub">Choose the closest category. The checklist '
                "is generated locally from these choices.</div>",
                unsafe_allow_html=True,
            )
            incident_type = st.selectbox(
                "Incident type",
                list(incident.INCIDENT_TYPES),
                format_func=lambda value: incident.INCIDENT_TYPES[value],
                key="incident_type",
            )
            money_lost = st.checkbox(
                "Money has already left my account or card",
                key="incident_money_lost",
            )
            generate = st.button(
                "Build my checklist",
                type="primary",
                key="incident-generate",
                width="stretch",
            )
            if generate:
                plan = incident.build_plan(incident_type, money_lost=money_lost)
                st.session_state.incident_plan = plan
                st.session_state.incident_checklist = incident.checklist_text(plan)

            st.caption(
                "This page does not submit a complaint. It prepares an action list "
                "and points to the official channels where you file one."
            )

    with right:
        st.markdown(
            c.callout(
                "Official first contacts",
                "Cyber Crime Portal: cybercrime.gov.in · Helpline: 1930 · "
                "Emergency: 112",
                "warn",
            ),
            unsafe_allow_html=True,
        )
        st.link_button("Open cybercrime.gov.in", "https://cybercrime.gov.in/", width="stretch")
        st.link_button("Call 1930", "tel:1930", width="stretch")
        st.link_button("RBI Sachet", "https://sachet.rbi.org.in/", width="stretch")
        st.caption(
            "Official reporting is free. No recovery outcome is guaranteed. "
            "Beware anyone demanding an upfront fee to recover money."
        )

    plan = st.session_state.get("incident_plan")
    checklist = st.session_state.get("incident_checklist")
    if plan is not None and checklist:
        st.markdown("<div class='cs-mt'></div>", unsafe_allow_html=True)
        st.markdown(v3.incident_panel(plan, checklist), unsafe_allow_html=True)
        st.download_button(
            "Download checklist (.txt)",
            data=checklist.encode("utf-8"),
            file_name="cyberguardian-incident-checklist.txt",
            mime="text/plain",
            key="incident-download",
            width="stretch",
        )
        st.caption(
            "The downloaded file contains only the generated steps and official "
            "resources. It contains no account number, OTP, image or free text."
        )
    else:
        st.markdown(
            c.callout(
                "What you will get",
                "A prioritised action list, official resources and a sanitised "
                "checklist you can save. The plan never promises recovery and never "
                "asks for credentials.",
                "",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "After the first hour",
            "Preserve evidence and protect the accounts",
            "These steps are generic and do not replace advice from your bank or the investigating agency.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
- Keep unaltered screenshots, transaction references, phone numbers, UPI IDs, URLs and a simple timeline.
- Change passwords from a trusted device, enable two-factor authentication and revoke unknown sessions.
- Review bank and UPI statements for further unauthorised debits.
- Do not confront the fraudster or share the investigation publicly; it can compromise evidence and safety.
- Treat paid "recovery" offers as a second fraud.
"""
    )
    st.caption(
        "Incident Response Centre · locally generated guidance · not legal advice "
        "or a recovery service."
    )
