"""Hussaini Production Studio modular DSP, Makharij & Lyria 4 co-production package."""

from pathlib import Path


def get_skill_version() -> str:
    """Read the canonical skill version from the root VERSION file."""
    version_file = Path(__file__).resolve().parent.parent / "VERSION"
    if version_file.is_file():
        return version_file.read_text(encoding="utf-8").strip()
    return "V84.0 HUSSEINI-LIVING-MAJLIS-ARCHITECTURE"


SKILL_VERSION = get_skill_version()

__all__ = ["SKILL_VERSION", "get_skill_version"]
