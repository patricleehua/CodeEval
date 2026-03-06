"""Core evaluation runner — orchestrates scanners, extractors, and scoring."""

from __future__ import annotations

import time
from pathlib import Path

from code_eval.adapters.java_adapter import JavaAdapter
from code_eval.adapters.python_adapter import PythonAdapter
from code_eval.config import Config
from code_eval.core.models import EvalTarget, RawResult
from code_eval.core.sandbox import SandboxRunner
from code_eval.extractors.java_complexity_extractor import JavaComplexityExtractor
from code_eval.extractors.java_lint_extractor import JavaLintExtractor
from code_eval.extractors.java_security_extractor import JavaSecurityExtractor
from code_eval.extractors.maven_test_extractor import MavenTestExtractor
from code_eval.extractors.pytest_extractor import PytestExtractor
from code_eval.extractors.ruff_extractor import RuffExtractor
from code_eval.extractors.bandit_extractor import BanditExtractor
from code_eval.extractors.radon_extractor import RadonExtractor
from code_eval.extractors.pip_audit_extractor import PipAuditExtractor
from code_eval.scanners.base import Scanner
from code_eval.schemas.evaluation import TargetResult
from code_eval.schemas.issue import Issue, Severity
from code_eval.schemas.metrics import Metrics
from code_eval.scoring.engine import ScoreEngine


# Severity ordering for sorting
_SEVERITY_ORDER = {
    Severity.CRITICAL: 0,
    Severity.HIGH: 1,
    Severity.MEDIUM: 2,
    Severity.LOW: 3,
    Severity.INFO: 4,
}


class EvaluationRunner:
    """Run the full evaluation pipeline for a single target."""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()
        self.score_engine = ScoreEngine(self.config)
        self._adapters = {
            "python": PythonAdapter(),
            "java": JavaAdapter(self.config),
        }
        self._extractors = {
            "pytest": PytestExtractor(),
            "ruff": RuffExtractor(),
            "bandit": BanditExtractor(),
            "radon": RadonExtractor(),
            "pip-audit": PipAuditExtractor(),
            "maven-test": MavenTestExtractor(),
            "java-lint": JavaLintExtractor(),
            "java-security": JavaSecurityExtractor(),
            "java-complexity": JavaComplexityExtractor(),
        }

    def run(self, target: EvalTarget) -> TargetResult:
        """Evaluate a single target and return its result."""
        start = time.time()

        try:
            return self._run_internal(target, start)
        except Exception as exc:
            duration = time.time() - start
            return TargetResult(
                target=str(target.project_root),
                language=target.language,
                duration_seconds=round(duration, 2),
                error=str(exc),
            )

    def _run_internal(self, target: EvalTarget, start: float) -> TargetResult:
        adapter = self._adapters.get(target.language)
        if adapter is None:
            raise ValueError(f"No adapter for language: {target.language}")

        # Build changed_lines map for diff-aware extraction
        changed_lines_map: dict[str, set[int]] | None = None
        has_diff_info = any(f.changed_lines is not None for f in target.files)
        if has_diff_info:
            changed_lines_map = {}
            for ft in target.files:
                if ft.changed_lines is not None:
                    changed_lines_map[str(ft.path)] = ft.changed_lines

        # Run scanners (direct or sandbox)
        raw_results: dict[str, RawResult] = {}

        if self.config.is_sandbox_enabled(target.language):
            sandbox = SandboxRunner(self.config)
            raw_results = sandbox.run(target.project_root, adapter.get_sandbox_image())

        # If sandbox returned nothing (or sandbox disabled), run directly
        if not raw_results:
            scanners = adapter.get_scanners()
            raw_results = self._run_scanners_direct(scanners, target.project_root)

        # Extract issues from all scanner results
        all_issues: list[Issue] = []
        for scanner_name, raw_result in raw_results.items():
            extractor = self._extractors.get(scanner_name)
            if extractor:
                try:
                    issues = extractor.extract(raw_result, changed_lines_map)
                    all_issues.extend(issues)
                except Exception:
                    pass  # Continue on extraction failure

        # Sort by severity and assign sequential IDs
        all_issues.sort(key=lambda i: _SEVERITY_ORDER.get(i.severity, 99))
        for idx, issue in enumerate(all_issues, 1):
            issue.id = f"ISSUE-{idx:03d}"

        # Apply issue truncation
        truncated_count = 0
        max_issues = self.config.max_issues_per_target
        if len(all_issues) > max_issues:
            truncated_count = len(all_issues) - max_issues
            all_issues = all_issues[:max_issues]

        # Compute metrics
        metrics = self._compute_metrics(raw_results, all_issues, target)

        # Compute scores
        scores = self.score_engine.compute(metrics, all_issues)

        duration = time.time() - start
        return TargetResult(
            target=str(target.project_root),
            language=target.language,
            duration_seconds=round(duration, 2),
            scores=scores,
            metrics=metrics,
            issues=all_issues,
            truncated_issues_count=truncated_count,
        )

    def _run_scanners_direct(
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

    def _compute_metrics(
        self,
        raw_results: dict[str, RawResult],
        issues: list[Issue],
        target: EvalTarget,
    ) -> Metrics:
        """Aggregate raw counts from scanner results."""
        metrics = Metrics(files_evaluated=len(target.files))

        # Test metrics from pytest or maven-test
        pytest_result = raw_results.get("pytest")
        if pytest_result and isinstance(pytest_result.data, dict):
            summary = pytest_result.data.get("summary", {})
            if isinstance(summary, dict):
                metrics.tests_total = summary.get("total", 0)
                metrics.tests_passed = summary.get("passed", 0)
                metrics.tests_failed = summary.get("failed", 0)
                metrics.tests_error = summary.get("error", 0)
        maven_test_result = raw_results.get("maven-test")
        if maven_test_result and isinstance(maven_test_result.data, dict):
            metrics.tests_total = int(maven_test_result.data.get("tests_total", 0))
            metrics.tests_passed = int(maven_test_result.data.get("tests_passed", 0))
            metrics.tests_failed = int(maven_test_result.data.get("tests_failed", 0))
            metrics.tests_error = int(maven_test_result.data.get("tests_error", 0))

        # Lint metrics
        from code_eval.schemas.issue import IssueType
        metrics.lint_issues = sum(1 for i in issues if i.type == IssueType.LINT)
        metrics.lint_issues_in_diff = sum(
            1 for i in issues if i.type == IssueType.LINT and i.in_diff
        )

        # Security metrics
        metrics.security_issues = sum(1 for i in issues if i.type == IssueType.SECURITY)

        # Complexity metrics from radon or java-complexity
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
                metrics.avg_complexity = round(total_cc / num_functions, 2)

        return metrics
