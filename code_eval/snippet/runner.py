"""Snippet evaluation runner — orchestrates the full snippet pipeline."""

from __future__ import annotations

import time
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.extractors.bandit_extractor import BanditExtractor
from code_eval.extractors.radon_extractor import RadonExtractor
from code_eval.extractors.ruff_extractor import RuffExtractor
from code_eval.extractors.java_complexity_extractor import JavaComplexityExtractor
from code_eval.extractors.java_lint_extractor import JavaLintExtractor
from code_eval.extractors.java_security_extractor import JavaSecurityExtractor
from code_eval.resolvers.snippet_resolver import resolve_snippet
from code_eval.scanners.base import Scanner
from code_eval.schemas.issue import Issue, Severity
from code_eval.schemas.snippet import SeveritySummary, SnippetResult
from code_eval.snippet.scanners import get_snippet_scanners


# Severity ordering for sorting
_SEVERITY_ORDER = {
    Severity.CRITICAL: 0,
    Severity.HIGH: 1,
    Severity.MEDIUM: 2,
    Severity.LOW: 3,
    Severity.INFO: 4,
}

# Snippet scoring weights (no correctness since no tests)
_SNIPPET_WEIGHTS = {
    "quality": 0.40,
    "security": 0.35,
    "maintainability": 0.25,
}

# Severity-based deductions for snippet scoring
_SEVERITY_DEDUCTIONS = {
    Severity.CRITICAL: 0.30,
    Severity.HIGH: 0.15,
    Severity.MEDIUM: 0.05,
    Severity.LOW: 0.02,
    Severity.INFO: 0.0,
}


class SnippetRunner:
    """Run the snippet evaluation pipeline: resolve → scan → extract → score."""

    def __init__(self) -> None:
        self._extractors = {
            "ruff": RuffExtractor(),
            "bandit": BanditExtractor(),
            "radon": RadonExtractor(),
            "java-lint": JavaLintExtractor(),
            "java-security": JavaSecurityExtractor(),
            "java-complexity": JavaComplexityExtractor(),
        }

    def run(
        self,
        code: str | None = None,
        file: str | None = None,
        lang: str | None = None,
    ) -> SnippetResult:
        """Evaluate a snippet and return a compact SnippetResult."""
        start = time.time()

        with resolve_snippet(code, file, lang) as (target, language):
            scanners = get_snippet_scanners(language)

            # Run scanners directly
            raw_results = self._run_scanners(scanners, target.project_root)

            # Extract issues
            all_issues = self._extract_issues(raw_results)

            # Sort by severity and assign IDs
            all_issues.sort(key=lambda i: _SEVERITY_ORDER.get(i.severity, 99))
            for idx, issue in enumerate(all_issues, 1):
                issue.id = f"SNIPPET-{idx:03d}"

            # Compute severity summary
            severity_summary = self._compute_severity_summary(all_issues)

            # Compute simplified score
            score = self._compute_score(all_issues, raw_results)

            duration = time.time() - start
            source_name = Path(file).name if file else f"snippet.{language[:2]}"

            return SnippetResult(
                language=language,
                file=source_name,
                duration_seconds=round(duration, 2),
                score=score,
                issues_count=len(all_issues),
                issues=all_issues,
                severity_summary=severity_summary,
            )

    def _run_scanners(
        self, scanners: list[Scanner], project_root: Path
    ) -> dict[str, RawResult]:
        """Run each scanner via direct subprocess invocation."""
        results: dict[str, RawResult] = {}
        for scanner in scanners:
            try:
                result = scanner.run(project_root)
                results[scanner.name] = result
            except Exception as exc:
                results[scanner.name] = RawResult(
                    source=scanner.name,
                    data={"error": str(exc)},
                    exit_code=-1,
                )
        return results

    def _extract_issues(
        self, raw_results: dict[str, RawResult]
    ) -> list[Issue]:
        """Extract issues from all scanner results."""
        all_issues: list[Issue] = []
        for scanner_name, raw_result in raw_results.items():
            extractor = self._extractors.get(scanner_name)
            if extractor:
                try:
                    issues = extractor.extract(raw_result, None)
                    all_issues.extend(issues)
                except Exception:
                    pass  # Continue on extraction failure
        return all_issues

    @staticmethod
    def _compute_severity_summary(issues: list[Issue]) -> SeveritySummary:
        """Count issues per severity level."""
        counts = {s: 0 for s in Severity}
        for issue in issues:
            counts[issue.severity] = counts.get(issue.severity, 0) + 1
        return SeveritySummary(
            critical=counts[Severity.CRITICAL],
            high=counts[Severity.HIGH],
            medium=counts[Severity.MEDIUM],
            low=counts[Severity.LOW],
            info=counts[Severity.INFO],
        )

    @staticmethod
    def _compute_score(
        issues: list[Issue], raw_results: dict[str, RawResult]
    ) -> float:
        """Compute a single 0-100 score from quality, security, maintainability.

        Weights: quality=0.40, security=0.35, maintainability=0.25.
        No correctness dimension (no tests for snippets).
        """
        from code_eval.schemas.issue import IssueType

        # Quality: deduct per lint issue (all treated as in_diff for snippets)
        lint_count = sum(1 for i in issues if i.type == IssueType.LINT)
        quality_deduction = lint_count * 0.02
        quality = max(0.0, 1.0 - quality_deduction)

        # Security: severity-based deductions
        security_deduction = 0.0
        for issue in issues:
            if issue.type == IssueType.SECURITY:
                security_deduction += _SEVERITY_DEDUCTIONS.get(issue.severity, 0.0)
        security = max(0.0, 1.0 - security_deduction)

        # Maintainability: from complexity data
        maintainability = 0.8  # default when no complexity data
        complexity_result = raw_results.get("radon") or raw_results.get("java-complexity")
        if complexity_result and isinstance(complexity_result.data, dict):
            total_cc = 0
            num_functions = 0
            for _filename, functions in complexity_result.data.items():
                if isinstance(functions, list):
                    for func in functions:
                        cc = func.get("complexity", 0)
                        total_cc += cc
                        num_functions += 1
            if num_functions > 0:
                avg_cc = total_cc / num_functions
                if avg_cc <= 5:
                    maintainability = 1.0
                elif avg_cc <= 15:
                    maintainability = 1.0 - (avg_cc - 5) * 0.05
                elif avg_cc <= 25:
                    maintainability = 0.5 - (avg_cc - 15) * 0.05
                else:
                    maintainability = 0.0

        # Weighted overall score (0-100)
        overall = (
            quality * _SNIPPET_WEIGHTS["quality"]
            + security * _SNIPPET_WEIGHTS["security"]
            + maintainability * _SNIPPET_WEIGHTS["maintainability"]
        )
        return round(min(100.0, max(0.0, overall * 100)), 1)
