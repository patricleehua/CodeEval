"""Compact result schema for snippet evaluation."""

from __future__ import annotations

from pydantic import BaseModel, Field

from code_eval.schemas.issue import Issue


class SeveritySummary(BaseModel):
    """Counts of issues per severity level."""

    critical: int = Field(0, description="Number of critical severity issues")
    high: int = Field(0, description="Number of high severity issues")
    medium: int = Field(0, description="Number of medium severity issues")
    low: int = Field(0, description="Number of low severity issues")
    info: int = Field(0, description="Number of info severity issues")


class SnippetResult(BaseModel):
    """Compact evaluation result for a code snippet."""

    language: str = Field(..., description="Detected/specified language")
    file: str = Field(..., description="Source filename (temp or original)")
    duration_seconds: float = Field(..., description="Total evaluation time")
    score: float = Field(..., description="Overall quality score 0-100")
    issues_count: int = Field(..., description="Total number of issues found")
    issues: list[Issue] = Field(default_factory=list, description="All extracted issues")
    severity_summary: SeveritySummary = Field(
        default_factory=SeveritySummary,
        description="Issue counts grouped by severity",
    )
