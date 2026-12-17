"""Checks that keep the Vercel deployment bundle honest and self-consistent.

Vercel builds the Python API from its own service root (`api/`), so the deployed
service carries a generated copy of the package, model, content and report. These
tests fail if that copy drifts from the canonical sources or if the deployment
configuration loses a required guard.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from scamdetector import config, engine

ROOT = Path(__file__).resolve().parents[2]


def _read(path: Path) -> bytes:
    return path.read_bytes()


def test_python_package_copy_matches_source() -> None:
    source = ROOT / "src" / "scamdetector"
    copy = ROOT / "api" / "src" / "scamdetector"
    source_files = {
        item.name: item
        for item in source.iterdir()
        if item.is_file() and item.suffix == ".py"
    }
    copy_files = {
        item.name: item
        for item in copy.iterdir()
        if item.is_file() and item.suffix == ".py"
    }
    assert set(copy_files) == set(source_files), (
        "api/src/scamdetector is out of date. Run: python tools/sync_vercel_api.py"
    )
    for name, original in source_files.items():
        assert _read(copy_files[name]) == _read(original), (
            f"api/src/scamdetector/{name} differs from src/scamdetector/{name}. "
            "Run: python tools/sync_vercel_api.py"
        )


@pytest.mark.parametrize(
    "relative",
    [
        "models/scam_clf.joblib",
        "models/scam_clf.joblib.sha256",
        "reports/metrics.json",
        "content/awareness_en.json",
        "content/awareness_kn.json",
        "content/reporting.json",
    ],
)
def test_api_artifacts_match_source(relative: str) -> None:
    assert _read(ROOT / "api" / relative) == _read(ROOT / relative), (
        f"api/{relative} is out of date. Run: python tools/sync_vercel_api.py"
    )


def test_model_artifact_unchanged() -> None:
    import hashlib

    digest = hashlib.sha256(config.MODEL_PATH.read_bytes()).hexdigest()
    assert digest == "e0b3ee1bf70c4e5aa6c3bf08c673d4161c8324f3c0f51e076c710c8a18987a3d"
    assert hashlib.sha256((ROOT / "api" / "models" / "scam_clf.joblib").read_bytes()).hexdigest() == digest


def test_api_requirements_are_slim() -> None:
    text = (ROOT / "api" / "requirements.txt").read_text(encoding="utf-8").lower()
    for excluded in (
        "streamlit",
        "pandas",
        "pyarrow",
        "opencv",
        "pytesseract",
        "playwright",
        "pytest",
        "altair",
        "pydeck",
    ):
        assert excluded not in text, f"{excluded} must not be installed in the Vercel API bundle"
    for required in ("fastapi==", "scikit-learn==1.9.1", "pillow==", "joblib=="):
        assert required in text


def test_vercel_configuration_uses_services_with_private_binding() -> None:
    data = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    services = data["services"]
    assert services["backend"]["root"] == "api/"
    assert services["backend"]["framework"] == "fastapi"
    assert services["backend"]["entrypoint"] == "index:app"
    assert services["frontend"]["root"] == "web/"
    assert services["frontend"]["framework"] == "nextjs"
    binding = services["frontend"]["bindings"][0]
    assert binding == {
        "type": "service",
        "service": "backend",
        "format": "url",
        "env": "BACKEND_URL",
    }
    rewrites = data["rewrites"]
    assert rewrites[0] == {"source": "/api/(.*)", "destination": {"service": "backend"}}
    assert rewrites[-1] == {"source": "/(.*)", "destination": {"service": "frontend"}}
    assert services["backend"]["functions"]["index.py"]["maxDuration"] <= 60
    headers = {item["key"]: item["value"] for item in data["headers"][0]["headers"]}
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"
    assert "Strict-Transport-Security" in headers


def test_excluded_material_is_not_in_vercel_upload() -> None:
    ignored = (ROOT / ".vercelignore").read_text(encoding="utf-8").splitlines()
    raw = [line.strip() for line in ignored if line.strip() and not line.startswith("#")]
    # Unanchored `app/` would also exclude the Next.js App Router directory
    # `web/app/`, which shipped a 404-only frontend on the first deployment.
    assert "/app/" in raw
    assert "app/" not in raw
    entries = {line.lstrip("/").rstrip("/") for line in raw}
    for required in ("tests", "data", "android", "verification", "notebooks", "docs", "app"):
        assert required in entries
    for forbidden in ("src", "models", "content", "reports", "api", "web"):
        assert forbidden not in entries


def test_web_metrics_match_report() -> None:
    report = json.loads((ROOT / "reports" / "metrics.json").read_text(encoding="utf-8"))["test"]
    source = (ROOT / "web" / "lib" / "metrics.ts").read_text(encoding="utf-8")
    for key in ("accuracy", "precision", "recall", "f1"):
        assert f"{key}: {report[key]!r}" in source, f"web metrics drifted for {key}"
    assert f"rows: {report['rows']!r}" in source


def test_web_proxy_does_not_expose_backend_or_cache() -> None:
    proxy = (ROOT / "web" / "app" / "pyapi" / "[...path]" / "route.ts").read_text(encoding="utf-8")
    assert "process.env.BACKEND_URL" in proxy
    assert '"Cache-Control": "no-store"' in proxy
    assert "AbortSignal.timeout" in proxy
    assert "redirect: \"manual\"" in proxy
    assert "MAX_BODY_BYTES" in proxy
    # The proxy must not become an open generic forwarder.
    assert "ALLOWED" in proxy and 'pattern: /^v3\\/scan$/' in proxy


def test_browser_ocr_assets_are_self_hosted() -> None:
    public = ROOT / "web" / "public" / "tesseract"
    assert (public / "worker.min.js").stat().st_size > 50_000
    assert (public / "lang" / "eng.traineddata.gz").stat().st_size > 1_000_000
    core = public / "core"
    for variant in ("lstm", "simd-lstm", "relaxedsimd-lstm"):
        assert (core / f"tesseract-core-{variant}.wasm.js").exists()
        assert (core / f"tesseract-core-{variant}.wasm").exists()
    console = (ROOT / "web" / "components" / "ScanConsole.tsx").read_text(encoding="utf-8")
    assert 'workerPath: "/tesseract/worker.min.js"' in console
    assert 'corePath: "/tesseract/core"' in console
    assert 'langPath: "/tesseract/lang"' in console


def test_browser_ocr_and_qr_pipeline_is_client_side() -> None:
    console = (ROOT / "web" / "components" / "ScanConsole.tsx").read_text(encoding="utf-8")
    assert 'from("tesseract.js")' in console or 'import("tesseract.js")' in console
    assert 'import("jsqr")' in console
    assert "scanQrPayload" in console
    api = (ROOT / "web" / "lib" / "api.ts").read_text(encoding="utf-8")
    assert '"/v3/qr-text"' in api
    # No form upload of images from the browser; OCR text is sent as chat text.
    assert '"/v3/ocr"' not in api and '"/v3/qr"' not in api


def test_qr_payload_analysis_parses_upi_without_opening() -> None:
    result = engine.analyze_qr_payload(
        "upi://pay?pa=reward.desk@upi&pn=Reward%20Department&am=4999&cu=INR",
        consent_reputation=False,
    )
    assert result.kind == "qr"
    assert result.qr is not None
    assert result.qr.payload_kind == "upi"
    assert result.qr.upi is not None
    assert result.qr.upi.payee_address == "reward.desk@upi"
    assert result.qr.upi.amount == "4999"
    assert result.model is None
    assert result.model_applicability == "not_applicable"


def test_qr_payload_validation() -> None:
    with pytest.raises(engine.InputValidationError):
        engine.analyze_qr_payload("   ", consent_reputation=False)
    with pytest.raises(engine.InputValidationError):
        engine.analyze_qr_payload("x" * (config.MAX_MESSAGE_CHARS + 1), consent_reputation=False)
    with pytest.raises(engine.InputValidationError):
        engine.analyze_qr_payload("upi://pay?pa=a@b", consent_reputation="yes")  # type: ignore[arg-type]


def test_version_bumped_everywhere_for_web_and_api() -> None:
    web = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))
    assert web["version"] == "4.0.0"
    manifest = json.loads((ROOT / "browser-extension" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "4.1.0"  # Browser preview has its own release cycle.
    python_version = re.search(
        r'version\s*=\s*"([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )
    assert python_version and python_version.group(1) == web["version"]
