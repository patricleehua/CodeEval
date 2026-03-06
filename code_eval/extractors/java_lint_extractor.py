"""Extractor for Java lint scanner findings."""

from __future__ import annotations

import hashlib

from code_eval.core.models import RawResult
from code_eval.scanners.base import Extractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class JavaLintExtractor(Extractor):
    """Converts JSON findings from JavaLintScanner into unified Issues."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []

        if not raw_result.data or "findings" not in raw_result.data:
            return issues

        for finding in raw_result.data["findings"]:
            rule = finding.get("rule", "UNKNOWN_LINT")
            file_path = finding.get("file", "")
            line = finding.get("line", 0)
            message = finding.get("message", "Lint finding")
            
            # Map severity or default to LOW
            raw_severity = finding.get("severity", "LOW").upper()
            try:
                severity = Severity[raw_severity]
            except KeyError:
                severity = Severity.LOW

            # Determine diff containment
            in_diff = True
            if changed_lines and file_path in changed_lines:
                in_diff = line in changed_lines[file_path]
            elif changed_lines:
                # Changes exist, but this file is not in them
                in_diff = False

            issue_id = self._hash_id(rule, file_path, str(line), message)

            issues.append(
                Issue(
                    id=issue_id,
                    type=IssueType.LINT,
                    severity=severity,
                    source="java-lint",
                    file=file_path,
                    line=line if line > 0 else None,
                    rule=rule,
                    message=message,
                    in_diff=in_diff,
                )
            )

        return issues

    def _hash_id(self, *parts: str) -> str:
        s = "|".join(parts)
        return "JVL-" + hashlib.md5(s.encode()).hexdigest()[:8]
