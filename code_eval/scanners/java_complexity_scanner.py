"""Pure-Python cyclomatic complexity scanner for Java."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class JavaComplexityScanner(Scanner):
    """Calculates approximate cyclomatic complexity for Java methods."""

    @property
    def name(self) -> str:
        return "java-complexity"

    def get_command(self) -> list[str]:
        return ["python", "-m", "code_eval.scanners.java_complexity_scanner"]

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        data: dict[str, list[dict[str, Any]]] = {}

        if files is None:
            files = [
                p for p in project_root.rglob("*.java")
                if "target" not in p.parts
            ]

        # Basic method signature detection (this is highly heuristic)
        # Looks for return type, name, ( args ) {
        method_sig_pattern = re.compile(
            r'^\s*(?:public|protected|private|static|final|abstract|synchronized|native|strictfp| )\s*'
            r'[\w<>[\]]+\s+'          # return type
            r'(\w+)\s*'               # method name
            r'\([^)]*\)\s*'           # parameters
            r'(?:throws\s+[\w\s,]+)?' # throws clause
            r'\{'                     # opening brace
        )

        # Decision points for cyclomatic complexity
        cc_pattern = re.compile(r'\b(if|else\s+if|for|while|do|case|catch)\b|&&|\|\||\?')

        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8")
                
                # Strip comments and strings to avoid false positives
                clean_content = re.sub(r'//.*', '', content)
                clean_content = re.sub(r'/\*.*?\*/', '', clean_content, flags=re.DOTALL)
                clean_content = re.sub(r'"(?:[^"\\]|\\.)*"', '""', clean_content)
                clean_content = re.sub(r"'(?:[^'\\]|\\.)*'", "''", clean_content)
                
                lines = clean_content.splitlines()
                rel_path = file_path.relative_to(project_root).as_posix()

                methods = []

                in_method = False
                method_name = ""
                brace_depth = 0
                method_body = ""
                method_start_line = 0

                for i, line in enumerate(lines):
                    # We only check for method starts when we're likely in a class (depth 1)
                    # For simplicity, we just look for matches when depth >= 1, but we only
                    # track the outer-most method to avoid nested class issues.
                    
                    if not in_method:
                        match = method_sig_pattern.search(line)
                        if match:
                            in_method = True
                            method_name = match.group(1)
                            brace_depth = 1 # We matched the { in the signature
                            method_body = line[match.end():] + "\n"
                            method_start_line = i + 1
                            continue # Don't count the signature's brace twice

                    # Count braces
                    for char in line:
                        if char == '{':
                            brace_depth += 1
                        elif char == '}':
                            brace_depth = max(0, brace_depth - 1)
                            if in_method and brace_depth == 0:
                                # We hit the end of the method
                                in_method = False
                                
                                # Process method body for complexity
                                # CC = 1 + decision points
                                cc = 1 + len(cc_pattern.findall(method_body))
                                
                                methods.append({
                                    "name": method_name,
                                    "complexity": cc,
                                    "line": method_start_line,
                                })
                                method_body = ""
                    
                    if in_method:
                        method_body += line + "\n"

                if methods:
                    data[rel_path] = methods

            except Exception:
                pass

        return RawResult(source=self.name, data=data, exit_code=0)
