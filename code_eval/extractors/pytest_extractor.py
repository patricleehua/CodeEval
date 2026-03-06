"""Pytest extractor — converts pytest JSON report into Issues."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.base import BaseExtractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class PytestExtractor(BaseExtractor):
    """Extract test failures/errors from pytest JSON report."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        data = raw_result.data
        if not isinstance(data, dict):
            return issues

        # Handle collection errors
        collectors = data.get("collectors", [])
        for collector in collectors:
            if collector.get("result") == "error":
                longrepr = collector.get("longrepr", "Collection error")
                issues.append(Issue(
                    id="",  # assigned later
                    type=IssueType.TEST_FAILURE,
                    severity=Severity.CRITICAL,
                    source="pytest",
                    file=collector.get("nodeid", "unknown"),
                    message=str(longrepr)[:200],
                    in_diff=True,
                ))

        # Handle test failures/errors
        tests = data.get("tests", [])
        for test in tests:
            outcome = test.get("outcome", "")
            if outcome in ("passed",):
                continue

            nodeid = test.get("nodeid", "unknown")
            # Extract file path from nodeid (format: path/to/file.py::TestClass::test_method)
            file_path = nodeid.split("::")[0] if "::" in nodeid else nodeid

            longrepr = ""
            call_info = test.get("call", {})
            if isinstance(call_info, dict):
                longrepr = call_info.get("longrepr", "")

            # Try to get line number
            lineno = test.get("lineno")

            severity = Severity.CRITICAL if outcome in ("failed", "error") else Severity.HIGH

            in_diff = self._tag_in_diff(file_path, lineno, changed_lines)

            issues.append(Issue(
                id="",
                type=IssueType.TEST_FAILURE,
                severity=severity,
                source="pytest",
                file=file_path,
                line=lineno,
                message=str(longrepr)[:200] if longrepr else f"Test {outcome}: {nodeid}",
                in_diff=in_diff,
                evidence=str(longrepr)[:200] if longrepr else None,
            ))

        return issues
