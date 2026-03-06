"""Unified Issue schema for all extractors."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class IssueType(str, Enum):
    TEST_FAILURE = "test_failure"
    LINT = "lint"
    SECURITY = "security"
    COMPLEXITY = "complexity"
    DEPENDENCY = "dependency"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Issue(BaseModel):
    """A single issue extracted from a tool's output."""

    id: str = Field(..., description="Unique identifier, e.g. ISSUE-001")
    type: IssueType
    severity: Severity
    source: str = Field(..., description="Tool that produced the issue, e.g. pytest, ruff")
    file: str = Field(..., description="Relative file path")
    line: Optional[int] = Field(None, description="1-based line number")
    end_line: Optional[int] = Field(None, description="End line for ranges")
    column: Optional[int] = Field(None, description="Column number")
    rule: Optional[str] = Field(None, description="Tool-specific rule identifier")
    message: str = Field(..., description="Human-readable description")
    in_diff: bool = Field(True, description="Whether the issue line falls within the AI's changed lines")
    evidence: Optional[str] = Field(None, description="Truncated raw context, max 200 chars")
