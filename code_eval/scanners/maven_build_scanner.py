"""Maven build and test execution scanner."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from code_eval.config import Config
from code_eval.core.models import RawResult
from code_eval.scanners.base import Scanner


class MavenBuildScanner(Scanner):
    """Executes Maven compile or test goals."""

    def __init__(self, config: Config) -> None:
        self.config = config

    @property
    def name(self) -> str:
        return "maven-test"

    def get_command(self) -> list[str]:
        """Return the command list for sandbox execution."""
        return self._build_cmd()

    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        """Run Maven synchronously."""
        pom_path = project_root / "pom.xml"
        if not pom_path.is_file():
            return RawResult(
                source=self.name,
                exit_code=-1,
                data={"error": "pom.xml not found"},
            )

        cmd = self._build_cmd(project_root)

        # Handle executable resolution for subprocess
        exe = cmd[0]
        if not os.path.isfile(exe):
            resolved = shutil.which(exe)
            if not resolved:
                # specifically for Windows fallback to mvn.cmd
                if os.name == "nt" and exe == "mvn":
                    resolved = shutil.which("mvn.cmd")
                if not resolved:
                    return RawResult(
                        source=self.name,
                        exit_code=-1,
                        data={"error": "Maven executable not found"},
                    )
            cmd[0] = resolved  # type: ignore

        try:
            result = subprocess.run(
                cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=self.config.java_mvn_timeout,
            )
            return RawResult(
                source=self.name,
                exit_code=result.returncode,
                data={
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "project_root": str(project_root),
                    "build_failed": result.returncode != 0,
                    "skip_tests": self.config.java_mvn_skip_tests,
                },
            )
        except FileNotFoundError:
            return RawResult(
                source=self.name,
                exit_code=-1,
                data={"error": "Maven executable not found"},
            )
        except subprocess.TimeoutExpired:
            return RawResult(source=self.name, timed_out=True, exit_code=-1)

    def _build_cmd(self, project_root: Path | None = None) -> list[str]:
        # Resolve command
        mvn_exec = self.config.java_mvn_path or "mvn"

        cmd = [mvn_exec]

        if self.config.java_mvn_settings:
            cmd.extend(["-s", self.config.java_mvn_settings])

        if self.config.java_mvn_threads:
            cmd.extend(["-T", self.config.java_mvn_threads])

        pom_arg = str((project_root / "pom.xml")) if project_root else "pom.xml"
        cmd.extend(["-B", "-f", pom_arg])  # batch mode + explicit pom path

        # Determine goal
        if self.config.java_mvn_skip_tests:
            cmd.append("compile")
        else:
            cmd.append("test")

        return cmd
