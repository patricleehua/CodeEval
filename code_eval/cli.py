"""CLI entry point for code-eval — wires together the full pipeline."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import click

from code_eval.config import Config
from code_eval.core.scheduler import BatchScheduler
from code_eval.reporting.json_report import build_report, write_report
from code_eval.reporting.summary import write_summary
from code_eval.resolvers.target_resolver import resolve_targets


@click.command("eval")
@click.option(
    "--targets",
    multiple=True,
    help="One or more directory or file paths to evaluate.",
)
@click.option(
    "--git-diff",
    is_flag=True,
    default=False,
    help="Discover targets from git status/diff.",
)
@click.option(
    "--base",
    default=None,
    help="Base branch for git diff (e.g. main). Used with --git-diff.",
)
@click.option(
    "--output",
    default=None,
    help="Output file path for evaluation.json. Defaults to stdout.",
)
@click.option(
    "--summary",
    default=None,
    help="Output file path for optional markdown summary.",
)
@click.option(
    "--config",
    "config_path",
    default=None,
    help="Path to .env configuration file.",
)
def main(
    targets: tuple[str, ...],
    git_diff: bool,
    base: str | None,
    output: str | None,
    summary: str | None,
    config_path: str | None,
) -> None:
    """Evaluate AI-generated code and produce a structured evaluation report."""
    start = time.time()

    # Load config
    env_path = Path(config_path) if config_path else None
    config = Config(env_path=env_path)

    # Resolve targets
    target_list = list(targets) if targets else None
    eval_targets = resolve_targets(
        targets=target_list,
        git_diff=git_diff,
        base=base,
        config=config,
    )

    if not eval_targets:
        print("No evaluation targets found.", file=sys.stderr)
        sys.exit(1)

    print(
        f"Found {len(eval_targets)} evaluation target(s)",
        file=sys.stderr,
    )

    # Run batch evaluation
    scheduler = BatchScheduler(config)
    results = scheduler.run_sync(eval_targets)

    total_duration = time.time() - start

    # Build and write report
    report = build_report(results, total_duration)
    write_report(report, output)

    # Optionally write markdown summary
    if summary:
        write_summary(report, summary)
        print(f"Summary written to {summary}", file=sys.stderr)

    # Exit with non-zero if any target failed
    if report.summary.targets_failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
