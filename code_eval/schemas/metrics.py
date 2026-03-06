"""Raw evaluation metrics aggregated from scanner results."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Metrics(BaseModel):
    """Aggregated raw counts from all scanners."""

    tests_total: int = Field(0, description="Total number of tests discovered")
    tests_passed: int = Field(0, description="Number of tests that passed")
    tests_failed: int = Field(0, description="Number of tests that failed")
    tests_error: int = Field(0, description="Number of tests with errors (collection/runtime)")
    lint_issues: int = Field(0, description="Total lint issues found")
    lint_issues_in_diff: int = Field(0, description="Lint issues within the AI's diff")
    security_issues: int = Field(0, description="Total security issues found")
    avg_complexity: float = Field(0.0, description="Average cyclomatic complexity across functions")
    files_evaluated: int = Field(0, description="Number of files processed")
