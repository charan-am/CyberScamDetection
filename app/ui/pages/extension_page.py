"""Protection · CG Shield browser extension: install, use and data boundaries."""

from __future__ import annotations

import streamlit as st

from .. import components as c


def render(go) -> None:
    st.markdown(
        c.section_header(
            "CG Shield · Manifest V3",
            "Check the text you select, nothing else",
            "A user-triggered context-menu check for a message, a sentence or the "
            "current page address. There is no page reading, no background "
            "monitoring, no automatic blocking and no automatic link opening.",
        ),
        unsafe_allow_html=True,
    )

    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown(
            c.callout(
                "What it does",
                "Select text on WhatsApp Web, Gmail, Telegram Web, Google Messages "
                "Web or an ordinary page, then choose Check selection with CG Shield. "
                "The popup also accepts pasted text and can inspect the current page "
                "address after you press its button.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            c.callout(
                "What it cannot see",
                "It cannot read your inbox, chat history, form fields, cookies, "
                "passwords or other tabs. It does not bypass WhatsApp or any site's "
                "protections, and a selection is used only for the one check you "
                "trigger.",
                "warn",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Controls",
            "Turn it on, pause it or switch it off",
            "The popup shows the current state. Pause removes the selection menu; "
            "turn off stops all checks until you switch it back on.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        """
- **On:** the selection menu is available and manual checks work.
- **Paused:** no selection menu is added and automatic entry points stay quiet.
  You can still open the popup yourself and resume.
- **Off:** the popup explains that protection is off and refuses to check anything.
"""
    )

    st.markdown(
        c.section_header(
            "Permissions",
            "Three narrow permissions, explained",
            "",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("activeTab", "Lets the popup read the current page address only after you click the toolbar icon."),
                ("contextMenus", "Adds the right-click item that passes the selected text."),
                ("storage", "Remembers only the on/paused/off state. No message text, history or settings sync."),
                ("Optional host access", "Granted per HTTPS endpoint only when you use hosted analysis; never all_urls."),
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
        "3. Choose Load unpacked\n"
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
  *Check selection with CG Shield*.
- **Popup text:** click the toolbar icon and paste a message into the box.
- **Current address:** click the toolbar icon and check the page address that is
  shown. The address is never fetched.
"""
    )

    st.markdown(
        c.callout(
            "Hosted analysis is opt-in",
            "The extension is fully local by default and works without a paid API. "
            "If you open the hosted panel, you must enter a public HTTPS endpoint, "
            "review the exact JSON body, and tick a consent box. The browser then "
            "asks for access to that one origin. HTTP, loopback, private hosts and "
            "addresses with embedded credentials are refused. No selection is "
            "transmitted silently.",
            "warn",
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "The extension is an educational helper. It does not prove that a page is "
        "safe and does not replace browser security updates or official reporting."
    )
