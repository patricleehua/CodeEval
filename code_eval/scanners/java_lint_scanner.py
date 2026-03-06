"""Simple pure-Python linter for Java files."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class JavaLintScanner(Scanner):
    """Lints Java files using regex and basic parsing."""

    @property
    def name(self) -> str:
        return "java-lint"

    def get_command(self) -> list[str]:
        return ["python", "-m", "code_eval.scanners.java_lint_scanner"]

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        findings: list[dict[str, Any]] = []

        if files is None:
            # Discover files
            files = [
                p for p in project_root.rglob("*.java")
                if "target" not in p.parts  # skip target/ directory
            ]

        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8")
                lines = content.splitlines()
                rel_path = file_path.relative_to(project_root).as_posix()

                self._check_long_lines(lines, rel_path, findings)
                self._check_long_methods(content, lines, rel_path, findings)
                self._check_missing_javadoc(lines, rel_path, findings)
                self._check_bare_catch(content, rel_path, findings)
                self._check_magic_numbers(lines, rel_path, findings)

            except Exception:
                # Silently skip unreadable files
                pass

        return RawResult(source=self.name, data={"findings": findings}, exit_code=0)

    def _check_long_lines(self, lines: list[str], rel_path: str, findings: list[dict[str, Any]]) -> None:
        for i, line in enumerate(lines):
            if len(line) > 120:
                findings.append({
                    "rule": "LONG_LINE",
                    "file": rel_path,
                    "line": i + 1,
                    "message": f"Line exceeds 120 characters ({len(line)})",
                    "severity": "LOW",
                })

    def _check_long_methods(self, content: str, lines: list[str], rel_path: str, findings: list[dict[str, Any]]) -> None:
        # Simple brace-depth tracking
        # We'll use a rudimentary approach: track brace depth per line.
        # This can be tricked by strings and comments, but is acceptable for a simple scanner.
        brace_depth = 0
        method_start_line = -1
        
        # Strip comments and strings for accurate brace counting
        clean_content = re.sub(r'//.*', '', content)
        clean_content = re.sub(r'/\*.*?\*/', '', clean_content, flags=re.DOTALL)
        clean_content = re.sub(r'"(?:[^"\\]|\\.)*"', '""', clean_content)
        clean_content = re.sub(r"'(?:[^'\\]|\\.)*'", "''", clean_content)
        
        clean_lines = clean_content.splitlines()
        
        for i, line in enumerate(clean_lines):
            for char in line:
                if char == '{':
                    brace_depth += 1
                    if brace_depth == 2:  # Assuming class is depth 1
                        method_start_line = i + 1
                elif char == '}':
                    if brace_depth == 2 and method_start_line != -1:
                        method_length = (i + 1) - method_start_line
                        if method_length > 50:
                            findings.append({
                                "rule": "LONG_METHOD",
                                "file": rel_path,
                                "line": method_start_line,
                                "message": f"Method body is over 50 lines ({method_length} lines)",
                                "severity": "MEDIUM",
                            })
                        method_start_line = -1
                    brace_depth = max(0, brace_depth - 1)

    def _check_missing_javadoc(self, lines: list[str], rel_path: str, findings: list[dict[str, Any]]) -> None:
        # Detect public class/method/field without preceding /**
        # We'll look at lines with 'public ' and check the preceding lines.
        public_decl_re = re.compile(r'^\s*public\s+(class|interface|enum|record|[\w<>[\]]+\s+\w+\s*\(|[\w<>[\]]+\s+\w+\s*(?:=|;))')
        
        for i, line in enumerate(lines):
            if public_decl_re.search(line):
                # Look back up to 5 lines for a comment or annotation
                has_javadoc = False
                for j in range(i - 1, max(-1, i - 6), -1):
                    prev = lines[j].strip()
                    if prev.endswith("*/") or prev.startswith("/**") or prev.startswith("*") or prev.startswith("//"):
                        has_javadoc = True
                        break
                    if prev.startswith("@"):
                        continue # Skip annotations
                    if prev == "":
                        continue
                    break # Hit a non-comment, non-annotation line
                
                if not has_javadoc:
                    findings.append({
                        "rule": "MISSING_JAVADOC",
                        "file": rel_path,
                        "line": i + 1,
                        "message": "Public declaration missing Javadoc block",
                        "severity": "LOW",
                    })

    def _check_bare_catch(self, content: str, rel_path: str, findings: list[dict[str, Any]]) -> None:
        # Find catch(Exception/Throwable) that are empty or only contain comments
        matches = re.finditer(r'catch\s*\(\s*(Exception|Throwable)\s+\w+\s*\)\s*\{\s*\}', content)
        for match in matches:
            line_num = content[:match.start()].count('\n') + 1
            findings.append({
                "rule": "BARE_CATCH",
                "file": rel_path,
                "line": line_num,
                "message": f"Empty or bare catch block for {match.group(1)}",
                "severity": "HIGH",
            })

    def _check_magic_numbers(self, lines: list[str], rel_path: str, findings: list[dict[str, Any]]) -> None:
        number_re = re.compile(r'\b(?<![-a-zA-Z_])(\d+(?:\.\d+)?)(?![a-zA-Z_])\b')
        allowed_numbers = {"0", "1", "-1", "0.0", "1.0"}
        
        for i, line in enumerate(lines):
            if "static " in line and "final " in line:
                continue # Skip constants
            if "enum " in line:
                continue
            
            # Simple string removal to avoid matches in strings
            clean_line = re.sub(r'".*?"', '""', line)
            
            for match in number_re.finditer(clean_line):
                num = match.group(1)
                if num not in allowed_numbers:
                    findings.append({
                        "rule": "MAGIC_NUMBER",
                        "file": rel_path,
                        "line": i + 1,
                        "message": f"Magic number '{num}' found outside constant declaration",
                        "severity": "MEDIUM",
                    })

if __name__ == "__main__":
    pass
