"""Simple pure-Python security scanner for Java files."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class JavaSecurityScanner(Scanner):
    """Scans Java files for common security anti-patterns."""

    @property
    def name(self) -> str:
        return "java-security"

    def get_command(self) -> list[str]:
        return ["python", "-m", "code_eval.scanners.java_security_scanner"]

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        findings: list[dict[str, Any]] = []

        if files is None:
            files = [
                p for p in project_root.rglob("*.java")
                if "target" not in p.parts
            ]

        # Pre-compile regexes
        pwd_re = re.compile(r'(?i)(password|passwd|secret|api_key)\s*=\s*["\'][^"\']+["\']')
        sql_re = re.compile(r'(?i)"\s*(SELECT|INSERT|UPDATE|DELETE).+?"\s*\+')
        exit_re = re.compile(r'System\.exit\(')
        crypto_re = re.compile(r'MessageDigest\.getInstance\s*\(\s*["\'](MD5|SHA-?1)["\']')
        trace_re = re.compile(r'\.printStackTrace\(')
        http_re = re.compile(r'http://(?![a-zA-Z0-9.\-]*localhost)')

        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8")
                lines = content.splitlines()
                rel_path = file_path.relative_to(project_root).as_posix()
                is_test = "src/test/" in rel_path or "src\\test\\" in rel_path

                for i, line in enumerate(lines):
                    # Remove trailing comments for regex
                    clean_line = re.sub(r'//.*', '', line)

                    if pwd_re.search(clean_line):
                        findings.append(self._finding("HARDCODED_PASSWORD", rel_path, i+1, "Hardcoded credential/secret assigned", "CRITICAL"))

                    if sql_re.search(clean_line):
                        findings.append(self._finding("SQL_INJECTION", rel_path, i+1, "String concatenation in SQL statement", "HIGH"))

                    if not is_test and exit_re.search(clean_line):
                        findings.append(self._finding("SYSTEM_EXIT", rel_path, i+1, "System.exit() used outside test files", "MEDIUM"))

                    if crypto_re.search(clean_line):
                        findings.append(self._finding("WEAK_CRYPTO", rel_path, i+1, "Weak cryptographic hash function used (MD5/SHA1)", "HIGH"))

                    if trace_re.search(clean_line):
                        findings.append(self._finding("PRINT_STACK_TRACE", rel_path, i+1, "Use of printStackTrace() instead of logger", "LOW"))

                    if http_re.search(clean_line):
                        findings.append(self._finding("HTTP_URL", rel_path, i+1, "Insecure HTTP URL used", "MEDIUM"))

            except Exception:
                pass

        return RawResult(source=self.name, data={"findings": findings}, exit_code=0)

    def _finding(self, rule: str, file: str, line: int, msg: str, severity: str) -> dict[str, Any]:
        return {
            "rule": rule,
            "file": file,
            "line": line,
            "message": msg,
            "severity": severity,
        }
