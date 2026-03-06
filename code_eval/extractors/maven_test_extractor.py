"""Extractor for Maven Surefire test XML reports."""

from __future__ import annotations

import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.scanners.base import Extractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class MavenTestExtractor(Extractor):
    """Parses Surefire XML output from Maven test runs."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        if not raw_result.data or "project_root" not in raw_result.data:
            return issues

        skip_tests = bool(raw_result.data.get("skip_tests", False))
        project_root = Path(raw_result.data["project_root"])
        reports = list(project_root.rglob("**/target/surefire-reports/TEST-*.xml"))

        # Build failed and no reports means compilation failure
        if raw_result.data.get("build_failed", False) and not reports:
            # Emit compilation failure issue
            stderr = raw_result.data.get("stderr", "")
            issues.append(
                Issue(
                    id=self._hash_id("COMPILATION_FAILED", "build"),
                    type=IssueType.TEST_FAILURE,
                    severity=Severity.CRITICAL,
                    source="maven-test",
                    file="pom.xml",
                    rule="COMPILATION_FAILED",
                    message="Maven build failed to compile or run",
                    evidence=stderr[:200] if stderr else None,
                    in_diff=True,
                )
            )

        # Skip-tests mode: compilation-only run should not contribute test metrics.
        if skip_tests and not raw_result.data.get("build_failed", False):
            raw_result.data["tests_total"] = 0
            raw_result.data["tests_failed"] = 0
            raw_result.data["tests_error"] = 0
            raw_result.data["tests_passed"] = 0
            return issues

        total_tests = 0
        total_failures = 0
        total_errors = 0

        for report_path in reports:
            try:
                tree = ET.parse(report_path)
                root = tree.getroot()

                testsuites = [root] if root.tag == "testsuite" else root.findall(".//testsuite")

                for suite in testsuites:
                    total_tests += int(suite.get("tests", "0"))
                    total_failures += int(suite.get("failures", "0"))
                    total_errors += int(suite.get("errors", "0"))

                    for testcase in suite.findall("testcase"):
                        classname = testcase.get("classname", "")
                        name = testcase.get("name", "")

                        failure = testcase.find("failure")
                        error = testcase.find("error")

                        if failure is not None or error is not None:
                            node = failure if failure is not None else error
                            msg = node.get("message") or "Test failed"
                            rel_file = classname.replace(".", "/") + ".java"

                            issues.append(
                                Issue(
                                    id=self._hash_id(classname, name, "TEST_FAILED"),
                                    type=IssueType.TEST_FAILURE,
                                    severity=Severity.HIGH,
                                    source="maven-test",
                                    file=rel_file,
                                    rule="TEST_FAILED",
                                    message=f"{classname}.{name} failed: {msg}",
                                    evidence=(node.text[:200] if node.text else None),
                                    in_diff=True,
                                )
                            )

            except (ET.ParseError, FileNotFoundError):
                continue

        # Update raw_result.data with aggregates
        raw_result.data["tests_total"] = total_tests
        raw_result.data["tests_failed"] = total_failures
        raw_result.data["tests_error"] = total_errors
        raw_result.data["tests_passed"] = total_tests - total_failures - total_errors

        return issues

    def _hash_id(self, *parts: str) -> str:
        s = "|".join(parts)
        return "MVN-" + hashlib.md5(s.encode()).hexdigest()[:8]
