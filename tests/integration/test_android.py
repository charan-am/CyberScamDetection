"""Static and runtime guards for the V3.4 Android app and CG Notification Shield.

The runtime part compiles the exact offline rule engine and the pure
Notification Shield decision helpers, then runs their desktop smoke tests on
the JVM when a JDK is available. It does not start an emulator. Device-only
behaviour (Android notification posting, lock-screen rendering, onboarding UI)
is checked statically here and is reported as not runtime verified unless a
device or emulator run is performed separately.
"""

from __future__ import annotations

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
LISTENER = JAVA / "ScamNotificationListener.java"
RECEIVER = JAVA / "NotificationActionReceiver.java"
SHIELD = JAVA / "NotificationShield.java"
POLICY = JAVA / "NotificationShieldPolicy.java"
STRINGS = ANDROID / "app" / "src" / "main" / "res" / "values" / "strings.xml"
STRINGS_KN = ANDROID / "app" / "src" / "main" / "res" / "values-kn" / "strings.xml"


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
        "ROLE_SMS",
        "SEND_SMS",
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
    # The dismiss receiver is not exported; the listener is bound by the system.
    receiver_start = text.index('android:name=".NotificationActionReceiver"')
    receiver_block = text[receiver_start : receiver_start + 160]
    assert 'android:exported="false"' in receiver_block
    assert 'android:permission="android.permission.BIND_NOTIFICATION_LISTENER_SERVICE"' in text


@pytest.mark.integration
def test_version_and_label_are_v34():
    gradle = (ANDROID / "app" / "build.gradle.kts").read_text(encoding="utf-8")
    assert 'versionName = "3.4.0"' in gradle
    assert "versionCode = 7" in gradle
    strings = STRINGS.read_text(encoding="utf-8")
    assert "CG Smart Shield" in strings
    assert "CG Notification Shield" in strings
    assert "Possible scam message" in strings
    assert "View warning" in strings
    assert "Why flagged?" in strings
    assert "Dismiss" in strings
    assert "CG Smart Alerts" not in strings
    # Both English and Kannada resources define the same notification strings.
    keys_en = {
        key
        for key in re.findall(r'<string name="([^"]+)">', strings)
        if key.startswith("alert_")
    }
    keys_kn = {
        key
        for key in re.findall(
            r'<string name="([^"]+)">', STRINGS_KN.read_text(encoding="utf-8")
        )
        if key.startswith("alert_")
    }
    assert keys_en == keys_kn
    script = (ANDROID / "build_apk.ps1").read_text(encoding="utf-8")
    assert "--version-code 7" in script
    assert '--version-name "3.4.0"' in script


@pytest.mark.integration
def test_text_selection_and_notification_listener_are_declared():
    text = MANIFEST.read_text(encoding="utf-8")
    assert "android.intent.action.PROCESS_TEXT" in text
    assert "android.service.notification.NotificationListenerService" in text
    assert "android:permission=\"android.permission.BIND_NOTIFICATION_LISTENER_SERVICE\"" in text
    main = MAIN.read_text(encoding="utf-8")
    assert "Intent.ACTION_PROCESS_TEXT" in main
    assert "EXTRA_PROCESS_TEXT" in main
    assert "NotificationShield.EXTRA_ALERT_TEXT" not in main
    assert "NotificationShield.EXTRA_ALERT_WHY" in main
    assert "requestNotificationsIfNeeded" in main
    assert "SmartAlerts" not in main


@pytest.mark.integration
def test_notification_shield_onboarding_is_explicit_and_off_by_default():
    main = MAIN.read_text(encoding="utf-8")
    assert "CG Notification Shield (experimental)" in main
    assert "Off by default" in main
    assert "Notification access settings" in main
    assert "I understand and want to turn on CG Notification Shield" in main
    assert "Apps you approve (nothing is read from other apps)" in main
    assert "Step 1 needed" in main
    assert "Step 3 needed" in main
    assert "notificationAccessEnabled()" in main
    assert "Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS" in main
    assert "NotificationShield.setEnabled(this, checked)" in main
    assert "NotificationShield.setPaused(this, !NotificationShield.paused(this))" in main
    assert "NotificationShield.setAppSelected(this, candidate[1], checked)" in main
    # "Why flagged?" opens the app and renders the local findings immediately.
    assert "Why this was flagged" in main
    assert "LocalRules.ruleAdvice(rule)" in main
    shield = SHIELD.read_text(encoding="utf-8")
    assert "getBoolean(PREF_ENABLED, false)" in shield
    assert "getBoolean(PREF_PAUSED, false)" in shield
    assert 'PREF_ENABLED = "shield_enabled"' in shield
    assert 'PREF_PAUSED = "shield_paused"' in shield
    assert 'PREF_APPS = "shield_apps"' in shield
    assert "SmartAlerts" not in shield


@pytest.mark.integration
def test_notification_shield_reads_only_approved_packages_and_keeps_no_content():
    listener = LISTENER.read_text(encoding="utf-8")
    # Consent, pause, own-package loop guard and the approved package allow-list
    # are checked before any notification extras or message text are read.
    gate_index = listener.index("NotificationShieldPolicy.packageRejection(")
    extras_index = listener.index("notification.extras")
    collect_index = listener.index("collectText(extras)")
    assert gate_index < extras_index < collect_index
    assert "NotificationShield.enabled(this)" in listener
    assert "NotificationShield.paused(this)" in listener
    assert "NotificationShield.isApprovedPackage(this, pkg)" in listener
    assert "LocalRules.checkText(text, channelKind)" in listener
    assert "NotificationShieldPolicy.isWarningWorthy(high, medium)" in listener
    assert "GATE.allow(pkg, text, android.os.SystemClock.elapsedRealtime())" in listener
    assert listener.index("SEEN.allow(") < listener.index("LocalRules.checkText(")
    assert "android.isRedacted" in listener
    # No history, hidden, redacted or group content.
    assert "getActiveNotifications" not in listener
    assert "VISIBILITY_SECRET" in listener
    assert "FLAG_GROUP_SUMMARY" in listener
    assert "android.isSensitive" in listener
    assert "NotificationShieldPolicy.textTooShort(text)" in listener
    # Local only: no network, no persistence, no logging, no original changes.
    for forbidden in (
        "BackendClient",
        "HttpURLConnection",
        "java.net",
        "android.util.Log",
        "SharedPreferences",
        "FileOutputStream",
        "openFileOutput",
        "getSharedPreferences",
        "cancel(",
        "cancelAll(",
        "sbn.getNotification().deleteIntent",
    ):
        assert forbidden not in listener, forbidden
    # The only notify call posts the shield's own warning notification.
    assert listener.count("manager.notify(") == 1
    policy = POLICY.read_text(encoding="utf-8")
    for forbidden in ("android.", "java.net", "java.io", "android.util.Log"):
        assert forbidden not in policy, forbidden
    assert "text.hashCode()" in policy
    assert "recent.put(key, now)" in policy
    # NotificationShield stores only opt-in switches and the approved app list.
    shield = SHIELD.read_text(encoding="utf-8")
    assert "putBoolean(PREF_ENABLED" in shield
    assert "putBoolean(PREF_PAUSED" in shield
    assert "putString(PREF_APPS" in shield
    assert "putString(" in shield and shield.count("putString(") == 1
    assert "EXTRA_ALERT_TEXT" not in shield + listener
    assert re.findall(r"open\.putExtra\((.*?)\);", listener) == ["NotificationShield.EXTRA_ALERT_RULE, rule"]


@pytest.mark.integration
def test_notification_warning_is_private_and_has_three_safe_actions():
    listener = LISTENER.read_text(encoding="utf-8")
    assert 'CHANNEL_ID = "cg_notification_shield"' in listener
    assert "R.string.alert_channel_name" in listener
    assert "setLockscreenVisibility(Notification.VISIBILITY_PRIVATE)" in listener
    assert "setVisibility(Notification.VISIBILITY_PRIVATE)" in listener
    assert "setPublicVersion(publicVersion)" in listener
    public_block = listener[listener.index("Notification.Builder publicBuilder") : listener.index("builder.setPublicVersion")]
    assert "R.string.alert_public_title" in public_block
    assert "R.string.alert_public_text" in public_block
    # The lock-screen public version never carries message text, reason, OTP,
    # account or sender data.
    for forbidden in ("reason", "pkg", "alertText", "alert_reason", "EXTRA_ALERT"):
        assert forbidden not in public_block, forbidden
    # Three actions: View warning, Why flagged?, Dismiss. No pause action that
    # could be confused with dismissing.
    for key in ("R.string.alert_action_view", "R.string.alert_action_why", "R.string.alert_action_dismiss"):
        assert key in listener
    assert listener.count("new Notification.Action.Builder") == 3
    assert "alert_action_pause" not in listener
    assert "ACTION_PAUSE" not in listener
    assert "POST_NOTIFICATIONS" in listener
    # Dismiss only cancels that one CG warning id.
    receiver = RECEIVER.read_text(encoding="utf-8")
    assert "ACTION_DISMISS" in receiver
    assert "manager.cancel(id)" in receiver
    for forbidden in ("cancelAll", "setPaused", "setEnabled", "getActiveNotifications", "Log."):
        assert forbidden not in receiver, forbidden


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
        "SYSTEM_ALERT_WINDOW",
        "AccessibilityService",
        "getActiveNotifications",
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
    assert "cg-local-rules-1.1.0" in text
    assert "digital_arrest" in text and "urgent_payment" in text and '"job"' in text
    for legacy in ('"job_offer"', '"urgency"', '"authority_pressure"'):
        assert legacy not in text, legacy


@pytest.mark.integration
@pytest.mark.skipif(shutil.which("javac") is None, reason="javac is not installed")
def test_offline_rules_and_shield_policy_smoke_run_on_the_jvm():
    with tempfile.TemporaryDirectory(prefix="csd-android-") as build:
        sources = [
            JAVA / "Json.java",
            JAVA / "BackendClient.java",
            RULES,
            POLICY,
            ANDROID / "tools" / "LocalRulesSmoke.java",
            ANDROID / "tools" / "SharedRuleFixturesSmoke.java",
            ANDROID / "tools" / "NotificationShieldSmoke.java",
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

        fixtures = subprocess.run(
            [
                "java",
                "-cp",
                build,
                "com.charanam.cyberscamdetection.SharedRuleFixturesSmoke",
                str(ROOT / "shared" / "synthetic-fixtures.json"),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert fixtures.returncode == 0, fixtures.stdout + fixtures.stderr
        assert "SHARED RULE FIXTURES OK" in fixtures.stdout
        assert "27 text, 8 url" in fixtures.stdout

        shield = subprocess.run(
            ["java", "-cp", build, "com.charanam.cyberscamdetection.NotificationShieldSmoke"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert shield.returncode == 0, shield.stdout + shield.stderr
        assert "NOTIFICATION SHIELD SMOKE OK" in shield.stdout
