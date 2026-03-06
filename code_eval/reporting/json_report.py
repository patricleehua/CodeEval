"""JSON report builder — aggregates TargetResults into an EvaluationReport."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

from code_eval.schemas.evaluation import (
    EvalSummary,
    EvaluationReport,
    TargetResult,
)
from code_eval.schemas.issue import Severity


def build_report(results: list[TargetResult], total_duration: float) -> EvaluationReport:
    """Build a complete EvaluationReport from individual target results."""
    successful = [r for r in results if r.error is None and r.scores is not None]
    failed_or_errored = [r for r in results if r.error is not None or r.scores is None]

    # Compute summary
    avg_score = 0.0
    if successful:
        avg_score = round(
            sum(r.scores.overall for r in successful) / len(successful), 2
        )

    total_issues = sum(len(r.issues) for r in results)
    critical_issues = sum(
        1 for r in results for i in r.issues if i.severity == Severity.CRITICAL
    )

    passed = sum(
        1 for r in successful if r.scores and r.scores.overall >= 0.6
    )
    failed = len(results) - passed

    summary = EvalSummary(
        avg_overall_score=avg_score,
        total_issues=total_issues,
        critical_issues=critical_issues,
        targets_passed=passed,
        targets_failed=failed,
    )

    meta = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pipeline_version": "0.1.0",
        "total_targets": len(results),
        "total_duration_seconds": round(total_duration, 2),
    }

    return EvaluationReport(
        meta=meta,
        results=results,
        summary=summary,
    )


def write_report(report: EvaluationReport, output_path: str | None = None) -> None:
    """Serialize the report to JSON and write to stdout or a file."""
    json_str = report.model_dump_json(indent=2)

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
            f.write("\n")
    else:
        sys.stdout.write(json_str)
        sys.stdout.write("\n")
