"""Radon extractor — converts radon complexity JSON into Issues."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.base import BaseExtractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class RadonExtractor(BaseExtractor):
    """Extract complexity issues for functions with CC > 10."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        data = raw_result.data
        if not isinstance(data, dict):
            return issues

        # radon cc -j output: {"file.py": [{"name": "func", "complexity": 15, ...}, ...]}
        for filename, functions in data.items():
            if not isinstance(functions, list):
                continue
            for func in functions:
                cc = func.get("complexity", 0)
                if cc <= 10:
                    continue  # acceptable complexity

                if cc > 20:
                    severity = Severity.CRITICAL
                else:
                    severity = Severity.HIGH

                lineno = func.get("lineno")
                endline = func.get("endline")
                func_name = func.get("name", "unknown")

                in_diff = self._tag_in_diff(filename, lineno, changed_lines)

                issues.append(Issue(
                    id="",
                    type=IssueType.COMPLEXITY,
                    severity=severity,
                    source="radon",
                    file=filename,
                    line=lineno,
                    end_line=endline,
                    message=f"Function '{func_name}' has cyclomatic complexity of {cc}",
                    in_diff=in_diff,
                ))

        return issues
