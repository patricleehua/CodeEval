"""Extractor for Java complexity scanner findings."""

from __future__ import annotations

import hashlib

from code_eval.core.models import RawResult
from code_eval.scanners.base import Extractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class JavaComplexityExtractor(Extractor):
    """Converts complexity metrics into unified Issues."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []

        if not raw_result.data or not isinstance(raw_result.data, dict):
            return issues

        for file_path, methods in raw_result.data.items():
            for method in methods:
                cc = method.get("complexity", 1)
                
                if cc <= 15:
                    continue
                
                name = method.get("name", "unknown")
                line = method.get("line", 1)

                severity = Severity.HIGH if cc > 30 else Severity.MEDIUM
                
                in_diff = True
                if changed_lines and file_path in changed_lines:
                    in_diff = line in changed_lines[file_path]
                elif changed_lines:
                    in_diff = False

                issue_id = self._hash_id(file_path, name, str(cc))

                issues.append(
                    Issue(
                        id=issue_id,
                        type=IssueType.COMPLEXITY,
                        severity=severity,
                        source="java-complexity",
                        file=file_path,
                        line=line,
                        rule="HIGH_COMPLEXITY",
                        message=f"High cyclomatic complexity in method '{name}' (CC={cc})",
                        in_diff=in_diff,
                    )
                )

        return issues

    def _hash_id(self, *parts: str) -> str:
        s = "|".join(parts)
        return "JVC-" + hashlib.md5(s.encode()).hexdigest()[:8]
