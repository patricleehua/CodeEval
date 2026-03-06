"""Abstract LanguageAdapter base class."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from code_eval.scanners.base import Scanner


class LanguageAdapter(ABC):
    """Contract that every language-specific adapter must implement."""

    @abstractmethod
    def detect(self, project_root: Path) -> bool:
        """Return True if *project_root* is a project of this language."""

    @abstractmethod
    def get_scanners(self) -> list[Scanner]:
        """Return the ordered list of scanners for this language."""

    @abstractmethod
    def get_test_runner(self) -> Scanner:
        """Return the scanner used for running tests."""

    @abstractmethod
    def get_sandbox_image(self) -> str:
        """Return the Docker image name for sandboxed execution."""

    @abstractmethod
    def get_install_command(self) -> str:
        """Return the shell command to install project dependencies."""
