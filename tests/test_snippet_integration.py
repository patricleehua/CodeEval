"""Integration tests for snippet CLI and runner."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest


class TestSnippetCLIIntegration:
    """End-to-end tests for `code-eval snippet`."""

    def test_clean_python_snippet(self):
        """Clean code should produce score >= 90 and no issues."""
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet",
             "-c", "def add(a, b): return a + b", "--lang", "python"],
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["language"] == "python"
        assert data["score"] >= 90.0
        assert data["issues_count"] == 0

    def test_problematic_python_snippet(self, tmp_path):
        """Code with issues should produce lower score and non-zero exit."""
        code = (
            "import os\n"
            "import subprocess\n\n"
            "def run_cmd(cmd):\n"
            "    exec(cmd)\n"
            "    subprocess.call(cmd, shell=True)\n"
        )
        snippet_file = tmp_path / "bad.py"
        snippet_file.write_text(code, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet",
             "--file", str(snippet_file)],
            capture_output=True, text=True, timeout=30,
        )
        # Should exit 1 due to critical/high issues
        assert result.returncode == 1
        data = json.loads(result.stdout)
        assert data["issues_count"] > 0
        assert data["score"] < 95.0
        summary = data["severity_summary"]
        assert summary["critical"] + summary["high"] > 0

    def test_output_to_file(self, tmp_path):
        """--output flag should write result to file."""
        out_file = tmp_path / "result.json"
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet",
             "-c", "x = 1", "--lang", "python", "--output", str(out_file)],
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode == 0
        assert out_file.exists()
        data = json.loads(out_file.read_text())
        assert data["language"] == "python"

    def test_no_input_error(self):
        """Neither -c nor --file should exit with code 2."""
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet", "--lang", "python"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 2

    def test_unsupported_lang_error(self):
        """Unsupported language should exit with code 1."""
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet",
             "-c", "x = 1", "--lang", "rust"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 1

    def test_no_lang_no_extension_error(self):
        """Cannot determine language should exit with code 1."""
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "snippet",
             "-c", "x = 1"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 1


class TestEvalCLIRegression:
    """Verify existing eval command still works after CLI restructure."""

    def test_eval_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "eval", "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 0
        assert "--targets" in result.stdout
        assert "--git-diff" in result.stdout
        assert "--config" in result.stdout

    def test_group_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "code_eval.cli", "--help"],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 0
        assert "eval" in result.stdout
        assert "snippet" in result.stdout
