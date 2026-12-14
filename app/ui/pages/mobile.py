"""Mobile protection page: real Android workflow, APK availability and status."""

from __future__ import annotations

import streamlit as st

from scamdetector import __version__

from .. import components as c, data as repo_data


def _human_size(size: int) -> str:
    return f"{size / 1024:.1f} KiB ({size:,} bytes)"


def _apk_block() -> None:
    apk = repo_data.apk_info()
    st.markdown(
        c.section_header(
            "Android app",
            "Debug APK and installation",
            "The mobile app is an explicit Share & Analyze companion to the same "
            "analysis service used by this website and the FastAPI backend.",
        ),
        unsafe_allow_html=True,
    )
    if apk is None:
        st.markdown(
            c.callout(
                "No public APK is published from this deployment",
                "This hosted environment does not contain the locally built debug "
                "APK, so no download button is shown and no release link is "
                "invented. Build the APK from the repository with the command "
                "below, or use a GitHub release that you create yourself.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
        st.code(
            "powershell -ExecutionPolicy Bypass -File android\\build_apk.ps1",
            language="powershell",
        )
        st.caption(
            "The build uses local Android SDK tools (aapt2, javac, d8, zipalign, "
            "apksigner). It requires the Android SDK and a Java JDK."
        )
        return

    st.markdown(
        c.callout(
            "Debug build available on this machine",
            "This is a debug-signed demonstration build, not a Play Store release. "
            "Android may warn about installing apps from an unknown source. "
            "Verify the SHA-256 below before installing.",
            "good",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("Package", "com.charanam.cyberscamdetection"),
                ("Version", __version__),
                ("Target SDK", "35"),
                ("File size", _human_size(int(apk["size"]))),
                ("SHA-256", str(apk["sha256"])),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.download_button(
        "Download debug APK",
        data=apk["bytes"],
        file_name="CyberScamDetection-debug.apk",
        mime="application/vnd.android.package-archive",
        key="download-apk",
        width="stretch",
    )
    st.code(str(apk["path"]), language=None)


def _install_block() -> None:
    st.markdown(
        c.section_header(
            "Connect",
            "Install and point the app at a backend",
            "The app rejects plain HTTP for non-local hosts. Use HTTPS for any "
            "deployed backend, or loopback for local testing.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown("**1 · Install on a connected phone or running emulator**")
    st.code(
        'adb install -r "C:\\Users\\Charan A M\\CyberScamDetection\\'
        'android\\build\\outputs\\apk\\debug\\CyberScamDetection-debug.apk"',
        language="powershell",
    )
    st.markdown("**2 · Start the local backend**")
    st.code(
        ".venv\\Scripts\\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8000",
        language="powershell",
    )
    st.markdown("**3 · Choose the backend URL inside the app**")
    st.markdown(
        c.defs(
            [
                ("Android emulator", "http://10.0.2.2:8000 (host machine)"),
                ("USB phone with adb reverse", "http://127.0.0.1:8000"),
                ("Deployed backend", "https://your-host.example (required)"),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "USB phone: run `adb reverse tcp:8000 tcp:8000` first. The emulator "
        "default already points at 10.0.2.2, which is the host loopback."
    )


def render(go) -> None:
    st.markdown(
        c.page_intro(
            "Android companion",
            "Protection in the moment you receive the message",
            "Share a suspicious SMS from Android to CyberScamDetection, review the "
            "text, then run the on-device rules without a network or opt in to the "
            "same hosted model result as the website — with no inbox access and no "
            "background monitoring.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        c.pipeline(
            [
                ("Receive SMS", "A message arrives in your SMS app"),
                ("Select", "You choose the suspicious message"),
                ("Share", "Android share sheet → CyberScamDetection"),
                ("Review", "The text appears in the app for you to edit"),
                ("Analyze", "Local rules run on the phone; hosted analysis needs a tap and consent"),
                ("Guidance", "Result, rules and safety steps appear"),
            ]
        ),
        unsafe_allow_html=True,
    )

    visual, copy = st.columns([1, 1.5], gap="large")
    with visual:
        st.markdown(
            c.phone_figure(
                "Illustration of the app's result screen — not a screenshot. A real "
                "Android 11 emulator run produced the result shown in this drawing.",
                badge="Illustration · not a screenshot",
            ),
            unsafe_allow_html=True,
        )
    with copy:
        st.markdown(
            c.section_header(
                "Workflow",
                "Share & Analyze, under your control",
                "The app never reads your inbox. Android only passes the single message you explicitly share.",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            c.callout(
                "What the app does",
                "Receives a shared text/plain message, lets you review or edit it, "
                "sends it to the backend you configure, and renders the model "
                "result, independent rule indicators and awareness guidance.",
                "good",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            c.callout(
                "What the app does not do",
                "No SMS-inbox permission, no background scanning, no automatic link "
                "opening, no message persistence, no analytics and no hidden "
                "processing. Closing the app discards the text.",
                "warn",
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            c.callout(
                "Why the backend exists",
                "The phone never bundles the model. It asks a FastAPI service that "
                "calls the same shared analysis code as this website, so both "
                "interfaces return the same decision for the same text.",
                "",
            ),
            unsafe_allow_html=True,
        )

    st.markdown(
        c.section_header(
            "Verified behaviour",
            "What was actually tested",
            "Evidence is limited to what was run. Anything not exercised is labelled as such.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        c.defs(
            [
                ("Debug APK", "Built and signed · v2 + v3 signature verified"),
                ("Android 11 emulator", "Install, share intent, analyze, stale-result clearing"),
                ("Offline behaviour", "Friendly error, no stale result, no crash"),
                ("Recovery", "Backend restart → analysis works again"),
                ("Physical phone", "Not tested — emulator only"),
                ("Public HTTPS backend", "Not deployed by this project"),
                ("Signed release APK", "Not produced; debug build only"),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.caption(
        "Observed on the emulator: “Likely spam”, “Model flag: FLAGGED”, the model "
        "signal, rule indicators and guidance. With the backend stopped: “Could "
        "not reach the analysis service. Check the backend URL and your connection.”"
    )

    _apk_block()
    _install_block()

    st.markdown(
        c.section_header(
            "Security posture",
            "Minimal permissions and no silent collection",
            "The manifest requests only network access. Cleartext HTTP is restricted to loopback/emulator hosts.",
        ),
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(
            c.callout(
                "Permissions",
                "Only android.permission.INTERNET. There is no READ_SMS, RECEIVE_SMS, "
                "contacts, storage or location permission. Backup is disabled.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            c.callout(
                "Transport and data",
                "TLS verification is never disabled. Plain HTTP is accepted only for "
                "10.0.2.2, 127.0.0.1 and localhost; every other host must use HTTPS. "
                "Message text is not logged or written to storage.",
                "good",
            ),
            unsafe_allow_html=True,
        )
    st.caption(
        f"Android companion for CyberScamDetection v{__version__} · debug build · "
        "educational prototype, not a security product."
    )
