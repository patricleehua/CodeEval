"""Multi-dimensional scoring engine."""

from __future__ import annotations

from code_eval.config import Config
from code_eval.schemas.evaluation import ScoreDimension, Scores
from code_eval.schemas.issue import Issue, IssueType, Severity
from code_eval.schemas.metrics import Metrics


# Severity-based deductions for security scoring
_SECURITY_DEDUCTIONS: dict[Severity, float] = {
    Severity.CRITICAL: 0.30,
    Severity.HIGH: 0.15,
    Severity.MEDIUM: 0.05,
    Severity.LOW: 0.02,
    Severity.INFO: 0.0,
}


class ScoreEngine:
    """Compute multi-dimensional scores from metrics and issues."""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()

    def compute(self, metrics: Metrics, issues: list[Issue]) -> Scores:
        """Compute all scoring dimensions and the overall weighted score."""
        weights = self.config.get_weights()

        correctness = self._correctness(metrics, issues)
        quality = self._quality(metrics, issues)
        security = self._security(issues)
        maintainability = self._maintainability(metrics)

        overall = (
            correctness.value * weights["correctness"]
            + quality.value * weights["quality"]
            + security.value * weights["security"]
            + maintainability.value * weights["maintainability"]
        )
        overall = round(min(1.0, max(0.0, overall)), 2)

        return Scores(
            correctness=ScoreDimension(value=correctness.value, weight=weights["correctness"], detail=correctness.detail),
            quality=ScoreDimension(value=quality.value, weight=weights["quality"], detail=quality.detail),
            security=ScoreDimension(value=security.value, weight=weights["security"], detail=security.detail),
            maintainability=ScoreDimension(value=maintainability.value, weight=weights["maintainability"], detail=maintainability.detail),
            overall=overall,
        )

    # ---- Dimension computations ----

    def _correctness(self, metrics: Metrics, issues: list[Issue]) -> ScoreDimension:
        """Correctness = tests_passed / tests_total."""
        for issue in issues:
            if issue.type == IssueType.TEST_FAILURE and issue.rule == "COMPILATION_FAILED":
                return ScoreDimension(value=0.0, weight=0.0, detail="Compilation failed")
        if metrics.tests_total == 0:
            return ScoreDimension(value=0.5, weight=0.0, detail="No tests found")

        # Check for install failure (all tests errored)
        if metrics.tests_error == metrics.tests_total:
            return ScoreDimension(value=0.0, weight=0.0, detail="Install/collection failure")

        score = metrics.tests_passed / metrics.tests_total
        score = round(min(1.0, max(0.0, score)), 2)
        return ScoreDimension(
            value=score,
            weight=0.0,
            detail=f"{metrics.tests_passed}/{metrics.tests_total} tests passed",
        )

    def _quality(self, metrics: Metrics, issues: list[Issue]) -> ScoreDimension:
        """Quality: deduct per lint issue; in_diff issues at full weight, others at 10%."""
        lint_in_diff = 0
        lint_out_diff = 0
        for issue in issues:
            if issue.type == IssueType.LINT:
                if issue.in_diff:
                    lint_in_diff += 1
                else:
                    lint_out_diff += 1

        deduction = lint_in_diff * 0.02 + lint_out_diff * 0.002
        score = round(max(0.0, 1.0 - deduction), 2)

        detail_parts: list[str] = []
        if lint_in_diff:
            detail_parts.append(f"{lint_in_diff} lint issues in diff")
        if lint_out_diff:
            detail_parts.append(f"{lint_out_diff} outside diff")
        detail = ", ".join(detail_parts) if detail_parts else "No lint issues"

        return ScoreDimension(value=score, weight=0.0, detail=detail)

    def _security(self, issues: list[Issue]) -> ScoreDimension:
        """Security: severity-based deductions; in_diff at full weight, others at 10%."""
        total_deduction = 0.0
        counts: dict[str, int] = {}
        for issue in issues:
            if issue.type == IssueType.SECURITY:
                deduction = _SECURITY_DEDUCTIONS.get(issue.severity, 0.0)
                if not issue.in_diff:
                    deduction *= 0.1
                total_deduction += deduction
                sev_name = issue.severity.value
                counts[sev_name] = counts.get(sev_name, 0) + 1

        score = round(max(0.0, 1.0 - total_deduction), 2)

        if counts:
            parts = [f"{count} {sev}" for sev, count in sorted(counts.items())]
            detail = f"{', '.join(parts)} security issues"
        else:
            detail = "No security issues"

        return ScoreDimension(value=score, weight=0.0, detail=detail)

    def _maintainability(self, metrics: Metrics) -> ScoreDimension:
        """Maintainability from average cyclomatic complexity.

        CC <= 5 → 1.0
        CC 5-15 → linear 1.0-0.5
        CC 15-25 → linear 0.5-0.0
        CC > 25 → 0.0
        No functions → 0.8
        """
        cc = metrics.avg_complexity

        if metrics.files_evaluated == 0 and cc == 0.0:
            return ScoreDimension(value=0.8, weight=0.0, detail="No functions to analyze")

        if cc <= 5:
            score = 1.0
        elif cc <= 15:
            score = 1.0 - (cc - 5) * 0.05  # linear from 1.0 to 0.5
        elif cc <= 25:
            score = 0.5 - (cc - 15) * 0.05  # linear from 0.5 to 0.0
        else:
            score = 0.0

        score = round(max(0.0, min(1.0, score)), 2)
        return ScoreDimension(
            value=score,
            weight=0.0,
            detail=f"Average complexity: {cc:.1f}",
        )
