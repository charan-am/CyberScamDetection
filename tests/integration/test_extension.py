"""Guards on the MV3 browser extension and its local-first V3.2 design.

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
    assert manifest["version"] == "3.3.0"
    assert manifest["permissions"] == ["activeTab", "contextMenus", "storage"]
    assert "host_permissions" not in manifest
    # Optional, ungranted by default: requested per endpoint only after a click.
    assert manifest["optional_host_permissions"] == ["https://*/*"]
    assert "content_scripts" not in manifest
    assert "web_accessible_resources" not in manifest
    assert manifest["background"]["service_worker"] == "background.js"
    assert (EXT / "background.js").is_file()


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
def test_context_menu_is_selection_only_and_never_reads_pages():
    background = (EXT / "background.js").read_text(encoding="utf-8")
    assert "Check selection with CG Shield" in background
    assert 'contexts: ["selection"]' in background
    assert "selectionText" in background
    assert "chrome.contextMenus.create" in background
    assert "chrome.windows.create" in background
    for forbidden in (
        "chrome.tabs",
        "chrome.scripting",
        "chrome.cookies",
        "chrome.history",
        "executeScript",
        "insertCSS",
        "fetch(",
        "XMLHttpRequest",
    ):
        assert forbidden not in background, forbidden
    # Storage is used only for the on/paused/off state, never for message text.
    assert "STATE_DEFAULTS" in background
    assert "selectedText" not in background


@pytest.mark.integration
def test_local_rule_surface_has_no_network_or_injection():
    sources = [EXT / "popup.js", EXT / "analyzer.mjs", EXT / "background.js"]
    forbidden = (
        "XMLHttpRequest",
        "WebSocket",
        "chrome.scripting",
        "executeScript",
        "insertCSS",
        "chrome.cookies",
        "chrome.history",
        "http://",
        "eval(",
        "new Function",
    )
    for path in sources:
        text = path.read_text(encoding="utf-8")
        for token in forbidden:
            assert token not in text, f"{token!r} found in {path.name}"
    # Storage keeps only the on/paused/off state, never message text. The popup
    # state write is always ``set(state)`` and the worker only reads it.
    import re as _re

    popup_text = (EXT / "popup.js").read_text(encoding="utf-8")
    writes = _re.findall(r"chrome\.storage\.local\.set\(([^)]*)\)", popup_text)
    assert writes == ["state"], writes
    background_text = (EXT / "background.js").read_text(encoding="utf-8")
    assert "chrome.storage.local.set(" not in background_text
    # Only the explicit hosted helper may contain fetch, and only over HTTPS.
    assert "fetch(" not in (EXT / "popup.js").read_text(encoding="utf-8")
    hosted = (EXT / "hosted.mjs").read_text(encoding="utf-8")
    assert "fetchImpl(" in hosted
    for token in ("rejectUnauthorized", "NODE_TLS_REJECT_UNAUTHORIZED", "insecure"):
        assert token not in hosted, token


@pytest.mark.integration
def test_hosted_mode_requires_review_and_consent():
    html = (EXT / "popup.html").read_text(encoding="utf-8")
    js = (EXT / "popup.js").read_text(encoding="utf-8")
    assert "CG Shield" in html
    assert "Check selection with CG Shield" in (
        (EXT / "background.js").read_text(encoding="utf-8")
    )
    assert "Trusted HTTPS endpoint" in html
    assert "I have reviewed the text above and agree to send it" in html
    assert "Exact request body" in html
    assert "hosted-consent" in js
    assert "validateHostedEndpoint" in js
    assert "requestHostPermission" in js
    assert "showHostedResult" in js


@pytest.mark.integration
def test_popup_renders_results_without_innerhtml():
    text = (EXT / "popup.js").read_text(encoding="utf-8")
    assert "innerHTML" not in text
    assert "textContent" in text
    assert "history.replaceState" in text  # the selection fragment is cleared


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
