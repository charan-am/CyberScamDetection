# Android physical-device checklist (V3.0)

The debug APK is built and statically checked, but no emulator or phone was
attached to the build machine, so the on-device UI is **implemented, compiled
and statically verified — device runtime is pending**. Use this checklist to
close that gap. It does not require invasive permissions and does not claim
offline machine-learning parity.

## Artifact under test

| Item | Value |
|---|---|
| APK | `android/build/outputs/apk/debug/CyberScamDetection-debug.apk` |
| Size | 41,448 bytes |
| SHA-256 | `C1C84536857011DD9CCF039872F8A1FD3EBC7FFA0AEB491277CE91B645670F1F` |
| Version | 3.0.0 (versionCode 3) |
| Min / target SDK | 24 / 35 |
| Permissions | `android.permission.INTERNET` only |

Keep the APK out of Git (`.gitignore` already excludes `*.apk`).

## One-time setup

1. On the phone: **Settings → About phone → Build number**, tap seven times,
   then enable **USB debugging** in Developer options.
2. Connect by USB, accept the RSA prompt, and confirm the device:

   ```powershell
   & "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" devices
   ```

   Expect the serial followed by `device` (not `unauthorized`).
3. Install the exact APK:

   ```powershell
   & "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" install -r `
     "android\build\outputs\apk\debug\CyberScamDetection-debug.apk"
   ```
4. Confirm the installed identity and the permission list:

   ```powershell
   adb shell dumpsys package com.charanam.cyberscamdetection |
     Select-String "versionName|versionCode|requested permissions|INTERNET|SMS|CAMERA|CONTACTS|ACCESSIBILITY"
   ```

   Recorded expectation: only `android.permission.INTERNET`; no SMS, camera,
   contacts, location, accessibility or broad storage permission.

## Backend choice for the run

The app needs an HTTPS origin. Two safe options:

- **Local only (no public host):**
  ```powershell
  adb reverse tcp:8000 tcp:8000
  ```
  then start the API on the computer:
  ```powershell
  .\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000
  ```
  Use `http://127.0.0.1:8000` **only** with `adb reverse`; the client rejects
  cleartext for non-local hosts by design.
- **Deployed HTTPS host:** enter `https://…` only after the branch is approved,
  merged and the backend is actually deployed. A URL is not proof of a
  deployment; verify `/ready` first.

## Runtime scenarios to record

For each row, capture a phone screenshot and the exact result text. A pass
requires the UI to behave as described, not merely to render.

| # | Scenario | Expected |
|---|---|---|
| 1 | Cold launch | App opens without crash; title and status panel are visible; no ANR |
| 2 | Paste a known spam SMS | Rules and model result are labelled separately; no “100% fraud” or universal probability |
| 3 | Paste an ordinary message | Ordinary result plus the safety caveat |
| 4 | Paste a WhatsApp/e-mail style message | Rules only; no SMS model score; `not_validated` wording |
| 5 | Submit a URL | Host/registered domain shown; “reputation not checked” unless a provider is configured |
| 6 | Screenshot/OCR path | Clear unavailable/manual state when OCR is not on the phone; never invented text |
| 7 | QR path | Decoded payload shown as inert text; UPI fields marked self-declared; no payment, no URL opened |
| 8 | Empty input | “Enter a message to analyse.” and no network call |
| 9 | Wrong/offline API URL | Clear “could not reach the analysis service” message; no crash |
| 10 | Cleartext non-local URL | Rejected with the plain-HTTP warning |
| 11 | Android share sheet | Text arrives in the scan field (if the integration is enabled on the build) |
| 12 | Rotation and back navigation | State survives a rotation; back does not corrupt the result |
| 13 | TalkBack / large font | Primary labels and buttons remain reachable; no clipped critical text |
| 14 | Permission review | Only `INTERNET` is requested; no runtime prompt for SMS, camera, contacts or accessibility |
| 15 | Network inspection | No request except to the configured API origin; no analytics or ad hosts |

## Evidence to keep

- `adb shell dumpsys package …` output (permissions/version);
- the 15 scenario screenshots or a screen recording;
- `adb logcat -d` filtered for the package, showing no fatal exception;
- the exact backend URL used and `/ready` response.

Store this evidence outside Git (local QA folder). Do not claim Android offline
ML: the device uses the backend for the SMS model; on-device code is limited to
rules and networking.

## What this checklist does **not** prove

- It does not prove Play Store readiness; the app is a debug build.
- It does not prove OCR/QR parity with the desktop app; those dependencies are
  optional and appear as unavailable states on the phone unless implemented.
- It does not prove backend TLS until a real HTTPS deployment exists and is
  tested from the device.
