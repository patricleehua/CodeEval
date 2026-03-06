"""Pytest scanner — runs tests and captures JSON report."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class PytestScanner(Scanner):
    """Run pytest with JSON reporting."""

    @property
    def name(self) -> str:
        return "pytest"

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            report_path = tmp.name

        cmd = [
            sys.executable, "-m", "pytest",
            "--json-report",
            f"--json-report-file={report_path}",
            "-q",
        ]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(project_root),
                timeout=180,
            )
        except subprocess.TimeoutExpired:
            return RawResult(source=self.name, data=None, exit_code=-1, timed_out=True)
        except FileNotFoundError:
            return RawResult(source=self.name, data={"error": "pytest not installed"}, exit_code=-1)

        # Try to read the JSON report file
        data = None
        try:
            with open(report_path, encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Fall back to stderr/stdout
            data = {"stdout": proc.stdout, "stderr": proc.stderr}

        return RawResult(source=self.name, data=data, exit_code=proc.returncode)

    def get_command(self) -> list[str]:
        return [
            "python", "-m", "pytest",
            "--json-report",
            "--json-report-file=/output/test_results.json",
            "-q",
        ]
