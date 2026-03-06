"""Unit tests for all extractors with sample JSON fixtures."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.pytest_extractor import PytestExtractor
from code_eval.extractors.ruff_extractor import RuffExtractor
from code_eval.extractors.bandit_extractor import BanditExtractor
from code_eval.extractors.radon_extractor import RadonExtractor
from code_eval.extractors.pip_audit_extractor import PipAuditExtractor
from code_eval.schemas.issue import IssueType, Severity


class TestPytestExtractor:
    def test_all_pass(self):
        raw = RawResult(source="pytest", data={"tests": [{"outcome": "passed", "nodeid": "test_a.py::test_ok"}]})
        issues = PytestExtractor().extract(raw)
        assert issues == []

    def test_failure(self):
        raw = RawResult(source="pytest", data={
            "tests": [{
                "outcome": "failed",
                "nodeid": "test_a.py::test_fail",
                "lineno": 10,
                "call": {"longrepr": "AssertionError: expected 1, got 2"},
            }]
        })
        issues = PytestExtractor().extract(raw)
        assert len(issues) == 1
        assert issues[0].severity == Severity.CRITICAL
        assert issues[0].type == IssueType.TEST_FAILURE

    def test_collection_error(self):
        raw = RawResult(source="pytest", data={
            "collectors": [{"result": "error", "longrepr": "ImportError", "nodeid": "test_broken.py"}],
            "tests": [],
        })
        issues = PytestExtractor().extract(raw)
        assert len(issues) == 1
        assert issues[0].severity == Severity.CRITICAL

    def test_empty_data(self):
        raw = RawResult(source="pytest", data=None)
        issues = PytestExtractor().extract(raw)
        assert issues == []


class TestRuffExtractor:
    def test_violations(self):
        raw = RawResult(source="ruff", data=[
            {"code": "F401", "message": "unused import", "filename": "src/auth.py",
             "location": {"row": 1, "column": 1}, "end_location": {"row": 1}},
            {"code": "E501", "message": "line too long", "filename": "src/auth.py",
             "location": {"row": 5, "column": 80}, "end_location": {"row": 5}},
        ])
        issues = RuffExtractor().extract(raw)
        assert len(issues) == 2
        assert issues[0].severity == Severity.HIGH  # F prefix
        assert issues[1].severity == Severity.MEDIUM  # E prefix

    def test_no_violations(self):
        raw = RawResult(source="ruff", data=[])
        issues = RuffExtractor().extract(raw)
        assert issues == []

    def test_malformed_input(self):
        raw = RawResult(source="ruff", data="not a list")
        issues = RuffExtractor().extract(raw)
        assert issues == []


class TestBanditExtractor:
    def test_security_issues(self):
        raw = RawResult(source="bandit", data={
            "results": [{
                "issue_severity": "HIGH",
                "issue_text": "Hardcoded password",
                "filename": "src/config.py",
                "line_number": 42,
                "line_range": [42, 43],
                "test_id": "B105",
                "code": "password = 'secret'",
            }]
        })
        issues = BanditExtractor().extract(raw)
        assert len(issues) == 1
        assert issues[0].severity == Severity.CRITICAL  # bandit HIGH → critical
        assert issues[0].type == IssueType.SECURITY

    def test_no_issues(self):
        raw = RawResult(source="bandit", data={"results": []})
        issues = BanditExtractor().extract(raw)
        assert issues == []


class TestRadonExtractor:
    def test_high_complexity(self):
        raw = RawResult(source="radon", data={
            "src/auth.py": [
                {"name": "login", "complexity": 15, "lineno": 10, "endline": 40},
                {"name": "simple", "complexity": 3, "lineno": 50, "endline": 55},
            ]
        })
        issues = RadonExtractor().extract(raw)
        assert len(issues) == 1  # only CC > 10
        assert issues[0].severity == Severity.HIGH
        assert "login" in issues[0].message

    def test_very_high_complexity(self):
        raw = RawResult(source="radon", data={
            "src/monster.py": [
                {"name": "do_everything", "complexity": 25, "lineno": 1, "endline": 200},
            ]
        })
        issues = RadonExtractor().extract(raw)
        assert len(issues) == 1
        assert issues[0].severity == Severity.CRITICAL

    def test_no_complex_functions(self):
        raw = RawResult(source="radon", data={
            "src/simple.py": [
                {"name": "hello", "complexity": 1, "lineno": 1, "endline": 3},
            ]
        })
        issues = RadonExtractor().extract(raw)
        assert issues == []


class TestPipAuditExtractor:
    def test_vuln_found(self):
        raw = RawResult(source="pip-audit", data={
            "dependencies": [{
                "name": "requests",
                "version": "2.25.0",
                "vulns": [{"id": "CVE-2023-1234", "fix_versions": ["2.31.0"], "description": "Bad stuff"}],
            }]
        })
        issues = PipAuditExtractor().extract(raw)
        assert len(issues) == 1
        assert issues[0].severity == Severity.HIGH
        assert issues[0].type == IssueType.DEPENDENCY

    def test_no_vulns(self):
        raw = RawResult(source="pip-audit", data={
            "dependencies": [{"name": "click", "version": "8.1.0", "vulns": []}]
        })
        issues = PipAuditExtractor().extract(raw)
        assert issues == []

    def test_empty_data(self):
        raw = RawResult(source="pip-audit", data=None)
        issues = PipAuditExtractor().extract(raw)
        assert issues == []
