"""Bandit extractor — converts bandit JSON output into Issues."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.base import BaseExtractor
from code_eval.schemas.issue import Issue, IssueType, Severity

# Map bandit severity → Issue severity
_SEVERITY_MAP: dict[str, Severity] = {
    "HIGH": Severity.CRITICAL,
    "MEDIUM": Severity.HIGH,
    "LOW": Severity.MEDIUM,
}


class BanditExtractor(BaseExtractor):
    """Extract security findings from bandit JSON output."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        data = raw_result.data
        if not isinstance(data, dict):
            return issues

        results = data.get("results", [])
        for item in results:
            severity_str = item.get("issue_severity", "LOW").upper()
            severity = _SEVERITY_MAP.get(severity_str, Severity.MEDIUM)
            filename = item.get("filename", "unknown")
            line = item.get("line_number")
            line_range = item.get("line_range", [])
            end_line = line_range[-1] if line_range else None

            in_diff = self._tag_in_diff(filename, line, changed_lines)

            issues.append(Issue(
                id="",
                type=IssueType.SECURITY,
                severity=severity,
                source="bandit",
                file=filename,
                line=line,
                end_line=end_line,
                rule=item.get("test_id", ""),
                message=item.get("issue_text", "")[:200],
                in_diff=in_diff,
                evidence=item.get("code", "")[:200] if item.get("code") else None,
            ))

        return issues
