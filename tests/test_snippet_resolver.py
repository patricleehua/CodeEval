"""Unit tests for snippet_resolver."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from code_eval.resolvers.snippet_resolver import (
    SUPPORTED_LANGUAGES,
    _read_code,
    _resolve_language,
    resolve_snippet,
)


class TestResolveLanguage:
    """Tests for _resolve_language()."""

    def test_explicit_lang_python(self):
        assert _resolve_language("python", None) == "python"

    def test_explicit_lang_java(self):
        assert _resolve_language("java", None) == "java"

    def test_explicit_lang_case_insensitive(self):
        assert _resolve_language("Python", None) == "python"
        assert _resolve_language("JAVA", None) == "java"

    def test_infer_from_py_extension(self):
        assert _resolve_language(None, "test.py") == "python"

    def test_infer_from_java_extension(self):
        assert _resolve_language(None, "Main.java") == "java"

    def test_explicit_lang_overrides_extension(self):
        assert _resolve_language("python", "code.java") == "python"

    def test_unsupported_lang_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _resolve_language("rust", None)
        assert exc_info.value.code == 1

    def test_no_lang_no_file_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _resolve_language(None, None)
        assert exc_info.value.code == 1

    def test_unknown_extension_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _resolve_language(None, "code.txt")
        assert exc_info.value.code == 1


class TestReadCode:
    """Tests for _read_code()."""

    def test_inline_code(self):
        assert _read_code("print('hi')", None) == "print('hi')"

    def test_file_code(self, tmp_path):
        f = tmp_path / "test.py"
        f.write_text("x = 42", encoding="utf-8")
        assert _read_code(None, str(f)) == "x = 42"

    def test_both_provided_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _read_code("code", "file.py")
        assert exc_info.value.code == 2

    def test_neither_provided_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _read_code(None, None)
        assert exc_info.value.code == 2

    def test_file_not_found_exits(self):
        with pytest.raises(SystemExit) as exc_info:
            _read_code(None, "/nonexistent/path.py")
        assert exc_info.value.code == 1


class TestResolveSnippet:
    """Tests for resolve_snippet() context manager."""

    def test_inline_creates_temp_file(self):
        with resolve_snippet(code="x = 1", file_path=None, lang="python") as (target, lang):
            assert lang == "python"
            assert len(target.files) == 1
            assert target.files[0].path.suffix == ".py"
            assert target.files[0].path.read_text() == "x = 1"
            assert target.project_root.exists()
            temp_dir = target.project_root
        # Temp dir should be cleaned up
        assert not temp_dir.exists()

    def test_file_input_preserves_name(self, tmp_path):
        f = tmp_path / "my_script.py"
        f.write_text("y = 2", encoding="utf-8")
        with resolve_snippet(code=None, file_path=str(f), lang=None) as (target, lang):
            assert lang == "python"
            assert target.files[0].path.name == "my_script.py"

    def test_cleanup_on_error(self):
        temp_dir_path = None
        try:
            with resolve_snippet(code="z = 3", file_path=None, lang="python") as (target, lang):
                temp_dir_path = target.project_root
                raise ValueError("intentional error")
        except ValueError:
            pass
        assert temp_dir_path is not None
        assert not temp_dir_path.exists()

    def test_java_snippet(self):
        code = 'public class Foo { public void bar() {} }'
        with resolve_snippet(code=code, file_path=None, lang="java") as (target, lang):
            assert lang == "java"
            assert target.files[0].path.suffix == ".java"
            assert target.language == "java"
