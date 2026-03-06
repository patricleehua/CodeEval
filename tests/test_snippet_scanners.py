"""Unit tests for snippet scanner selection."""

from __future__ import annotations

import pytest

from code_eval.snippet.scanners import get_snippet_scanners


class TestGetSnippetScanners:
    """Tests for get_snippet_scanners()."""

    def test_python_scanners(self):
        scanners = get_snippet_scanners("python")
        names = [s.name for s in scanners]
        assert "ruff" in names
        assert "bandit" in names
        assert "radon" in names
        assert "pytest" not in names
        assert "pip-audit" not in names

    def test_java_scanners(self):
        scanners = get_snippet_scanners("java")
        names = [s.name for s in scanners]
        assert "java-lint" in names
        assert "java-security" in names
        assert "java-complexity" in names
        assert "maven-test" not in names

    def test_python_returns_three(self):
        assert len(get_snippet_scanners("python")) == 3

    def test_java_returns_three(self):
        assert len(get_snippet_scanners("java")) == 3

    def test_unsupported_raises(self):
        with pytest.raises(ValueError, match="Unsupported language"):
            get_snippet_scanners("rust")

    def test_case_insensitive(self):
        scanners = get_snippet_scanners("Python")
        names = [s.name for s in scanners]
        assert "ruff" in names
