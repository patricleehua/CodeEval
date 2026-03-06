"""Ruff scanner — lint analysis."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class RuffScanner(Scanner):
    """Run ruff check with JSON output."""

    @property
    def name(self) -> str:
        return "ruff"

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        cmd = [sys.executable, "-m", "ruff", "check", "--output-format", "json", "."]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(project_root),
                timeout=30,
            )
        except subprocess.TimeoutExpired:
            return RawResult(source=self.name, data=None, exit_code=-1, timed_out=True)
        except FileNotFoundError:
            return RawResult(source=self.name, data={"error": "ruff not installed"}, exit_code=-1)

        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            data = {"stdout": proc.stdout, "stderr": proc.stderr}

        return RawResult(source=self.name, data=data, exit_code=proc.returncode)

    def get_command(self) -> list[str]:
        return ["ruff", "check", "--output-format", "json", "."]
