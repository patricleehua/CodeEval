"""Unit tests for report generation (JSON schema and summary format)."""

from __future__ import annotations

import json

from code_eval.reporting.json_report import build_report, write_report
from code_eval.reporting.summary import generate_summary
from code_eval.schemas.evaluation import (
    EvalSummary,
    EvaluationReport,
    ScoreDimension,
    Scores,
    TargetResult,
)
from code_eval.schemas.issue import Issue, IssueType, Severity
from code_eval.schemas.metrics import Metrics


def _make_result(
    target: str = "/tmp/project",
    overall: float = 0.85,
    error: str | None = None,
) -> TargetResult:
    if error:
        return TargetResult(
            target=target,
            language="python",
            duration_seconds=1.0,
            error=error,
        )
    return TargetResult(
        target=target,
        language="python",
        duration_seconds=1.0,
        scores=Scores(
            correctness=ScoreDimension(value=0.9, weight=0.4, detail="9/10 tests passed"),
            quality=ScoreDimension(value=0.8, weight=0.25, detail="10 lint issues in diff"),
            security=ScoreDimension(value=1.0, weight=0.2, detail="No security issues"),
            maintainability=ScoreDimension(value=0.7, weight=0.15, detail="Average complexity: 8.0"),
            overall=overall,
        ),
        metrics=Metrics(tests_total=10, tests_passed=9, files_evaluated=5),
        issues=[
            Issue(
                id="ISSUE-001",
                type=IssueType.LINT,
                severity=Severity.MEDIUM,
                source="ruff",
                file="src/auth.py",
                line=10,
                message="Line too long",
                in_diff=True,
            )
        ],
    )


class TestBuildReport:
    def test_basic_report(self):
        results = [_make_result("/tmp/a", 0.85), _make_result("/tmp/b", 0.70)]
        report = build_report(results, total_duration=5.0)

        assert report.meta["total_targets"] == 2
        assert report.meta["total_duration_seconds"] == 5.0
        assert len(report.results) == 2
        assert report.summary.avg_overall_score > 0
        assert report.summary.targets_passed == 2  # both >= 0.6

    def test_failed_target(self):
        results = [
            _make_result("/tmp/a", 0.85),
            _make_result("/tmp/b", error="Crash!"),
        ]
        report = build_report(results, total_duration=3.0)

        assert report.summary.targets_passed == 1
        assert report.summary.targets_failed == 1

    def test_empty_results(self):
        report = build_report([], total_duration=0.0)
        assert report.summary.avg_overall_score == 0.0
        assert report.summary.total_issues == 0

    def test_json_serialization(self):
        results = [_make_result()]
        report = build_report(results, total_duration=1.0)
        json_str = report.model_dump_json(indent=2)
        parsed = json.loads(json_str)
        assert "meta" in parsed
        assert "results" in parsed
        assert "summary" in parsed


class TestWriteReport:
    def test_write_to_file(self, tmp_path):
        results = [_make_result()]
        report = build_report(results, total_duration=1.0)
        output = tmp_path / "evaluation.json"
        write_report(report, str(output))

        assert output.exists()
        data = json.loads(output.read_text())
        assert "meta" in data


class TestMarkdownSummary:
    def test_summary_content(self):
        results = [_make_result("/tmp/project_a", 0.85)]
        report = build_report(results, total_duration=1.0)
        md = generate_summary(report)

        assert "Evaluation Summary" in md
        assert "project_a" in md
        assert "Pass" in md

    def test_summary_with_critical_issues(self):
        result = _make_result("/tmp/project_a", 0.85)
        result.issues.append(Issue(
            id="ISSUE-002",
            type=IssueType.SECURITY,
            severity=Severity.CRITICAL,
            source="bandit",
            file="src/config.py",
            line=42,
            message="Hardcoded password",
            in_diff=True,
        ))
        report = build_report([result], total_duration=1.0)
        md = generate_summary(report)

        assert "Critical Issues" in md
        assert "Hardcoded password" in md
