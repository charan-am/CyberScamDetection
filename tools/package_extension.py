"""Build deterministic install-only release packages for the Download Centre.

Outputs (all under web/public/downloads/):
  cyberguardian-chrome.zip    Chromium Manifest V3 build
  cyberguardian-edge.zip      Same Chromium build (Edge)
  cyberguardian-brave.zip     Same Chromium build (Brave)
  cyberguardian-firefox.zip   Firefox Manifest V3 build (event page + gecko id)
  cyberguardian-android.apk   Debug APK copied from the Android build output
  release.json                Version, byte sizes and SHA-256 checksums
  SHA256SUMS.txt              Checksum list for manual verification

Only install files are included. Tests, signing keys, environment files and
development tooling are never packaged.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import os
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "browser-extension"
OUT = ROOT / "web" / "public" / "downloads"
APK = (
    ROOT
    / "android"
    / "build"
    / "outputs"
    / "apk"
    / "debug"
    / "CyberScamDetection-debug.apk"
)
FILES = (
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
)
FORBIDDEN_PARTS = ("tests/", "node_modules", ".git", ".env", ".map", ".pem", ".key")
CHROMIUM_TARGETS = (
    ("chrome", "cyberguardian-chrome.zip"),
    ("edge", "cyberguardian-edge.zip"),
    ("brave", "cyberguardian-brave.zip"),
)
FIREFOX_TARGET = ("firefox", "cyberguardian-firefox.zip", "manifest.firefox.json")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_zip(path: Path, manifest_name: str, version: str, *, store: bool = False) -> None:
    with ZipFile(path, "w") as archive:
        for name in FILES:
            source = manifest_name if name == "manifest.json" else name
            data = (EXT / source).read_bytes()
            if store and name == "manifest.json":
                manifest = json.loads(data)
                manifest.pop("key", None)  # Store assigns its own identity.
                data = json.dumps(manifest, indent=2).encode()
            if not name.endswith(".png"):
                data = data.replace(b"\r\n", b"\n")
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    with ZipFile(path) as archive:
        assert archive.testzip() is None, f"corrupt zip: {path}"
        names = tuple(archive.namelist())
        assert names == FILES, names
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["version"] == version, manifest["version"]
        assert manifest["manifest_version"] == 3
        for name in names:
            assert not any(part in name for part in FORBIDDEN_PARTS), name


def package() -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads((EXT / "manifest.json").read_text("utf8"))["version"]
    for module in ("analyzer.mjs", "assistant-kb.mjs"):
        (OUT / module).write_bytes((EXT / module).read_bytes().replace(b"\r\n", b"\n"))
    artifacts: dict[str, dict[str, object]] = {}

    for key, filename in CHROMIUM_TARGETS:
        path = OUT / filename
        build_zip(path, "manifest.json", version)
        artifacts[key] = {
            "file": filename,
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }

    key, filename, manifest_name = FIREFOX_TARGET
    path = OUT / filename
    build_zip(path, manifest_name, version)
    artifacts[key] = {
        "file": filename,
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }

    if not APK.exists():
        raise SystemExit(
            f"Debug APK not found at {APK}. Run android\\build_apk.ps1 first."
        )
    sdk = Path(os.getenv("ANDROID_SDK_ROOT") or os.getenv("ANDROID_HOME")
               or Path.home() / "AppData/Local/Android/Sdk")
    tools = sdk / "build-tools/35.0.0"
    subprocess.run([str(tools / "apksigner.bat"), "verify", str(APK)], check=True)
    badging = subprocess.check_output([tools / "aapt2.exe", "dump", "badging", APK])
    package_line = badging.splitlines()[0].decode()
    if ("name='com.charanam.cyberscamdetection'" not in package_line
            or "versionName='4.0.0'" not in package_line or "versionCode='8'" not in package_line):
        raise SystemExit("APK identity/version mismatch; rebuild before publishing")
    apk_out = OUT / "cyberguardian-android.apk"
    shutil.copyfile(APK, apk_out)
    artifacts["android"] = {
        "version": "4.0.0",
        "file": apk_out.name,
        "bytes": apk_out.stat().st_size,
        "sha256": sha256_file(apk_out),
    }

    release = {
        "version": version,
        "releaseLabel": "Developer Preview - manual installation, not in a store",
        "artifacts": artifacts,
    }
    (OUT / "release.json").write_text(
        json.dumps(release, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )
    checksums = "\n".join(
        f"{entry['sha256']}  {entry['file']}"
        for entry in sorted(artifacts.values(), key=lambda item: str(item["file"]))
    )
    (OUT / "SHA256SUMS.txt").write_text(checksums + "\n", encoding="utf8")

    for key in sorted(artifacts):
        entry = artifacts[key]
        print(f"{key:8s} {entry['file']} {entry['bytes']} bytes sha256={entry['sha256']}")
    print(f"release.json and SHA256SUMS.txt written to {OUT}")
    return OUT / "release.json"


if __name__ == "__main__":
    package()
