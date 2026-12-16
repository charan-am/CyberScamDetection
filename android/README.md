# AI CyberGuardian Android app

## CG Notification Shield — experimental, 3.4.0 (7)

Build locally with `powershell -ExecutionPolicy Bypass -File android\build_apk.ps1`
from the project root. Install the debug build on your test device using
`adb install -r android/build/outputs/apk/debug/CyberScamDetection-debug.apk`.
Package: `com.charanam.cyberscamdetection`, API 24+, target 35.

For the [developer preview](https://cg-shield.vercel.app/download#download-android),
compare the APK SHA-256 before installing. Restore the installer’s previous
permission afterwards. Ask CG in this build provides local rule guidance only.

1. Open CG Smart Shield → Notification access settings. Android gives a
   listener system-wide notification access. Grant it only if comfortable.
2. Return, tick the opt-in and allow warning notifications (Android 13+).
3. Approve sources individually: WhatsApp, Google Messages, system SMS,
   Android Open Source Messages, Gmail or Telegram. No sources default on.
4. Pause/resume or untick consent here. Revoke access in Android Settings
   to remove the system grant. Previous Smart Alerts preferences do not opt you in.

Only available new previews are processed locally. Secret, marked sensitive,
redacted, very short or summary notifications are skipped. Preview text may
be incomplete or contain sensitive information. Device restrictions can prevent
warnings. One high or two medium signals trigger a separate private warning,
subject to dedupe and cooldown. View warning and Why flagged? show local advice;
Dismiss removes only CG's warning. No original message goes into the actions.
See [API 30 evidence and remaining tests](../docs/verification-v3.4.md).

Native Android client for the **Share & Analyze** workflow:

```
SMS / WhatsApp / e-mail -> Share -> AI CyberGuardian -> review
    -> local rules (no network) or consented backend (/v3/scan)
    -> rules; the English SMS model for SMS only
```

A link can be shared or pasted for structural analysis (`/v3/url`), and an image
can be shared for OCR (`/v3/ocr`) or QR decoding (`/v3/qr`). Nothing is sent
until you tap a button.

## What the app does

- receives `ACTION_SEND` / `text/plain` from SMS, WhatsApp or e-mail apps;
- receives `ACTION_SEND` / `image/*` and reads **only the granted URI**, from
  `EXTRA_STREAM` or the share sheet's `ClipData` (Gallery uses ClipData);
- defaults to **local rules only** (no network) and sends to the backend only
  after a reviewed preview plus an explicit consent tick;
- lets you review and edit text, and choose the channel: SMS, WhatsApp, E-mail
  or URL;
- sends SMS to `/v3/scan` so the validated English SMS model can run, while
  WhatsApp/e-mail are explicitly marked as **not validated** and receive rules
  only;
- sends links to `/v3/url`, which parses them without ever opening them;
- uploads a shared image only when you choose **Extract text (OCR)** or
  **Decode QR**, with a 5 MB client-side cap;
- shows the extracted OCR text for correction and copies it into the message
  box on request;
- shows QR payloads as inert text (never auto-opened) and lists UPI fields with
  warnings; it never starts a payment and never claims the payee is genuine;
- offers **Offline rules only**, a clearly-labelled deterministic check that
  states the SMS model was not run;
- offers **Senior-friendly text** (larger type, persisted locally as a display
  preference only);
- discards a result if the message or backend URL changed while the request was
  in flight;
- retries once on a transient network failure, with short timeouts;
- does not read the SMS inbox, open links, save messages/images, or log content.

## Permissions

Only `android.permission.INTERNET` and `android.permission.POST_NOTIFICATIONS`.
There is no `READ_SMS`, `RECEIVE_SMS`, camera, location, contacts or storage
permission. Sharing an image uses the temporary URI grant from the sending app;
the app does not request broad storage access.

The default backend URL is the public Vercel service,
`https://cg-shield.vercel.app/api`. Local rules still run without a network and
hosted analysis still requires the explicit consent tick. For the emulator,
replace the URL with `http://10.0.2.2:8000` (or use `adb reverse` with
`http://127.0.0.1:8000`). Server OCR/QR are not available on the public Vercel
service; the website performs those in the browser.

## Build

The checked-in manual build script produces a debug APK with the Android SDK
build tools and a JDK. Gradle files are included for Android Studio users.

```powershell
# One-time SDK setup (or install Android Studio's SDK)
$env:ANDROID_SDK_ROOT = "$env:LOCALAPPDATA\Android\Sdk"
& "$env:ANDROID_SDK_ROOT\cmdline-tools\latest\bin\sdkmanager.bat" `
  "platform-tools" "platforms;android-35" "build-tools;35.0.0"

powershell -ExecutionPolicy Bypass -File android\build_apk.ps1
```

Output:

```
android\build\outputs\apk\debug\CyberScamDetection-debug.apk
```

The output above is a **debug-signed** build, not a Play Store release. The
keystore is generated locally under `android\build` and is git-ignored.

## Tests

The offline rules and the exact networking code compiled into the APK can be
exercised on a desktop JVM (no emulator required):

```cmd
cd /d "%USERPROFILE%\CyberScamDetection"
javac --release 17 -d verification\android-smoke ^
  android\app\src\main\java\com\charanam\cyberscamdetection\Json.java ^
  android\app\src\main\java\com\charanam\cyberscamdetection\BackendClient.java ^
  android\app\src\main\java\com\charanam\cyberscamdetection\LocalRules.java ^
  android\tools\LocalRulesSmoke.java android\tools\BackendClientSmoke.java
java -cp verification\android-smoke com.charanam.cyberscamdetection.LocalRulesSmoke
java -cp verification\android-smoke com.charanam.cyberscamdetection.BackendClientSmoke http://127.0.0.1:8000
```

The Python suite also checks the manifest, permissions and offline-rule smoke
test:

```cmd
.venv\Scripts\python.exe -m pytest tests\integration\test_android.py -q
```

## Honest status

- **Debug APK build:** verified locally with SDK 35, `javac --release 17`, d8,
  zipalign and apksigner.
- **Desktop JVM networking smoke:** verified against a live local API for
  `/v3/scan`, `/v3/url`, `/v3/ocr`, `/v3/qr`, `/v1/analyze`, error handling and
  URL policy.
- **Device/emulator UI:** the V3.1 `3.1.0` APK was installed and exercised on an
  API 30 (Android 11) x86_64 emulator: shared text, local findings, redaction,
  Gallery image share, hosted `/v3/scan` and the consent gate. No physical phone
  was attached, and WhatsApp/Gmail/Telegram were not installed.
- **OCR/QR decoding:** depends on the backend's optional local tooling. When it
  is unavailable the API returns `unavailable` / `manual_required`, and the app
  shows that message instead of inventing text or a payload.
- **Offline mode:** fixed rules only; it is not the model and carries no fraud
  probability.
- **Play Store:** not published.
