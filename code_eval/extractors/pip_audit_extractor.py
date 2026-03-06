"""Pip-audit extractor — converts pip-audit JSON into Issues."""

from __future__ import annotations

from code_eval.core.models import RawResult
from code_eval.extractors.base import BaseExtractor
from code_eval.schemas.issue import Issue, IssueType, Severity


class PipAuditExtractor(BaseExtractor):
    """Extract dependency vulnerabilities from pip-audit output."""

    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        issues: list[Issue] = []
        data = raw_result.data

        # pip-audit JSON can be a list of dicts or {"dependencies": [...]}
        deps: list = []
        if isinstance(data, list):
            deps = data
        elif isinstance(data, dict):
            deps = data.get("dependencies", [])

        for dep in deps:
            vulns = dep.get("vulns", [])
            if not vulns:
                continue

            pkg_name = dep.get("name", "unknown")
            pkg_version = dep.get("version", "unknown")

            for vuln in vulns:
                vuln_id = vuln.get("id", "")
                fix_versions = vuln.get("fix_versions", [])
                description = vuln.get("description", "")

                message = (
                    f"{pkg_name}=={pkg_version} has vulnerability {vuln_id}"
                )
                if fix_versions:
                    message += f" (fix: {', '.join(fix_versions)})"
                if description:
                    message = f"{message}: {description}"

                issues.append(Issue(
                    id="",
                    type=IssueType.DEPENDENCY,
                    severity=Severity.HIGH,  # default per spec
                    source="pip-audit",
                    file="pyproject.toml",  # or requirements.txt
                    rule=vuln_id,
                    message=message[:200],
                    in_diff=True,  # dependency issues always counted
                ))

        return issues
