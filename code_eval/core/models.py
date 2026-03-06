"""Core data models used by the evaluation pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from code_eval.config import Config


@dataclass
class FileTarget:
    """A single file to evaluate."""

    path: Path
    changed_lines: Optional[set[int]] = None
    is_test: bool = False
    is_new: bool = False


@dataclass
class EvalTarget:
    """An evaluation unit — a project root with a set of files."""

    project_root: Path
    files: list[FileTarget] = field(default_factory=list)
    language: str = "python"
    config: Config = field(default_factory=Config)


@dataclass
class RawResult:
    """Raw output from a single scanner invocation."""

    source: str
    data: Any = None  # parsed JSON or raw string
    exit_code: int = 0
    timed_out: bool = False
