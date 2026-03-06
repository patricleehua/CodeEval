"""Snippet resolver — wraps inline code or file into a temp directory EvalTarget."""

from __future__ import annotations

import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from code_eval.config import Config
from code_eval.core.models import EvalTarget, FileTarget

# Supported language → file extension mapping
_LANG_EXTENSIONS: dict[str, str] = {
    "python": ".py",
    "java": ".java",
}

# File extension → language mapping (reverse)
_EXT_TO_LANG: dict[str, str] = {v: k for k, v in _LANG_EXTENSIONS.items()}

SUPPORTED_LANGUAGES = set(_LANG_EXTENSIONS.keys())


def _resolve_language(lang: str | None, file_path: str | None) -> str:
    """Resolve snippet language from --lang flag or file extension.

    Priority: --lang explicit flag → file extension inference → error.
    """
    if lang:
        lang_lower = lang.lower()
        if lang_lower not in SUPPORTED_LANGUAGES:
            print(f"Unsupported language: {lang}", file=sys.stderr)
            sys.exit(1)
        return lang_lower

    if file_path:
        ext = Path(file_path).suffix.lower()
        detected = _EXT_TO_LANG.get(ext)
        if detected:
            return detected

    print(
        "Cannot determine language. Use --lang to specify.",
        file=sys.stderr,
    )
    sys.exit(1)


def _read_code(code: str | None, file_path: str | None) -> str:
    """Read snippet code from -c argument or --file path."""
    if code is not None and file_path is not None:
        print(
            "Error: -c and --file are mutually exclusive. Provide only one.",
            file=sys.stderr,
        )
        sys.exit(2)

    if code is None and file_path is None:
        print(
            "Error: Either -c or --file is required.",
            file=sys.stderr,
        )
        sys.exit(2)

    if code is not None:
        return code

    # file_path is not None at this point
    assert file_path is not None
    fp = Path(file_path)
    if not fp.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    return fp.read_text(encoding="utf-8")


@contextmanager
def resolve_snippet(
    code: str | None,
    file_path: str | None,
    lang: str | None,
) -> Generator[tuple[EvalTarget, str], None, None]:
    """Resolve a code snippet into a temporary EvalTarget.

    Yields (eval_target, resolved_language) and cleans up temp dir on exit.

    Usage::

        with resolve_snippet(code=..., file_path=..., lang=...) as (target, language):
            # use target for scanning
    """
    # Validate and read
    snippet_code = _read_code(code, file_path)
    language = _resolve_language(lang, file_path)

    ext = _LANG_EXTENSIONS[language]
    source_name = Path(file_path).name if file_path else f"snippet{ext}"

    with tempfile.TemporaryDirectory(prefix="code_eval_snippet_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        snippet_file = tmp_path / source_name
        snippet_file.write_text(snippet_code, encoding="utf-8")

        file_target = FileTarget(path=snippet_file)
        eval_target = EvalTarget(
            project_root=tmp_path,
            files=[file_target],
            language=language,
            config=Config.__new__(Config),  # empty config, no .env loading
        )
        # Manually set minimal config defaults without loading .env
        eval_target.config.sandbox_enabled = False
        eval_target.config.max_issues_per_target = 50

        yield eval_target, language
