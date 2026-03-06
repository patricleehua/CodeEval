"""Language detection by examining project marker files."""

from __future__ import annotations

from pathlib import Path

# Mapping: language -> list of marker filenames
LANGUAGE_MARKERS: dict[str, list[str]] = {
    "python": ["pyproject.toml", "setup.py", "requirements.txt", "setup.cfg", "Pipfile"],
    "java": ["pom.xml"],
}


def detect_language(project_root: Path) -> str | None:
    """Return the detected language string, or None if unsupported.

    Checks for known marker files in *project_root*.
    """
    for language, markers in LANGUAGE_MARKERS.items():
        for marker in markers:
            if (project_root / marker).exists():
                return language
    return None
