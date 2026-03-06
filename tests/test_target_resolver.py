"""Unit tests for the target resolver."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from code_eval.config import Config
from code_eval.resolvers.target_resolver import (
    _is_test_file,
    _parse_changed_lines,
    resolve_targets,
)


class TestIsTestFile:
    def test_test_prefix(self):
        assert _is_test_file(Path("test_utils.py")) is True

    def test_test_suffix(self):
        assert _is_test_file(Path("utils_test.py")) is True

    def test_tests_directory(self):
        assert _is_test_file(Path("tests/test_auth.py")) is True

    def test_regular_file(self):
        assert _is_test_file(Path("src/auth.py")) is False


class TestParseChangedLines:
    def test_single_hunk(self):
        diff = textwrap.dedent("""\
            diff --git a/src/auth.py b/src/auth.py
            --- a/src/auth.py
            +++ b/src/auth.py
            @@ -10,0 +11,3 @@
            +line1
            +line2
            +line3
        """)
        result = _parse_changed_lines(diff)
        assert result["src/auth.py"] == {11, 12, 13}

    def test_multiple_hunks(self):
        diff = textwrap.dedent("""\
            diff --git a/src/auth.py b/src/auth.py
            --- a/src/auth.py
            +++ b/src/auth.py
            @@ -5,1 +5,1 @@
            +new_line
            @@ -20,0 +20,2 @@
            +added1
            +added2
        """)
        result = _parse_changed_lines(diff)
        assert 5 in result["src/auth.py"]
        assert 20 in result["src/auth.py"]
        assert 21 in result["src/auth.py"]

    def test_empty_diff(self):
        result = _parse_changed_lines("")
        assert result == {}


class TestResolveTargetsDirectory:
    def test_python_project(self, tmp_path: Path):
        # Create a minimal Python project
        (tmp_path / "pyproject.toml").write_text("[project]\nname='test'\n")
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "main.py").write_text("print('hello')\n")
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "test_main.py").write_text("def test_main(): pass\n")

        targets = resolve_targets(targets=[str(tmp_path)], config=Config())
        assert len(targets) == 1
        assert targets[0].language == "python"
        # Should find both files
        file_names = {str(f.path) for f in targets[0].files}
        assert any("main.py" in n for n in file_names)

    def test_nonexistent_directory(self, tmp_path: Path):
        targets = resolve_targets(targets=[str(tmp_path / "nonexistent")], config=Config())
        assert len(targets) == 0

    def test_unsupported_language(self, tmp_path: Path):
        # Directory with files but no Python markers
        (tmp_path / "main.rs").write_text("fn main() {}\n")
        targets = resolve_targets(targets=[str(tmp_path)], config=Config())
        assert len(targets) == 0


class TestResolveTargetsFile:
    def test_single_file(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text("[project]\nname='test'\n")
        src_file = tmp_path / "src" / "auth.py"
        src_file.parent.mkdir()
        src_file.write_text("def login(): pass\n")

        targets = resolve_targets(targets=[str(src_file)], config=Config())
        assert len(targets) == 1
        assert targets[0].files[0].path == Path("src/auth.py")

    def test_grouped_by_project(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text("[project]\nname='test'\n")
        (tmp_path / "a.py").write_text("x=1\n")
        (tmp_path / "b.py").write_text("y=2\n")

        targets = resolve_targets(
            targets=[str(tmp_path / "a.py"), str(tmp_path / "b.py")],
            config=Config(),
        )
        assert len(targets) == 1
        assert len(targets[0].files) == 2


class TestResolveTargetsNoInput:
    def test_no_targets(self):
        targets = resolve_targets(targets=None, config=Config())
        assert targets == []
