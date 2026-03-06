"""Optional markdown summary generator."""

from __future__ import annotations

from code_eval.schemas.evaluation import EvaluationReport, TargetResult
from code_eval.schemas.issue import Severity


def generate_summary(report: EvaluationReport) -> str:
    """Generate a human-readable markdown summary from an EvaluationReport."""
    lines: list[str] = []

    lines.append("# Evaluation Summary")
    lines.append("")

    # Overall stats
    s = report.summary
    lines.append(f"**Overall Score:** {s.avg_overall_score:.2f}")
    lines.append(f"**Targets:** {s.targets_passed} passed, {s.targets_failed} failed")
    lines.append(f"**Total Issues:** {s.total_issues} ({s.critical_issues} critical)")
    lines.append(f"**Duration:** {report.meta.get('total_duration_seconds', 0):.1f}s")
    lines.append("")

    # Per-target results
    lines.append("## Per-Target Results")
    lines.append("")
    lines.append("| Target | Score | Status | Issues |")
    lines.append("|--------|-------|--------|--------|")

    for result in report.results:
        if result.scores:
            score = f"{result.scores.overall:.2f}"
            status = "✓ Pass" if result.scores.overall >= 0.6 else "✗ Fail"
        elif result.error:
            score = "N/A"
            status = f"✗ Error"
        else:
            score = "N/A"
            status = "?"
        issue_count = len(result.issues)
        target_name = result.target.split("/")[-1].split("\\")[-1]  # basename
        lines.append(f"| {target_name} | {score} | {status} | {issue_count} |")

    lines.append("")

    # Per-target dimension breakdown
    for result in report.results:
        if result.scores is None:
            continue
        target_name = result.target.split("/")[-1].split("\\")[-1]
        lines.append(f"### {target_name}")
        lines.append("")
        lines.append(f"- **Correctness:** {result.scores.correctness.value:.2f} — {result.scores.correctness.detail}")
        lines.append(f"- **Quality:** {result.scores.quality.value:.2f} — {result.scores.quality.detail}")
        lines.append(f"- **Security:** {result.scores.security.value:.2f} — {result.scores.security.detail}")
        lines.append(f"- **Maintainability:** {result.scores.maintainability.value:.2f} — {result.scores.maintainability.detail}")
        lines.append("")

    # Top critical issues
    critical_issues = [
        i for r in report.results for i in r.issues
        if i.severity == Severity.CRITICAL
    ]
    if critical_issues:
        lines.append("## Critical Issues")
        lines.append("")
        for issue in critical_issues[:10]:
            loc = f"{issue.file}"
            if issue.line:
                loc += f":{issue.line}"
            lines.append(f"- **[{issue.source}]** {loc} — {issue.message}")
        lines.append("")

    return "\n".join(lines)


def write_summary(report: EvaluationReport, output_path: str) -> None:
    """Write the markdown summary to a file."""
    md = generate_summary(report)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md)
