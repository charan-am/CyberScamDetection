"""Regenerate the self-contained Vercel API service in ``api/``.

Vercel builds the API service from its own root directory. Files outside that
root are not available at build time, so the deployed service keeps a byte-for-byte
copy of the Python package, the model artifact, the content bundle and the
evaluation report. This script is the only supported way to update that copy.

Run from the repository root:

    python tools/sync_vercel_api.py

``tests/integration/test_vercel_bundle.py`` fails if the copies drift from the
canonical sources, so a forgotten sync is caught locally before a deployment.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "api"

COPIES = (
    ("src/scamdetector", "api/src/scamdetector"),
    ("models/scam_clf.joblib", "api/models/scam_clf.joblib"),
    ("models/scam_clf.joblib.sha256", "api/models/scam_clf.joblib.sha256"),
    ("reports/metrics.json", "api/reports/metrics.json"),
    ("content/awareness_en.json", "api/content/awareness_en.json"),
    ("content/awareness_kn.json", "api/content/awareness_kn.json"),
    ("content/reporting.json", "api/content/reporting.json"),
)


def _ignore(directory: str, names: list[str]) -> set[str]:
    return {name for name in names if name == "__pycache__" or name.endswith(".pyc")}


def sync() -> list[str]:
    """Copy every runtime file and return the paths written."""
    written: list[str] = []
    for source_rel, dest_rel in COPIES:
        source = ROOT / source_rel
        target = ROOT / dest_rel
        if not source.exists():
            raise SystemExit(f"Missing source file: {source_rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target, ignore=_ignore)
        else:
            shutil.copy2(source, target)
        written.append(dest_rel)
    return written


if __name__ == "__main__":
    for path in sync():
        print(f"updated {path}")
