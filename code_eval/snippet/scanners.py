"""Snippet-mode scanner selection — static-analysis only, no test runners."""

from __future__ import annotations

from code_eval.scanners.base import Scanner
from code_eval.scanners.ruff_scanner import RuffScanner
from code_eval.scanners.bandit_scanner import BanditScanner
from code_eval.scanners.radon_scanner import RadonScanner
from code_eval.scanners.java_lint_scanner import JavaLintScanner
from code_eval.scanners.java_security_scanner import JavaSecurityScanner
from code_eval.scanners.java_complexity_scanner import JavaComplexityScanner


def get_snippet_scanners(lang: str) -> list[Scanner]:
    """Return static-analysis-only scanners appropriate for *lang*.

    Snippet mode excludes test runners (pytest, maven) and dependency
    auditors (pip-audit) since snippets have no project structure.

    Raises ValueError for unsupported languages.
    """
    lang_lower = lang.lower()

    if lang_lower == "python":
        return [RuffScanner(), BanditScanner(), RadonScanner()]

    if lang_lower == "java":
        return [JavaLintScanner(), JavaSecurityScanner(), JavaComplexityScanner()]

    raise ValueError(f"Unsupported language for snippet evaluation: {lang}")
