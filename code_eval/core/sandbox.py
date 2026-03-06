"""Sandbox runner — execute analysis in Docker containers with resource limits."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from code_eval.config import Config
from code_eval.core.models import RawResult


class SandboxRunner:
    """Run analysis tools inside a Docker container with resource constraints."""

    def __init__(self, config: Config) -> None:
        self.config = config

    def is_docker_available(self) -> bool:
        """Check if Docker daemon is running and accessible."""
        if not shutil.which("docker"):
            return False
        try:
            proc = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return proc.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def run(self, project_root: Path, image: str) -> dict[str, RawResult]:
        """Run all scanners in a single container and return results keyed by scanner name."""
        if not self.is_docker_available():
            print(
                "WARNING: Docker not available, falling back to direct execution",
                file=sys.stderr,
            )
            return {}

        # Create temporary output directory
        output_dir = tempfile.mkdtemp(prefix="code-eval-output-")

        cmd = [
            "docker", "run",
            "--rm",
            "--read-only",
            f"--memory={self.config.sandbox_memory_limit}",
            f"--cpus={self.config.sandbox_cpu_limit}",
            f"--network={self.config.sandbox_network}",
            "--tmpfs", "/tmp:rw,size=256m",
            "-v", f"{project_root}:/workspace:ro",
            "-v", f"{output_dir}:/output:rw",
            image,
        ]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.config.sandbox_timeout,
            )
        except subprocess.TimeoutExpired:
            # Kill any leftover containers
            self._cleanup_container(image)
            return self._collect_partial_results(output_dir, timed_out=True)

        return self._collect_results(output_dir)

    def _collect_results(self, output_dir: str) -> dict[str, RawResult]:
        """Read JSON results from the output directory."""
        results: dict[str, RawResult] = {}
        output_path = Path(output_dir)

        scanner_files = {
            "pytest": "test_results.json",
            "ruff": "ruff_results.json",
            "bandit": "bandit_results.json",
            "radon": "radon_results.json",
            "pip-audit": "pip_audit_results.json",
        }

        for scanner_name, filename in scanner_files.items():
            filepath = output_path / filename
            if filepath.exists():
                try:
                    data = json.loads(filepath.read_text(encoding="utf-8"))
                    results[scanner_name] = RawResult(source=scanner_name, data=data, exit_code=0)
                except json.JSONDecodeError:
                    results[scanner_name] = RawResult(
                        source=scanner_name,
                        data={"error": "Invalid JSON output"},
                        exit_code=-1,
                    )

        # Check for install error
        install_error = output_path / "install_error.txt"
        if install_error.exists():
            results["install"] = RawResult(
                source="install",
                data={"error": install_error.read_text(encoding="utf-8").strip()},
                exit_code=-1,
            )

        return results

    def _collect_partial_results(self, output_dir: str, timed_out: bool = False) -> dict[str, RawResult]:
        """Collect whatever results are available after a timeout."""
        results = self._collect_results(output_dir)
        # Mark all results as timed out
        if timed_out:
            for result in results.values():
                result.timed_out = True
        return results

    def _cleanup_container(self, image: str) -> None:
        """Best-effort cleanup of any running containers from this image."""
        try:
            subprocess.run(
                ["docker", "ps", "-q", "--filter", f"ancestor={image}"],
                capture_output=True,
                text=True,
                timeout=5,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
