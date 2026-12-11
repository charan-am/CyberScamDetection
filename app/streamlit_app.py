"""Streamlit interface for the AI-Based Cyber Scam Detection and Awareness System.

Run with:  python -m streamlit run app\\streamlit_app.py

Design rules enforced here:
* the app never trains a model; it only loads the checksummed artifact;
* the 0-10 gauge is a linear rescaling of raw model output for display only,
  never a probability or a risk band;
* model explanation, rule-based indicators and awareness guidance are three
  visually separate layers and are never merged into one claim;
* Latin-script text is routed to the English classifier; Kannada, other
  non-Latin scripts and materially mixed-script text are never sent through it,
  because that model was not trained on them;
* script routing cannot prove that a message is English;
* submitted messages are held in memory for the session and never written to
  disk by this code.

The visual layer lives in ``app/ui``: theme/CSS, SVG art, reusable components,
navigation and one module per page.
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
from ui.pages import about, awareness_page, detection, home, mobile, performance

RENDERERS = {
    "Home": home.render,
    "Message Detection": detection.render,
    "Cyber Awareness": awareness_page.render,
    "Mobile Protection": mobile.render,
    "Model Performance": performance.render,
    "About": about.render,
}


def main() -> None:
    st.set_page_config(
        page_title="CyberScamDetection — Think Before You Click",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    theme.inject()
    st.markdown(components.brandbar(__version__), unsafe_allow_html=True)
    selected = render_nav()
    RENDERERS.get(selected, home.render)(goto)
    st.markdown(components.footer(__version__), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
