"""Release package integrity tests for the website Download Centre."""
from __future__ import annotations

import hashlib
import json
import pytest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "web" / "public" / "downloads"
if not (DOWNLOADS / "release.json").exists():
    pytest.skip("Distribution checks require tools/package_extension.py after the Android build", allow_module_level=True)
RELEASE = json.loads((DOWNLOADS / "release.json").read_text("utf8"))

EXPECTED_FILES = {
    "manifest.json",
    "background.js",
    "analyzer.mjs",
    "hosted.mjs",
    "popup.html",
    "welcome.html",
    "popup.js",
    "popup.css",
    "sidepanel.html",
    "assistant.html",
    "assistant.js",
    "assistant.css",
    "assistant-kb.mjs",
    "content/link-guard.js",
    "icons/icon16.png",
    "icons/icon32.png",
    "icons/icon48.png",
    "icons/icon128.png",
}


def test_release_metadata_matches_artifacts():
    assert RELEASE["version"] == "4.1.0"
    assert RELEASE["artifacts"]["android"]["version"] == "4.0.0"
    assert "developer preview" in RELEASE["releaseLabel"].lower()
    for key in ("chrome", "edge", "firefox", "brave", "android"):
        entry = RELEASE["artifacts"][key]
        path = DOWNLOADS / entry["file"]
        assert path.exists(), entry["file"]
        data = path.read_bytes()
        assert len(data) == entry["bytes"]
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
    checksums = (DOWNLOADS / "SHA256SUMS.txt").read_text("utf8")
    assert RELEASE["artifacts"]["chrome"]["sha256"] in checksums
    assert RELEASE["artifacts"]["firefox"]["sha256"] in checksums
    assert RELEASE["artifacts"]["android"]["sha256"] in checksums


def test_chromium_zips_are_complete_install_only_packages():
    chrome_sha = RELEASE["artifacts"]["chrome"]["sha256"]
    assert RELEASE["artifacts"]["edge"]["sha256"] == chrome_sha
    assert RELEASE["artifacts"]["brave"]["sha256"] == chrome_sha
    for filename in (
        "cyberguardian-chrome.zip",
        "cyberguardian-edge.zip",
        "cyberguardian-brave.zip",
    ):
        with ZipFile(DOWNLOADS / filename) as archive:
            assert archive.testzip() is None
            assert set(archive.namelist()) == EXPECTED_FILES
            manifest = json.loads(archive.read("manifest.json"))
        assert manifest["manifest_version"] == 3
        assert manifest["version"] == "4.1.0"
        assert manifest["background"]["service_worker"] == "background.js"
        assert "side_panel" in manifest
        assert "sidePanel" in manifest["permissions"]
        assert manifest["optional_host_permissions"] == [
            "https://*/*",
            "http://*/*",
        ]
        assert "content_scripts" not in manifest
        for name in archive.namelist():
            assert not any(
                part in name for part in ("tests/", ".env", ".git", "node_modules")
            ), name


def test_firefox_zip_uses_firefox_manifest():
    with ZipFile(DOWNLOADS / "cyberguardian-firefox.zip") as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == EXPECTED_FILES
        manifest = json.loads(archive.read("manifest.json"))
    assert manifest["manifest_version"] == 3
    assert manifest["version"] == "4.1.0"
    assert manifest["background"]["scripts"] == ["background.js"]
    assert manifest["background"]["type"] == "module"
    assert "service_worker" not in manifest["background"]
    assert "side_panel" not in manifest
    assert "sidePanel" not in manifest["permissions"]
    assert manifest["browser_specific_settings"]["gecko"]["id"]
    assert manifest["browser_specific_settings"]["gecko"]["strict_min_version"] == "142.0"


def test_android_apk_artifact_is_a_real_package():
    entry = RELEASE["artifacts"]["android"]
    path = DOWNLOADS / entry["file"]
    assert path.suffix == ".apk"
    assert path.stat().st_size > 100_000
    with ZipFile(path) as archive:
        names = set(archive.namelist())
        assert "AndroidManifest.xml" in names
        assert any(name.endswith(".dex") for name in names)
