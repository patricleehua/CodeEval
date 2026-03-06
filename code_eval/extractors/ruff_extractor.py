"""Ruff extractor — converts ruff JSON output into Issues."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.base import BaseExtractor
from code_eval.schemas.issue import Issue, IssueType, Severity

# Map ruff rule prefix → severity
_SEVERITY_MAP: dict[str, Severity] = {
    "F": Severity.HIGH,     # Pyflakes
    "E": Severity.MEDIUM,   # pycodestyle error
    "W": Severity.LOW,      # pycodestyle warning
    "I": Severity.LOW,      # isort
    "N": Severity.LOW,      # naming
}


def _rule_to_severity(code: str) -> Severity:
    """Map a ruff rule code (e.g. F401) to a Severity."""
    for prefix, sev in _SEVERITY_MAP.items():
        if code.startswith(prefix):
            return sev
    return Severity.MEDIUM  # default


class RuffExtractor(BaseExtractor):
    """Extract lint violations from ruff JSON output."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        data = raw_result.data
        if not isinstance(data, list):
            return issues

        for item in data:
            code = item.get("code", "")
            filename = item.get("filename", "unknown")
            location = item.get("location", {})
            line = location.get("row") if isinstance(location, dict) else None
            end_location = item.get("end_location", {})
            end_line = end_location.get("row") if isinstance(end_location, dict) else None
            column = location.get("column") if isinstance(location, dict) else None
            message = item.get("message", "")

            in_diff = self._tag_in_diff(filename, line, changed_lines)

            issues.append(Issue(
                id="",
                type=IssueType.LINT,
                severity=_rule_to_severity(code),
                source="ruff",
                file=filename,
                line=line,
                end_line=end_line,
                column=column,
                rule=code,
                message=message,
                in_diff=in_diff,
            ))

        return issues
