"""Unit tests for batch scheduler — mock runner, verify concurrency and isolation."""

from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from code_eval.config import Config
from code_eval.core.models import EvalTarget
from code_eval.core.scheduler import BatchScheduler
from code_eval.schemas.evaluation import TargetResult


def _make_target(name: str = "project_a") -> EvalTarget:
    return EvalTarget(
        project_root=Path(f"/tmp/{name}"),
        files=[],
        language="python",
        config=Config(),
    )


class TestBatchScheduler:
    def test_empty_targets(self):
        scheduler = BatchScheduler()
        results = scheduler.run_sync([])
        assert results == []

    @patch("code_eval.core.scheduler.EvaluationRunner")
    def test_single_target(self, MockRunner):
        mock_instance = MagicMock()
        mock_instance.run.return_value = TargetResult(
            target="/tmp/project_a",
            language="python",
            duration_seconds=1.0,
        )
        MockRunner.return_value = mock_instance

        scheduler = BatchScheduler()
        targets = [_make_target("project_a")]
        results = scheduler.run_sync(targets)

        assert len(results) == 1
        assert results[0].target == "/tmp/project_a"

    @patch("code_eval.core.scheduler.EvaluationRunner")
    def test_multiple_targets(self, MockRunner):
        mock_instance = MagicMock()

        def mock_run(target):
            return TargetResult(
                target=str(target.project_root),
                language="python",
                duration_seconds=0.5,
            )

        mock_instance.run.side_effect = mock_run
        MockRunner.return_value = mock_instance

        scheduler = BatchScheduler()
        targets = [_make_target(f"project_{i}") for i in range(5)]
        results = scheduler.run_sync(targets)

        assert len(results) == 5

    @patch("code_eval.core.scheduler.EvaluationRunner")
    def test_target_isolation_on_error(self, MockRunner):
        """One target crashing should not affect others."""
        mock_instance = MagicMock()
        call_count = 0

        def mock_run(target):
            nonlocal call_count
            call_count += 1
            if "project_1" in str(target.project_root):
                raise RuntimeError("Simulated crash")
            return TargetResult(
                target=str(target.project_root),
                language="python",
                duration_seconds=0.5,
            )

        mock_instance.run.side_effect = mock_run
        MockRunner.return_value = mock_instance

        scheduler = BatchScheduler()
        targets = [_make_target(f"project_{i}") for i in range(3)]
        results = scheduler.run_sync(targets)

        # All 3 should have results (one with error via runner's exception handling)
        assert len(results) == 3
