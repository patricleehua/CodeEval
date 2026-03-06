"""Batch scheduler — concurrent evaluation with semaphore throttling."""

from __future__ import annotations

import asyncio
import os
import sys
import time

from code_eval.config import Config
from code_eval.core.models import EvalTarget
from code_eval.core.runner import EvaluationRunner
from code_eval.schemas.evaluation import TargetResult


class BatchScheduler:
    """Schedule evaluation of multiple targets with concurrency control."""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()

    async def run(self, targets: list[EvalTarget]) -> list[TargetResult]:
        """Evaluate all targets concurrently and return results."""
        # Determine concurrency limit
        max_concurrent = self.config.max_concurrent
        cpu_count = os.cpu_count() or 4
        concurrency = min(cpu_count, len(targets), max_concurrent)
        if concurrency <= 1:
            return self._run_sequential(targets)
        semaphore = asyncio.Semaphore(concurrency)

        total = len(targets)
        completed = 0
        results: list[TargetResult] = []
        lock = asyncio.Lock()

        async def evaluate_target(target: EvalTarget, index: int) -> TargetResult:
            nonlocal completed
            async with semaphore:
                try:
                    runner = EvaluationRunner(self.config)
                    # Run the synchronous evaluation in a thread pool
                    loop = asyncio.get_event_loop()
                    result = await loop.run_in_executor(None, runner.run, target)
                except Exception as exc:
                    result = TargetResult(
                        target=str(target.project_root),
                        language=target.language,
                        duration_seconds=0.0,
                        error=str(exc),
                    )

                async with lock:
                    completed += 1
                    status = "✓" if result.error is None else "✗"
                    print(
                        f"[{completed}/{total}] {result.target} {status} "
                        f"({result.duration_seconds:.1f}s)",
                        file=sys.stderr,
                    )
                return result

        # Dispatch all tasks
        tasks = [evaluate_target(target, i) for i, target in enumerate(targets)]
        results = await asyncio.gather(*tasks)

        # Summary
        passed = sum(1 for r in results if r.error is None)
        failed = total - passed
        total_time = sum(r.duration_seconds for r in results)
        print(
            f"Completed: {passed} passed, {failed} failed, total time: {total_time:.1f}s",
            file=sys.stderr,
        )

        return list(results)

    def _run_sequential(self, targets: list[EvalTarget]) -> list[TargetResult]:
        """Run evaluations sequentially (used for single-target runs)."""
        total = len(targets)
        results: list[TargetResult] = []
        for idx, target in enumerate(targets, 1):
            try:
                runner = EvaluationRunner(self.config)
                result = runner.run(target)
            except Exception as exc:
                result = TargetResult(
                    target=str(target.project_root),
                    language=target.language,
                    duration_seconds=0.0,
                    error=str(exc),
                )
            status = "✓" if result.error is None else "✗"
            print(
                f"[{idx}/{total}] {result.target} {status} ({result.duration_seconds:.1f}s)",
                file=sys.stderr,
            )
            results.append(result)

        passed = sum(1 for r in results if r.error is None)
        failed = total - passed
        total_time = sum(r.duration_seconds for r in results)
        print(
            f"Completed: {passed} passed, {failed} failed, total time: {total_time:.1f}s",
            file=sys.stderr,
        )
        return results

    def run_sync(self, targets: list[EvalTarget]) -> list[TargetResult]:
        """Synchronous entry point for batch evaluation."""
        return asyncio.run(self.run(targets))
