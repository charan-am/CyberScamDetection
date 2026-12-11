"""Cached access to verified repository data.

Nothing here computes or alters metrics. Performance and integrity values are
read from the same files that the evaluation and artifact-verification scripts
produce.
"""

from __future__ import annotations

import csv
import hashlib
import json

import streamlit as st

from scamdetector import config, evaluate
from scamdetector.predict import load_model

APK_PATH = (
    config.PROJECT_ROOT
    / "android"
    / "build"
    / "outputs"
    / "apk"
    / "debug"
    / "CyberScamDetection-debug.apk"
)


@st.cache_resource(show_spinner=False)
def artifact() -> dict:
    """Load the checksummed model artifact once per process."""
    return load_model()


@st.cache_data(show_spinner=False)
def metrics() -> dict:
    return evaluate.load_metrics()


@st.cache_data(show_spinner=False)
def baseline_rows() -> list[dict[str, str]]:
    with config.BASELINE_CSV.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@st.cache_data(show_spinner=False)
def split_summary() -> dict:
    return json.loads(config.SPLIT_SUMMARY_PATH.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def model_checksum() -> str | None:
    try:
        return config.MODEL_CHECKSUM_PATH.read_text(encoding="utf-8").strip().split()[0]
    except OSError:
        return None


@st.cache_data(show_spinner=False)
def apk_info() -> dict | None:
    """Describe the locally built debug APK, if it exists on this machine."""
    if not APK_PATH.is_file():
        return None
    data = APK_PATH.read_bytes()
    return {
        "path": str(APK_PATH),
        "size": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": data,
    }
