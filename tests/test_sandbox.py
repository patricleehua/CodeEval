"""Integration test for sandbox runner — skips if Docker unavailable."""

from __future__ import annotations

import pytest

from code_eval.config import Config
from code_eval.core.sandbox import SandboxRunner


@pytest.fixture
def runner():
    return SandboxRunner(Config())


class TestSandboxRunner:
    def test_docker_availability_check(self, runner: SandboxRunner):
        # Just verify the method runs without error
        result = runner.is_docker_available()
        assert isinstance(result, bool)

    @pytest.mark.skipif(
        not SandboxRunner(Config()).is_docker_available(),
        reason="Docker not available",
    )
    def test_sandbox_fallback_when_no_docker(self):
        """If Docker is not available, sandbox should return empty results."""
        from unittest.mock import patch

        runner = SandboxRunner(Config())
        with patch.object(runner, "is_docker_available", return_value=False):
            from pathlib import Path
            results = runner.run(Path("."), "code-eval-python:latest")
            assert results == {}
