"""Protection · browser extension: install, use and data boundaries."""

from __future__ import annotations

import streamlit as st

from .. import components as c


def render(go) -> None:
    st.markdown(
        c.section_header(
            "Browser extension · Manifest V3",
            "Analyze the text you select, nothing else",
            "A user-triggered context-menu check for a suspicious sentence, SMS or "
            "web address. There is no page reading, no background monitoring and no "
            "automatic blocking.",
        ),
        unsafe_allow_html=True,
    )

    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown(
            c.callout(
                "What it does",
                "Right-click selected text and choose “Analyze with CyberGuardian”. "
                "The popup also accepts pasted text or the current page address. "
                "Checks run locally with the bundled rule engine.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            c.callout(
                "What it cannot see",
                "It cannot read your inbox, chat history, form fields, cookies, "
                "passwords or other tabs. A selection is used only for the one "
                "analysis you trigger.",
                "warn",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Permissions",
            "Two narrow permissions, explained",
            "",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("activeTab", "Lets the popup read the current page address after you click the toolbar icon."),
                ("contextMenus", "Adds the right-click item that passes the selected text."),
                ("Optional host access", "Granted per HTTPS endpoint only when you use hosted analysis; refused by default and never all_urls."),
                ("Storage", "None. No history, no settings sync and no analytics."),
                ("Network", "Local by default. A hosted endpoint is optional, must be explicit HTTPS and is shown before sending."),
            ]
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.section_header(
            "Install",
            "Load the unpacked extension in Chrome or Edge",
            "A store listing is not published. Installation from this repository is the verified path.",
        ),
        unsafe_allow_html=True,
    )
    st.code(
        "1. Open chrome://extensions (or edge://extensions)\n"
        "2. Turn on Developer mode\n"
        "3. Choose “Load unpacked”\n"
        "4. Select the browser-extension folder in this repository",
        language=None,
    )

    st.markdown(
        c.section_header(
            "Use",
            "Three explicit actions",
            "",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
- **Selected text:** highlight a message or sentence, right-click, and choose
  *Analyze with CyberGuardian*.
- **Popup text:** click the toolbar icon and paste a message into the box.
- **Current address:** click the toolbar icon and check the page address that is
  shown. The address is never fetched.
"""
    )

    st.markdown(
        c.callout(
            "Hosted analysis is opt-in",
            "The extension is fully local by default. If you open the hosted panel, "
            "you must enter a public HTTPS endpoint, review the exact JSON body, and "
            "tick a consent box. The browser then asks for access to that one origin. "
            "HTTP, loopback, private hosts and addresses with embedded credentials are "
            "refused. No selection is transmitted silently.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "The extension is an educational helper. It does not prove that a page is "
        "safe and does not replace browser security updates or official reporting."
    )
