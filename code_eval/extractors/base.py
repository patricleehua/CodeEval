"""Base extractor with shared diff-tagging helper."""

from __future__ import annotations

from abc import ABC, abstractmethod

from code_eval.core.models import RawResult
from code_eval.schemas.issue import Issue


class BaseExtractor(ABC):
    """Abstract extractor that all tool-specific extractors extend."""

    @abstractmethod
    def extract(
        self,
        raw_result: RawResult,
        changed_lines: dict[str, set[int]] | None = None,
    ) -> list[Issue]:
        """Convert raw scanner output into a list of Issues."""

    @staticmethod
    def _tag_in_diff(
        file: str,
        line: int | None,
        changed_lines: dict[str, set[int]] | None,
    ) -> bool:
        """Return True if the issue's line falls within changed lines.

        Rules:
        - If changed_lines is None (non-git-diff mode) → True
        - If issue has no line number → True (always counted)
        - Otherwise check membership
        """
        if changed_lines is None:
            return True
        if line is None:
            return True
        file_lines = changed_lines.get(file)
        if file_lines is None:
            return False
        return line in file_lines
