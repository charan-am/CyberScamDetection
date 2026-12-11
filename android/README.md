# CyberScamDetection Android app

Native Android client for the **Share & Analyze** workflow:

```
SMS app -> Share -> CyberScamDetection -> review message -> Analyze
        -> FastAPI backend -> real model prediction + rules + guidance
```

The app contains no model and no API key. It sends only the text the user has
reviewed to the backend URL shown on screen.

## What the app does

- receives `ACTION_SEND` / `text/plain` from any SMS or messaging app;
- lets the user review and edit the message before analysis;
- sends `POST /v1/analyze` to the configured backend;
- displays the model label, uncalibrated 0-10 display signal, exact term
  contributions, rule-based warning indicators, awareness recommendations,
  limitations and privacy text;
- discards a result if the message or backend URL changed while the request was
  in flight, so stale results are never shown;
- retries once on a transient network failure, with short timeouts;
- does not read the SMS inbox, open links, save messages, or log message text.

## Permissions

Only `android.permission.INTERNET`. There is no `READ_SMS`, `RECEIVE_SMS`,
location, contacts, storage or camera permission.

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

The debug APK is signed with a local debug keystore under `android\build\`,
which is ignored by Git. It is for personal testing and classroom demonstration,
not Google Play.

## Install

```powershell
# USB debugging enabled on the phone, or an emulator running
adb install -r android\build\outputs\apk\debug\CyberScamDetection-debug.apk
```

## Connect to the backend

### Emulator

The default URL is `http://10.0.2.2:8000`, which reaches the host machine.

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
```

### Physical device over USB

```powershell
adb reverse tcp:8000 tcp:8000
```

Enter `http://127.0.0.1:8000` in the app. `adb reverse` forwards the phone's
localhost port to the computer.

### Deployed backend

Deploy the FastAPI container behind HTTPS, then enter the `https://...` base
URL. Plain HTTP is rejected by the app for every host except the local
development addresses above. TLS certificate verification is handled by the
Android platform and is never disabled.

## Test the client code

`android/tools/BackendClientSmoke.java` compiles the same `BackendClient` and
`Json` classes used in the APK and exercises them against a running backend:

```powershell
$classes = "android\build\smoke-classes"
New-Item -ItemType Directory -Force $classes | Out-Null
javac -d $classes `
  android\app\src\main\java\com\charanam\cyberscamdetection\Json.java `
  android\app\src\main\java\com\charanam\cyberscamdetection\BackendClient.java `
  android\tools\BackendClientSmoke.java
java -cp $classes com.charanam.cyberscamdetection.BackendClientSmoke http://127.0.0.1:8000
```

This is a desktop JVM test of the shared client code. It is **not** an Android
device or emulator UI test. The APK itself is verified with `apksigner` and
`aapt2`; device installation requires an attached device or emulator.

## Demo script

1. Start the backend and confirm `/ready` returns 200.
2. Install the APK and open it once to confirm the backend URL.
3. Open the phone's SMS app, choose a synthetic test message, tap Share, and
   pick **Cyber Scam Detection**.
4. Review the message in the app, then tap **Analyze message**.
5. Show the model prediction, model signal, explanation terms, warning
   indicators and safety recommendations.
6. Edit one word and show that the old result disappears immediately.
7. Turn off Wi-Fi/mobile data, analyze again, and show the friendly failure
   message. Restore the network and retry.
8. Share a Kannada or mixed-script message and show the honest "not scored"
   explanation.

Never use a real OTP, PIN, card number, bank account number or private message
in a demonstration.

## Remaining limitations

- Verified on an Android 11 (API 30) emulator: install, share-intent handoff,
  analysis against the local backend, stale-result clearing, offline failure and
  recovery. Not yet installed on a physical phone, and the share sheet was
  triggered with an explicit `ACTION_SEND` intent rather than from a real SMS
  app.
- No public HTTPS backend was deployed, so the on-device TLS path against a
  deployed certificate is untested. The client validates the URL, requires
  `https://` for non-local hosts and never disables certificate verification.
- The classifier is the English SMS model. Kannada and mixed-script messages are
  recognised and deliberately not scored.
- The score is uncalibrated. The app shows a 0-10 display signal, not a
  probability or risk band.
- The app is a student PBL demonstration, not a security product.
