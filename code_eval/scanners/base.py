"""Abstract Scanner and Extractor base classes."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from code_eval.core.models import RawResult
from code_eval.schemas.issue import Issue


class Scanner(ABC):
    """A single analysis tool (e.g. pytest, ruff)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique scanner identifier."""

    @abstractmethod
    def run(self, project_root: Path, files: list[Path] | None = None) -> RawResult:
        """Execute the scan directly on the host and return raw results."""

    @abstractmethod
    def get_command(self) -> list[str]:
        """Return the command list for sandbox (Docker) execution."""


class Extractor(ABC):
    """Converts raw scanner output into unified Issue objects."""

    @abstractmethod
    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        """Extract structured issues from *raw_result*."""
