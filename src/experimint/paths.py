"""Canonical filesystem paths for ExperiMint."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / "templates"
ARTIFACTS = ROOT / "artifacts"
REPORTS_DIR = ARTIFACTS / "reports"
DEFAULT_CONFIG = ROOT / "config.yaml"


def ensure_dirs() -> None:
    for path in (ARTIFACTS, REPORTS_DIR):
        path.mkdir(parents=True, exist_ok=True)
