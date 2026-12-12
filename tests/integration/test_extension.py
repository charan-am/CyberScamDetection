"""Guards on the MV3 browser extension manifest and its local-only design.

Also runs the JavaScript rule-engine tests with Node when Node is available, so
the extension is exercised at runtime rather than only inspected as text.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

EXT = Path(__file__).resolve().parents[2] / "browser-extension"
MANIFEST = EXT / "manifest.json"


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


@pytest.mark.integration
def test_manifest_is_mv3_and_minimal(manifest):
    assert manifest["manifest_version"] == 3
    assert manifest["version"] == "3.0.0"
    assert manifest["permissions"] == ["activeTab"]
    assert "host_permissions" not in manifest
    assert "optional_host_permissions" not in manifest
    assert "content_scripts" not in manifest
    assert "background" not in manifest
    assert "web_accessible_resources" not in manifest


@pytest.mark.integration
def test_popup_and_icons_exist(manifest):
    popup = EXT / manifest["action"]["default_popup"]
    assert popup.is_file()
    for size, rel in manifest["action"]["default_icon"].items():
        icon = EXT / rel
        assert icon.is_file(), rel
        assert icon.stat().st_size > 0
    # A PNG signature, not a placeholder text file.
    assert (EXT / manifest["action"]["default_icon"]["128"]).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.integration
def test_extension_code_has_no_network_or_injection_surface():
    sources = [
        EXT / "popup.js",
        EXT / "analyzer.mjs",
    ]
    forbidden = (
        "fetch(",
        "XMLHttpRequest",
        "WebSocket",
        "chrome.scripting",
        "executeScript",
        "insertCSS",
        "chrome.cookies",
        "chrome.history",
        "chrome.storage",
        "http://",
        "https://api.",
    )
    for path in sources:
        text = path.read_text(encoding="utf-8")
        for token in forbidden:
            assert token not in text, f"{token!r} found in {path.name}"


@pytest.mark.integration
def test_popup_renders_results_without_innerhtml():
    text = (EXT / "popup.js").read_text(encoding="utf-8")
    assert "innerHTML" not in text
    assert "textContent" in text


@pytest.mark.integration
@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_javascript_rule_engine_tests_pass():
    test_files = sorted(
        str(path.relative_to(EXT)) for path in (EXT / "tests").glob("*.test.mjs")
    )
    assert test_files, "no JavaScript test files found"
    # Pass explicit files: Node 22 does not expand a directory argument the way
    # newer releases do, and shell globbing is unavailable with shell=False.
    result = subprocess.run(
        ["node", "--test", *test_files],
        cwd=EXT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "fail 0" in result.stdout
