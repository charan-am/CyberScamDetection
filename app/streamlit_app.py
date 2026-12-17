"""Streamlit entry point for CyberScamDetection V3.2 - CG Smart Shield.

Run with:  python -m streamlit run app\\streamlit_app.py

Design rules enforced here:
* the app never trains a model; it only loads the checksummed artifact;
* the SMS model is applied only to SMS text, never presented as a universal
  fraud probability;
* model explanation, deterministic indicators, URL structure, OCR/QR output and
  awareness guidance are separate layers;
* URLs are never fetched and external reputation needs explicit consent;
* submitted text, images and web addresses are held in memory for the session
  and are never written to disk by this code.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow `streamlit run app/streamlit_app.py` from a checkout without installing.
# Streamlit Community Cloud executes this file from the repository root as the
# app's main file, so both the UI package directory and the domain package need
# an explicit path entry.
APP_DIR = Path(__file__).resolve().parent
SRC = APP_DIR.parent / "src"
for entry in (APP_DIR, SRC):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

import streamlit as st

from scamdetector import __version__

from ui import components, theme
from ui.navigation import goto, render_nav
from ui.pages import home, protection_page, resources, scan_centre

RENDERERS = {
    "Home": home.render,
    "Scan": scan_centre.render,
    "Protection": protection_page.render,
    "Resources": resources.render,
}

_FAVICON = APP_DIR / "assets" / "favicon.png"


def main() -> None:
    st.set_page_config(
        page_title="CG Smart Shield - CyberScamDetection V3.2",
        page_icon=str(_FAVICON) if _FAVICON.exists() else "🛡️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    theme.inject()
    theme.inject_accessibility(
        large_type=bool(st.session_state.get("access_large_type", False)),
        high_contrast=bool(st.session_state.get("access_high_contrast", False)),
    )
    st.markdown(components.brandbar(__version__), unsafe_allow_html=True)
    selected = render_nav()
    RENDERERS.get(selected, home.render)(goto)
    st.markdown(components.footer(__version__), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
