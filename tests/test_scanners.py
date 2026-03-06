"""Unit tests for scanners — mock subprocess calls and verify behavior."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from code_eval.scanners.pytest_scanner import PytestScanner
from code_eval.scanners.ruff_scanner import RuffScanner
from code_eval.scanners.bandit_scanner import BanditScanner
from code_eval.scanners.radon_scanner import RadonScanner
from code_eval.scanners.pip_audit_scanner import PipAuditScanner


class TestPytestScanner:
    def test_name(self):
        assert PytestScanner().name == "pytest"

    def test_get_command(self):
        cmd = PytestScanner().get_command()
        assert "--json-report" in cmd

    @patch("code_eval.scanners.pytest_scanner.subprocess.run")
    def test_timeout(self, mock_run):
        import subprocess as sp
        mock_run.side_effect = sp.TimeoutExpired(cmd="pytest", timeout=180)
        result = PytestScanner().run(Path("/tmp/project"))
        assert result.timed_out is True

    @patch("code_eval.scanners.pytest_scanner.subprocess.run")
    def test_not_installed(self, mock_run):
        mock_run.side_effect = FileNotFoundError
        result = PytestScanner().run(Path("/tmp/project"))
        assert result.exit_code == -1


class TestRuffScanner:
    def test_name(self):
        assert RuffScanner().name == "ruff"

    @patch("code_eval.scanners.ruff_scanner.subprocess.run")
    def test_success(self, mock_run):
        mock_run.return_value = MagicMock(
            stdout=json.dumps([{"code": "F401", "message": "unused import"}]),
            stderr="",
            returncode=1,
        )
        result = RuffScanner().run(Path("/tmp/project"))
        assert isinstance(result.data, list)
        assert result.data[0]["code"] == "F401"


class TestBanditScanner:
    def test_name(self):
        assert BanditScanner().name == "bandit"

    @patch("code_eval.scanners.bandit_scanner.subprocess.run")
    def test_no_issues(self, mock_run):
        mock_run.return_value = MagicMock(
            stdout=json.dumps({"results": []}),
            stderr="",
            returncode=0,
        )
        result = BanditScanner().run(Path("/tmp/project"))
        assert result.data["results"] == []


class TestRadonScanner:
    def test_name(self):
        assert RadonScanner().name == "radon"

    def test_get_command(self):
        cmd = RadonScanner().get_command()
        assert "cc" in cmd
        assert "-j" in cmd


class TestPipAuditScanner:
    def test_name(self):
        assert PipAuditScanner().name == "pip-audit"

    @patch("code_eval.scanners.pip_audit_scanner.subprocess.run")
    def test_timeout(self, mock_run):
        import subprocess as sp
        mock_run.side_effect = sp.TimeoutExpired(cmd="pip-audit", timeout=60)
        result = PipAuditScanner().run(Path("/tmp/project"))
        assert result.timed_out is True
