"""Pip-audit scanner — dependency vulnerability check."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class PipAuditScanner(Scanner):
    """Run pip-audit for dependency vulnerabilities."""

    @property
    def name(self) -> str:
        return "pip-audit"

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        cmd = [sys.executable, "-m", "pip_audit", "--format", "json"]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(project_root),
                timeout=60,
            )
        except subprocess.TimeoutExpired:
            return RawResult(source=self.name, data=None, exit_code=-1, timed_out=True)
        except FileNotFoundError:
            return RawResult(source=self.name, data={"error": "pip-audit not installed"}, exit_code=-1)

        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            data = {"stdout": proc.stdout, "stderr": proc.stderr}

        return RawResult(source=self.name, data=data, exit_code=proc.returncode)

    def get_command(self) -> list[str]:
        return ["pip-audit", "--format", "json"]
