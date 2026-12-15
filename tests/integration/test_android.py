"""Static and runtime guards for the extended Android app.

The runtime part compiles the exact offline rule engine and runs its desktop
smoke test on the JVM when a JDK is available. It does not start an emulator.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ANDROID = ROOT / "android"
MANIFEST = ANDROID / "app" / "src" / "main" / "AndroidManifest.xml"
JAVA = ANDROID / "app" / "src" / "main" / "java" / "com" / "charanam" / "cyberscamdetection"
MAIN = JAVA / "MainActivity.java"
CLIENT = JAVA / "BackendClient.java"
RULES = JAVA / "LocalRules.java"


@pytest.mark.integration
def test_permissions_are_internet_and_optional_notification_only():
    text = MANIFEST.read_text(encoding="utf-8")
    permissions = re.findall(r'uses-permission android:name="([^"]+)"', text)
    assert permissions == [
        "android.permission.INTERNET",
        "android.permission.POST_NOTIFICATIONS",
    ]
    for forbidden in (
        "READ_SMS",
        "RECEIVE_SMS",
        "READ_CALL_LOG",
        "ACCESSIBILITY_SERVICE",
        "SYSTEM_ALERT_WINDOW",
        "CAMERA",
        "READ_EXTERNAL_STORAGE",
        "READ_CONTACTS",
        "BIND_ACCESSIBILITY_SERVICE",
    ):
        assert forbidden not in text, forbidden
    # Notification access is requested from Android Settings at runtime; it is
    # never granted in the manifest.
    assert "BIND_NOTIFICATION_LISTENER_SERVICE" in text


@pytest.mark.integration
def test_manifest_accepts_text_and_image_shares():
    text = MANIFEST.read_text(encoding="utf-8")
    assert text.count("android.intent.action.SEND") == 3
    assert 'android:mimeType="text/*"' in text
    assert 'android:mimeType="image/*"' in text
    assert "android.intent.action.SEND_MULTIPLE" in text
    assert 'android:exported="true"' in text


@pytest.mark.integration
def test_version_and_label_are_v32():
    gradle = (ANDROID / "app" / "build.gradle.kts").read_text(encoding="utf-8")
    assert 'versionName = "3.2.0"' in gradle
    assert "versionCode = 5" in gradle
    strings = (ANDROID / "app" / "src" / "main" / "res" / "values" / "strings.xml").read_text(
        encoding="utf-8"
    )
    assert "CG Smart Shield" in strings
    assert "Possible scam detected!" in strings


@pytest.mark.integration
def test_text_selection_and_optional_notification_service_are_declared():
    text = MANIFEST.read_text(encoding="utf-8")
    assert "android.intent.action.PROCESS_TEXT" in text
    assert "android.service.notification.NotificationListenerService" in text
    assert "android:permission=\"android.permission.BIND_NOTIFICATION_LISTENER_SERVICE\"" in text
    main = MAIN.read_text(encoding="utf-8")
    assert "Intent.ACTION_PROCESS_TEXT" in main
    assert "EXTRA_PROCESS_TEXT" in main
    assert "SmartAlerts.EXTRA_ALERT_TEXT" in main
    assert "requestNotificationsIfNeeded" in main


@pytest.mark.integration
def test_client_uses_v3_and_bounds_image_uploads():
    text = CLIENT.read_text(encoding="utf-8")
    for endpoint in ("/v3/scan", "/v3/url", "/v3/ocr", "/v3/qr"):
        assert endpoint in text
    assert "MAX_IMAGE_BYTES = 5 * 1024 * 1024" in text
    assert "multipart/form-data" in text
    assert "setInstanceFollowRedirects(false)" in text
    assert "setHostnameVerifier" not in text
    assert "TrustAll" not in text
    assert "ALLOW_ALL_HOSTNAME_VERIFIER" not in text


@pytest.mark.integration
def test_activity_is_explicit_and_never_reads_or_opens_content():
    text = MAIN.read_text(encoding="utf-8")
    assert "ACTION_SEND" in text
    assert "Nothing has been uploaded" in text
    assert "Local rules only" in text
    assert "The English SMS model is not run on this phone" in text
    assert "I reviewed the preview and agree to send it" in text
    assert "redactSensitive" in text
    assert "ACTION_SEND_MULTIPLE" in text
    # Gallery and the Android share sheet may deliver the image only in ClipData.
    assert "intent.getClipData()" in text
    assert "Senior-friendly text" in text
    assert "ACTION_PROCESS_TEXT" in text
    assert "ACTION_PICK_IMAGES" in text
    for forbidden in (
        "Telephony.Sms",
        "ContentResolver.query",
        "Intent.ACTION_VIEW",
        "setAutoLinkMask(Linkify",
        "addJavascriptInterface",
    ):
        assert forbidden not in text, forbidden
    # The only direct activity launches are the system photo picker and the
    # notification-access settings screen. No URL or third-party app is opened.
    assert text.count("startActivity(") == 1
    assert "startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))" in text
    assert "startActivityForResult(picker, REQUEST_PICK_IMAGE)" in text
    # Links are rendered as inert text.
    assert text.count("setAutoLinkMask(0)") >= 2


@pytest.mark.integration
def test_offline_rules_never_claim_a_model_or_a_probability():
    text = RULES.read_text(encoding="utf-8")
    assert "not proof" in text.lower()
    assert "probability" in text.lower()
    assert "network" not in text.lower() or "never" in text.lower()
    assert "HttpURLConnection" not in text
    assert "URLConnection" not in text


@pytest.mark.integration
@pytest.mark.skipif(shutil.which("javac") is None, reason="javac is not installed")
def test_offline_rule_smoke_runs_on_the_jvm():
    with tempfile.TemporaryDirectory(prefix="csd-android-") as build:
        sources = [
            JAVA / "Json.java",
            JAVA / "BackendClient.java",
            RULES,
            ANDROID / "tools" / "LocalRulesSmoke.java",
        ]
        compile_result = subprocess.run(
            ["javac", "--release", "17", "-d", build, *map(str, sources)],
            capture_output=True,
            text=True,
            timeout=180,
        )
        assert compile_result.returncode == 0, compile_result.stderr
        run_result = subprocess.run(
            ["java", "-cp", build, "com.charanam.cyberscamdetection.LocalRulesSmoke"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert run_result.returncode == 0, run_result.stdout + run_result.stderr
        assert "LOCAL RULES SMOKE OK" in run_result.stdout
