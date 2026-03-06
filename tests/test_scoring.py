"""Unit tests for the scoring engine."""

from __future__ import annotations

from code_eval.config import Config
from code_eval.schemas.issue import Issue, IssueType, Severity
from code_eval.schemas.metrics import Metrics
from code_eval.scoring.engine import ScoreEngine


def _make_issue(
    type: IssueType = IssueType.LINT,
    severity: Severity = Severity.MEDIUM,
    in_diff: bool = True,
) -> Issue:
    return Issue(
        id="TEST-001",
        type=type,
        severity=severity,
        source="test",
        file="test.py",
        message="test issue",
        in_diff=in_diff,
    )


class TestCorrectnessScoring:
    def test_all_pass(self):
        m = Metrics(tests_total=20, tests_passed=20)
        scores = ScoreEngine().compute(m, [])
        assert scores.correctness.value == 1.0

    def test_some_fail(self):
        m = Metrics(tests_total=20, tests_passed=17)
        scores = ScoreEngine().compute(m, [])
        assert scores.correctness.value == 0.85

    def test_no_tests(self):
        m = Metrics(tests_total=0, tests_passed=0)
        scores = ScoreEngine().compute(m, [])
        assert scores.correctness.value == 0.5
        assert "No tests" in scores.correctness.detail

    def test_install_failure(self):
        m = Metrics(tests_total=5, tests_passed=0, tests_error=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.correctness.value == 0.0


class TestQualityScoring:
    def test_no_lint_issues(self):
        m = Metrics()
        scores = ScoreEngine().compute(m, [])
        assert scores.quality.value == 1.0

    def test_in_diff_deduction(self):
        m = Metrics()
        issues = [_make_issue(type=IssueType.LINT, in_diff=True) for _ in range(10)]
        scores = ScoreEngine().compute(m, issues)
        # 10 * 0.02 = 0.20 deduction → 0.80
        assert scores.quality.value == 0.80

    def test_out_of_diff_reduced_weight(self):
        m = Metrics()
        issues = [_make_issue(type=IssueType.LINT, in_diff=False) for _ in range(10)]
        scores = ScoreEngine().compute(m, issues)
        # 10 * 0.002 = 0.02 deduction → 0.98
        assert scores.quality.value == 0.98

    def test_clamp_at_zero(self):
        m = Metrics()
        issues = [_make_issue(type=IssueType.LINT, in_diff=True) for _ in range(100)]
        scores = ScoreEngine().compute(m, issues)
        assert scores.quality.value == 0.0


class TestSecurityScoring:
    def test_no_security_issues(self):
        m = Metrics()
        scores = ScoreEngine().compute(m, [])
        assert scores.security.value == 1.0

    def test_critical_deduction(self):
        m = Metrics()
        issues = [_make_issue(type=IssueType.SECURITY, severity=Severity.CRITICAL)]
        scores = ScoreEngine().compute(m, issues)
        assert scores.security.value == 0.7  # 1.0 - 0.30

    def test_clamp_at_zero(self):
        m = Metrics()
        issues = [_make_issue(type=IssueType.SECURITY, severity=Severity.CRITICAL) for _ in range(5)]
        scores = ScoreEngine().compute(m, issues)
        assert scores.security.value == 0.0


class TestMaintainabilityScoring:
    def test_low_complexity(self):
        m = Metrics(avg_complexity=3.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.maintainability.value == 1.0

    def test_moderate_complexity(self):
        m = Metrics(avg_complexity=10.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.maintainability.value == 0.75

    def test_high_complexity(self):
        m = Metrics(avg_complexity=20.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.maintainability.value == 0.25

    def test_very_high_complexity(self):
        m = Metrics(avg_complexity=30.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.maintainability.value == 0.0

    def test_no_functions(self):
        m = Metrics(avg_complexity=0.0, files_evaluated=0)
        scores = ScoreEngine().compute(m, [])
        assert scores.maintainability.value == 0.8


class TestOverallScore:
    def test_perfect_score(self):
        m = Metrics(tests_total=10, tests_passed=10, avg_complexity=3.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        assert scores.overall == 1.0

    def test_weighted_sum(self):
        m = Metrics(tests_total=10, tests_passed=10, avg_complexity=3.0, files_evaluated=5)
        scores = ScoreEngine().compute(m, [])
        # All dimensions = 1.0, overall = 1.0
        expected = round(1.0 * 0.40 + 1.0 * 0.25 + 1.0 * 0.20 + 1.0 * 0.15, 2)
        assert scores.overall == expected
