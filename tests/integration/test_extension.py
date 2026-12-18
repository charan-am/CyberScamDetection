"""Guards on the MV3 browser extension and its local-first V3.4 design.

Also runs the JavaScript rule-engine tests with Node when Node is available, so
the extension is exercised at runtime rather than only inspected as text.
"""

from __future__ import annotations

import json
import re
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
def test_manifest_is_mv3_minimal_and_opt_in(manifest):
    assert manifest["manifest_version"] == 3
    assert manifest["version"] == "4.1.0"
    assert manifest["externally_connectable"] == {"matches": ["https://cg-shield.vercel.app/*"]}
    assert manifest["permissions"] == [
        "activeTab",
        "contextMenus",
        "storage",
        "scripting",
        "sidePanel",
    ]
    assert "host_permissions" not in manifest
    # Optional, ungranted at install: requested per origin only after a click.
    assert manifest["optional_host_permissions"] == ["https://*/*", "http://*/*"]
    # No static content scripts and no web accessible resources: page code is
    # injected only into tabs or origins the user explicitly approved.
    assert "content_scripts" not in manifest
    assert "web_accessible_resources" not in manifest
    assert manifest["side_panel"]["default_path"] == "sidepanel.html"
    assert manifest["background"]["service_worker"] == "background.js"
    assert manifest["background"]["type"] == "module"
    assert int(manifest["minimum_chrome_version"]) >= 116
    assert (EXT / "background.js").is_file()
    assert (EXT / "sidepanel.html").is_file()
    assert (EXT / "content" / "link-guard.js").is_file()


@pytest.mark.integration
def test_popup_sidepanel_and_icons_exist(manifest):
    popup = EXT / manifest["action"]["default_popup"]
    assert popup.is_file()
    for size, rel in manifest["action"]["default_icon"].items():
        icon = EXT / rel
        assert icon.is_file(), rel
        assert icon.stat().st_size > 0
    assert (EXT / "icons" / "icon128.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    for name in ("assistant.html", "assistant.js", "assistant.css", "assistant-kb.mjs"):
        assert (EXT / name).is_file(), name


@pytest.mark.integration
def test_context_menus_are_selection_and_link_only_with_no_network():
    background = (EXT / "background.js").read_text(encoding="utf-8")
    assert "Check selection with CG Shield" in background
    assert "Check link address with CG Shield" in background
    assert 'contexts: ["selection"]' in background
    assert 'contexts: ["link"]' in background
    assert "selectionText" in background
    assert "info.linkUrl" in background
    assert "chrome.contextMenus.create" in background
    assert "chrome.windows.create" in background
    for forbidden in (
        "chrome.cookies",
        "chrome.history",
        "fetch(",
        "XMLHttpRequest",
        "WebSocket",
        "eval(",
        "new Function",
        "localStorage",
    ):
        assert forbidden not in background, forbidden
    assert "selectedText" not in background
    # Storage is used only for on/paused/off state (owned by the popup) and
    # session-tab bookkeeping (session storage cleared by the browser). The one
    # extra local write is the aggregate protection-dashboard counter object,
    # which holds numbers and a fixed status label only - never message text.
    local_set_lines = [
        line.strip()
        for line in background.splitlines()
        if "chrome.storage.local.set(" in line
    ]
    assert local_set_lines == ["await chrome.storage.local.set({ activity });"] * 2
    assert "CG_RECORD_ACTIVITY" in background
    assert "CG_CLEAR_ACTIVITY" in background
    assert "STATE_DEFAULTS" in background
    assert 'const SESSION_KEY = "sessionTabs"' in background


@pytest.mark.integration
def test_background_scripting_is_only_for_user_approved_pages():
    background = (EXT / "background.js").read_text(encoding="utf-8")
    assert background.count("chrome.scripting.executeScript(") == 1
    assert "files: [LINK_GUARD_FILE]" in background
    assert 'const LINK_GUARD_FILE = "content/link-guard.js"' in background
    assert "registerContentScripts" in background
    assert "persistAcrossSessions: true" in background
    assert "allFrames: false" in background
    # Injection only happens after checking the optional host permission.
    assert "chrome.permissions.contains" in background
    assert "chrome.permissions.remove" in background
    assert "chrome.permissions.onRemoved" in background
    assert "siteOrigins" in background
    assert "sessionTabs" in background
    # No arbitrary page evaluation or broad monitoring APIs.
    for forbidden in ("chrome.webRequest", "chrome.debugger", "chrome.management", "document.cookie"):
        assert forbidden not in background, forbidden


@pytest.mark.integration
def test_local_rule_surface_has_no_network_or_injection():
    sources = [
        EXT / "popup.js",
        EXT / "analyzer.mjs",
        EXT / "background.js",
        EXT / "assistant.js",
        EXT / "assistant-kb.mjs",
        EXT / "content" / "link-guard.js",
    ]
    forbidden = (
        "XMLHttpRequest",
        "WebSocket",
        "chrome.cookies",
        "chrome.history",
        "http://",
        "eval(",
        "new Function",
        "document.cookie",
    )
    for path in sources:
        text = path.read_text(encoding="utf-8")
        for token in forbidden:
            assert token not in text, f"{token!r} found in {path.name}"
    for path in (EXT / "popup.js", EXT / "assistant.js"):
        text = path.read_text(encoding="utf-8")
        assert "fetch(" not in text, path.name
        assert "innerHTML" not in text, path.name

    # Storage keeps only the on/paused/off/siteApproval state, never message
    # text. The popup state write is always ``set(state)``.
    popup_text = (EXT / "popup.js").read_text(encoding="utf-8")
    writes = re.findall(r"chrome\.storage\.local\.set\(([^)]*)\)", popup_text)
    assert writes == ["state"], writes
    assert "chrome.storage.session.set(" not in popup_text

    content = (EXT / "content" / "link-guard.js").read_text(encoding="utf-8")
    assert "chrome.storage.local.set(" not in content
    assert "localStorage" not in content
    assert "sessionStorage" not in content
    assert "XMLHttpRequest" not in content

    # Only the explicit hosted helper may contain fetch, and only over HTTPS.
    hosted = (EXT / "hosted.mjs").read_text(encoding="utf-8")
    assert "fetchImpl(" in hosted
    assert "http://" not in hosted
    assert "AbortController" in hosted
    assert "signal" in hosted
    for token in ("rejectUnauthorized", "NODE_TLS_REJECT_UNAUTHORIZED", "insecure"):
        assert token not in hosted, token


@pytest.mark.integration
def test_popup_is_compact_with_three_actions_and_collapsed_settings():
    html = (EXT / "popup.html").read_text(encoding="utf-8")
    css = (EXT / "popup.css").read_text(encoding="utf-8")
    js = (EXT / "popup.js").read_text(encoding="utf-8")

    # Compact 400px popup. Do not clamp body width to 100vw: Chrome sizes an
    # action popup from its content, and a viewport clamp pins it to the small
    # initial window (~194px) instead of letting it grow to 400px.
    assert "width: 400px;" in css
    assert "max-width: 100vw" not in css
    assert "[hidden]" in css and "display: none !important" in css

    # Primary actions in order: Scan Current Link, Analyse Selected Text, Ask CG.
    for element_id, label in (
        ("check-url", "Scan Current Link"),
        ("check-selection", "Analyse Selected Text"),
        ("open-assistant", "Ask CG"),
    ):
        assert f'id="{element_id}"' in html
        assert label in html
    assert (
        html.index('id="check-url"')
        < html.index('id="check-selection"')
        < html.index('id="open-assistant"')
    )

    # Result cards are hidden until a check runs; no placeholder result cards.
    assert '<section id="result" class="result" aria-live="polite" hidden>' in html
    assert '<section id="hosted-result" class="result" aria-live="polite" hidden>' in html
    assert '<details id="manual" class="drawer">' in html

    # Advanced protection controls are collapsed inside the Settings drawer.
    settings_start = html.index('<details id="preferences" class="drawer settings">')
    assert "<details id=\"preferences\" class=\"drawer settings\">" in html
    assert "open" not in html[settings_start : settings_start + len('<details id="preferences" class="drawer settings">')]
    for element_id in (
        "pause-protection",
        "toggle-protection",
        "enable-tab-protection",
        "enable-site-protection",
        "stat-scans",
        "hosted-panel",
        "hosted-endpoint",
        "hosted-consent",
    ):
        assert html.index(f'id="{element_id}"') > settings_start, element_id

    # Accurate semantic protection status and no placeholder scan output.
    assert 'id="protection-state" role="status"' in html
    assert "setProtectionState" in js
    assert 'protectionBar.dataset.state' in js
    assert "Paste a message or link first." in js
    assert "result.hidden = true;" in js

    # Ask CG opens the side panel through the existing user-gesture path and
    # keeps the separate popup-window fallback.
    assert "chrome.sidePanel" in js
    assert "open({ windowId: win.id })" in js
    assert 'type: "popup"' in js
    assert 'getURL("assistant.html")' in js


@pytest.mark.integration
def test_ask_cg_panel_fits_viewport_and_keeps_composer_visible():
    css = (EXT / "assistant.css").read_text(encoding="utf-8")
    assert "height: 100vh;" in css
    assert "overflow: hidden;" in css
    # Quick prompts are a compact single scrolling row instead of wrapping
    # into a tall stack that pushes the composer below the fold.
    assert "flex-wrap: nowrap;" in css
    # The transcript scrolls inside the panel; the composer stays fixed.
    assert "flex: 1 1 auto;" in css
    assert "overflow-y: auto;" in css
    assert ".composer {" in css
    composer_block = css[css.index(".composer {") : css.index(".composer label")]
    assert "flex: none;" in composer_block


@pytest.mark.integration
def test_hosted_mode_requires_review_consent_and_supports_cancel():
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
    assert "hosted-cancel" in js
    assert "AbortController" in js
    assert "Only English SMS is scored by the" in html


@pytest.mark.integration
def test_popup_renders_results_without_innerhtml():
    text = (EXT / "popup.js").read_text(encoding="utf-8")
    assert "innerHTML" not in text
    assert "textContent" in text
    assert "history.replaceState" in text  # the selection/link fragment is cleared
    assert "CG Shield" in (EXT / "popup.html").read_text(encoding="utf-8")


@pytest.mark.integration
def test_link_warning_is_accessible_inert_and_never_blocks_permanently():
    content = (EXT / "content" / "link-guard.js").read_text(encoding="utf-8")
    assert "CG Shield link check" in content
    assert "not a Chrome warning" in content
    assert "Go back" in content
    assert "Why was this flagged?" in content
    assert "Continue anyway" in content
    assert "alertdialog" in content
    assert "aria-modal" in content
    assert 'event.key === "Escape"' in content
    assert 'event.key === "Tab"' in content
    assert "textContent" in content
    assert "innerHTML" not in content
    # Destination hostname is rendered as text in the dialog, never as HTML.
    assert "result.displayHost" in content
    # Filtered and bounded new-link observation, only on explicit toggle.
    assert "MutationObserver" in content
    assert "childList: true, subtree: true" in content
    assert "characterData" not in content
    assert "MAX_NODES_PER_FLUSH" in content
    assert "MAX_URLS_PER_FLUSH" in content
    assert "sessionStorage" not in content
    assert "localStorage" not in content
    # No full chat export, no hidden storage, no uploads, no auto-scroll.
    for forbidden in ("fetch(", "XMLHttpRequest", "indexedDB", "scrollIntoView", "document.cookie"):
        assert forbidden not in content, forbidden


@pytest.mark.integration
def test_site_adapters_are_limited_to_supported_origins():
    background = (EXT / "background.js").read_text(encoding="utf-8")
    assert '"https://web.whatsapp.com"' in background
    assert '"https://messages.google.com"' in background
    content = (EXT / "content" / "link-guard.js").read_text(encoding="utf-8")
    assert '"web.whatsapp.com"' in content
    assert '"messages.google.com"' in content
    assert "newLinkWatch: true" in content
    assert "newLinkWatch: false" in content
    assert '"mail.google.com"' in content
    assert '"https://mail.google.com"' in background


@pytest.mark.integration
def test_ask_cg_is_labelled_as_curated_guidance_not_generative_ai():
    sidepanel = (EXT / "sidepanel.html").read_text(encoding="utf-8")
    assistant_html = (EXT / "assistant.html").read_text(encoding="utf-8")
    kb = (EXT / "assistant-kb.mjs").read_text(encoding="utf-8")
    for html in (sidepanel, assistant_html):
        assert "not a generative AI" in html or "not a\n          generative AI" in html
        assert '<script type="module" src="assistant.js"></script>' in html
        assert "http://" not in html
    assert re.search(r"NOT a language\s*\*\s*model", kb)
    assert "no language model and no external AI service" in kb
    assert "https://cybercrime.gov.in/" in kb
    assert "tel:1930" in kb
    # Hosted assistant requests send only the question field.
    assert 'payload: { question: clean }' in kb
    assert "chrome.tabs" not in (EXT / "assistant.js").read_text(encoding="utf-8")


@pytest.mark.integration
def test_protection_dashboard_counts_locally_without_storing_content():
    html = (EXT / "popup.html").read_text(encoding="utf-8")
    popup = (EXT / "popup.js").read_text(encoding="utf-8")
    for element_id in (
        "stat-scans",
        "stat-links",
        "stat-messages",
        "stat-suspicious",
        "stat-warnings",
        "last-result",
        "clear-activity",
    ):
        assert f'id="{element_id}"' in html, element_id
    assert "CG_GET_ACTIVITY" in popup
    assert "CG_RECORD_ACTIVITY" in popup
    assert "CG_CLEAR_ACTIVITY" in popup
    assert "innerHTML" not in popup
    assert "messageText.value" not in popup.split("function recordActivity")[1].split("function refreshActivity")[0]


@pytest.mark.integration
def test_link_warning_has_risk_level_ask_cg_and_dismiss():
    content = (EXT / "content" / "link-guard.js").read_text(encoding="utf-8")
    assert "Risk level:" in content
    assert '"High"' in content and '"Medium"' in content
    assert "Recommended:" in content
    assert "Ask CG about this link" in content
    assert "Dismiss warning" in content
    assert "CG_OPEN_ASSISTANT" in content
    assert "CG_RECORD_ACTIVITY" in content
    # Ask CG opened from the warning receives a fixed question, not page text.
    assert 'question: "Why was this link flagged?"' in content


@pytest.mark.integration
def test_assistant_hash_prefill_uses_local_kb_only():
    assistant = (EXT / "assistant.js").read_text(encoding="utf-8")
    assert 'hash.startsWith("#q=")' in assistant
    assert "askLocal(inputEl.value)" in assistant
    # The prefilled question is answered locally; hosted send still needs consent.
    tail = assistant.split('hash.startsWith("#q=")')[1]
    assert "sendHosted" not in tail
    background = (EXT / "background.js").read_text(encoding="utf-8")
    assert "function openAssistantWindow(question)" in background
    assert 'url += `#q=${encodeURIComponent(clean)}`' in background
    assert ".slice(0, 160)" in background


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
