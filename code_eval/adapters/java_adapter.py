"""Java language adapter."""

from __future__ import annotations

from pathlib import Path

from code_eval.adapters.base import LanguageAdapter
from code_eval.config import Config
from code_eval.scanners.base import Scanner
from code_eval.scanners.java_complexity_scanner import JavaComplexityScanner
from code_eval.scanners.java_lint_scanner import JavaLintScanner
from code_eval.scanners.java_security_scanner import JavaSecurityScanner
from code_eval.scanners.maven_build_scanner import MavenBuildScanner


class JavaAdapter(LanguageAdapter):
    """Adapter for Java/Maven projects."""

    def __init__(self, config: Config) -> None:
        self.config = config

    def detect(self, project_root: Path) -> bool:
        """Return True if a pom.xml exists in the project root."""
        return (project_root / "pom.xml").is_file()

    def get_scanners(self) -> list[Scanner]:
        return [
            MavenBuildScanner(self.config),
            JavaLintScanner(),
            JavaSecurityScanner(),
            JavaComplexityScanner(),
        ]

    def get_test_runner(self) -> Scanner:
        return MavenBuildScanner(self.config)

    def get_sandbox_image(self) -> str:
        return "code-eval-java:latest"

    def get_install_command(self) -> str:
        return "mvn dependency:resolve"
