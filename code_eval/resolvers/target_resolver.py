"""Target resolution — discover evaluation targets from directories, files, or git diff."""

from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

from code_eval.config import Config
from code_eval.core.models import EvalTarget, FileTarget
from code_eval.resolvers.language_detector import detect_language

# Patterns that identify test files
TEST_PATTERNS = [
    "tests/**/*.py",
    "test_*.py",
    "*_test.py",
]

# Marker files used to locate a project root when given file paths
PROJECT_MARKERS = ["pyproject.toml", "setup.py", "requirements.txt", "setup.cfg", "Pipfile", "pom.xml"]


def _is_test_file(path: Path) -> bool:
    """Return True if *path* looks like a test file."""
    name = path.name
    parts = path.as_posix()
    if name.endswith(".java") and ("/src/test/" in parts or parts.startswith("src/test/")):
        return True
    if fnmatch.fnmatch(name, "test_*.py"):
        return True
    if fnmatch.fnmatch(name, "*_test.py"):
        return True
    # Any .py file under a tests/ directory
    if "/tests/" in parts or parts.startswith("tests/"):
        return True
    return False


def _find_project_root(file_path: Path) -> Path:
    """Walk upward from *file_path* to find a project root marker."""
    current = file_path.parent.resolve()
    while True:
        for marker in PROJECT_MARKERS:
            if (current / marker).exists():
                return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    # Fallback: use the file's parent directory
    print(
        f"WARNING: No project root marker found for {file_path}; "
        f"using {file_path.parent} as project root",
        file=sys.stderr,
    )
    return file_path.parent.resolve()


# ---------------------------------------------------------------------------
# Directory mode
# ---------------------------------------------------------------------------

def _resolve_directory(directory: Path, config: Config) -> EvalTarget | None:
    """Scan *directory* and return an EvalTarget for a supported language."""
    language = detect_language(directory)
    if language is None:
        print(f"WARNING: Unsupported language in {directory}, skipping", file=sys.stderr)
        return None
    if language == "java":
        source_files = sorted(directory.rglob("*.java"))
    else:
        source_files = sorted(directory.rglob("*.py"))
    if not source_files:
        return None

    files = [
        FileTarget(
            path=f.relative_to(directory),
            is_test=_is_test_file(f.relative_to(directory)),
        )
        for f in source_files
    ]

    return EvalTarget(
        project_root=directory.resolve(),
        files=files,
        language=language,
        config=config,
    )


# ---------------------------------------------------------------------------
# File mode
# ---------------------------------------------------------------------------

def _resolve_files(file_paths: list[Path], config: Config) -> list[EvalTarget]:
    """Group *file_paths* by project root and return EvalTargets."""
    # group files by their inferred project root
    groups: dict[Path, list[FileTarget]] = {}
    for fp in file_paths:
        fp = fp.resolve()
        root = _find_project_root(fp)
        ft = FileTarget(
            path=fp.relative_to(root),
            is_test=_is_test_file(fp.relative_to(root)),
        )
        groups.setdefault(root, []).append(ft)

    targets: list[EvalTarget] = []
    for root, files in groups.items():
        language = detect_language(root)
        if language is None:
            print(f"WARNING: Unsupported language for {root}, skipping", file=sys.stderr)
            continue
        targets.append(EvalTarget(project_root=root, files=files, language=language, config=config))
    return targets


# ---------------------------------------------------------------------------
# Git-diff mode
# ---------------------------------------------------------------------------

def _parse_changed_lines(diff_text: str) -> dict[str, set[int]]:
    """Parse unified diff output to extract per-file changed line numbers (in the new file)."""
    result: dict[str, set[int]] = {}
    current_file: str | None = None
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            result.setdefault(current_file, set())
        elif line.startswith("@@ ") and current_file is not None:
            m = hunk_re.match(line)
            if m:
                start = int(m.group(1))
                count = int(m.group(2)) if m.group(2) else 1
                # We'll track added line numbers as we walk the hunk
                result.setdefault(current_file, set())
                # reset hunk tracking
                _current_line = start
                _hunk_file = current_file
                # Store hunk start for the line-by-line walk below
                # (handled by the +/- line logic in the next iterations)
        elif current_file is not None and line.startswith("+") and not line.startswith("+++"):
            # This is an added line — but we need to know its line number
            pass  # handled below with a stateful approach

    # Re-parse with stateful hunk tracking for accurate line numbers
    result.clear()
    current_file = None
    current_new_line = 0

    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            result.setdefault(current_file, set())
        elif line.startswith("@@ ") and current_file is not None:
            m = hunk_re.match(line)
            if m:
                current_new_line = int(m.group(1))
        elif current_file is not None:
            if line.startswith("+") and not line.startswith("+++"):
                result[current_file].add(current_new_line)
                current_new_line += 1
            elif line.startswith("-") and not line.startswith("---"):
                # Deleted line — doesn't advance new-file line counter
                pass
            else:
                # Context line — advances new-file counter
                current_new_line += 1

    return result


def _resolve_git_diff(project_root: Path, base: str | None, config: Config) -> EvalTarget | None:
    """Use git to discover changed files and extract line-level changes."""
    # Check for .git
    if not (project_root / ".git").exists():
        print(f"ERROR: {project_root} is not a git repository", file=sys.stderr)
        return None

    # Discover changed files via git status
    try:
        status_out = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            capture_output=True, text=True, cwd=project_root, check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: git status failed: {exc}", file=sys.stderr)
        return None

    changed_files: set[str] = set()
    new_files: set[str] = set()
    for status_line in status_out.stdout.strip().splitlines():
        if not status_line.strip():
            continue
        status_code = status_line[:2].strip()
        file_path = status_line[3:].strip()
        if file_path.endswith(".py"):
            changed_files.add(file_path)
            if status_code in ("A", "??"):
                new_files.add(file_path)

    if not changed_files:
        print("No changed Python files found", file=sys.stderr)
        return None

    # Get diff for line-level changes
    diff_cmd = ["git", "diff"]
    if base:
        diff_cmd.append(base)
    diff_cmd.append("--unified=0")

    try:
        diff_out = subprocess.run(
            diff_cmd, capture_output=True, text=True, cwd=project_root, check=True,
        )
    except subprocess.CalledProcessError:
        diff_out = None

    changed_lines_map: dict[str, set[int]] = {}
    if diff_out and diff_out.stdout:
        changed_lines_map = _parse_changed_lines(diff_out.stdout)

    # Build FileTargets
    file_targets: list[FileTarget] = []
    for fp_str in sorted(changed_files):
        fp = Path(fp_str)
        is_new = fp_str in new_files

        if is_new:
            # For new files, all lines are "changed"
            full_path = project_root / fp
            if full_path.exists():
                line_count = len(full_path.read_text(encoding="utf-8", errors="replace").splitlines())
                cl = set(range(1, line_count + 1))
            else:
                cl = set()
        else:
            cl = changed_lines_map.get(fp_str, set())

        file_targets.append(FileTarget(
            path=fp,
            changed_lines=cl if cl else None,
            is_test=_is_test_file(fp),
            is_new=is_new,
        ))

    language = detect_language(project_root)
    if language is None:
        print(f"WARNING: Unsupported language for {project_root}", file=sys.stderr)
        return None

    return EvalTarget(
        project_root=project_root.resolve(),
        files=file_targets,
        language=language,
        config=config,
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def resolve_targets(
    targets: list[str] | None = None,
    git_diff: bool = False,
    base: str | None = None,
    config: Config | None = None,
) -> list[EvalTarget]:
    """Resolve evaluation targets from directories, file paths, or git diff.

    Returns a list of EvalTarget objects ready for evaluation.
    """
    cfg = config or Config()
    results: list[EvalTarget] = []

    if git_diff:
        cwd = Path.cwd()
        target = _resolve_git_diff(cwd, base, cfg)
        if target:
            results.append(target)
        return results

    if not targets:
        print("ERROR: No targets specified", file=sys.stderr)
        return results

    directories: list[Path] = []
    files: list[Path] = []

    for t in targets:
        p = Path(t)
        if not p.exists():
            print(f"ERROR: Target does not exist: {t}", file=sys.stderr)
            continue
        if p.is_dir():
            directories.append(p)
        elif p.is_file():
            files.append(p)
        else:
            print(f"WARNING: Ignoring target (not file or dir): {t}", file=sys.stderr)

    # Process directories
    for d in directories:
        et = _resolve_directory(d, cfg)
        if et:
            results.append(et)

    # Process files
    if files:
        results.extend(_resolve_files(files, cfg))

    return results
