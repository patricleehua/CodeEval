"""Full evaluation report schema (the evaluation.json structure)."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from .issue import Issue
from .metrics import Metrics


class ScoreDimension(BaseModel):
    """A single scoring dimension result."""

    value: float = Field(..., ge=0.0, le=1.0, description="Score between 0.0 and 1.0")
    weight: float = Field(..., description="Weight used for overall computation")
    detail: str = Field("", description="Human-readable explanation, e.g. '17/20 tests passed'")


class Scores(BaseModel):
    """All scoring dimensions plus the weighted overall."""

    correctness: ScoreDimension
    quality: ScoreDimension
    security: ScoreDimension
    maintainability: ScoreDimension
    overall: float = Field(..., ge=0.0, le=1.0, description="Weighted sum of dimensions")


class TargetResult(BaseModel):
    """Result for a single evaluation target."""

    target: str = Field(..., description="Target path")
    language: str = Field(..., description="Detected language")
    duration_seconds: float = Field(0.0, description="Evaluation wall-clock time")
    scores: Optional[Scores] = None
    metrics: Metrics = Field(default_factory=Metrics)
    issues: list[Issue] = Field(default_factory=list)
    error: Optional[str] = Field(None, description="Error message if evaluation failed")
    truncated_issues_count: int = Field(0, description="Issues omitted due to MAX_ISSUES_PER_TARGET")


class EvalSummary(BaseModel):
    """Aggregate statistics across all targets."""

    avg_overall_score: float = Field(0.0)
    total_issues: int = Field(0)
    critical_issues: int = Field(0)
    targets_passed: int = Field(0, description="Targets with overall >= 0.6")
    targets_failed: int = Field(0, description="Targets with overall < 0.6 or errors")


class EvaluationReport(BaseModel):
    """Top-level evaluation.json schema."""

    meta: dict = Field(default_factory=lambda: {
        "timestamp": datetime.utcnow().isoformat(),
        "pipeline_version": "0.1.0",
        "total_targets": 0,
        "total_duration_seconds": 0.0,
    })
    results: list[TargetResult] = Field(default_factory=list)
    summary: EvalSummary = Field(default_factory=EvalSummary)
