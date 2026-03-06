"""Python language adapter — wires up Python-specific scanners."""

from __future__ import annotations

from pathlib import Path

from code_eval.adapters.base import LanguageAdapter
from code_eval.scanners.base import Scanner
from code_eval.scanners.pytest_scanner import PytestScanner
from code_eval.scanners.ruff_scanner import RuffScanner
from code_eval.scanners.bandit_scanner import BanditScanner
from code_eval.scanners.radon_scanner import RadonScanner
from code_eval.scanners.pip_audit_scanner import PipAuditScanner


class PythonAdapter(LanguageAdapter):
    """Concrete adapter for Python projects."""

    _MARKERS = ["pyproject.toml", "setup.py", "requirements.txt", "setup.cfg", "Pipfile"]

    def detect(self, project_root: Path) -> bool:
        return any((project_root / m).exists() for m in self._MARKERS)

    def get_scanners(self) -> list[Scanner]:
        return [
            PytestScanner(),
            RuffScanner(),
            BanditScanner(),
            RadonScanner(),
            PipAuditScanner(),
        ]

    def get_test_runner(self) -> Scanner:
        return PytestScanner()

    def get_sandbox_image(self) -> str:
        return "code-eval-python:latest"

    def get_install_command(self) -> str:
        return "pip install -e ."
