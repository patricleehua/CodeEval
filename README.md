# AI Eval

Automated evaluation pipeline for AI-generated code. Supports Python and Java (Maven), runs deterministic analysis tools, compresses raw output into structured issues, and produces multi-dimensional scores.

## Features

- **Three input modes**: directory, file path, git-diff
- **Two language adapters**: Python + Java (Maven)
- **Nine scanners**:
  - Python: pytest, ruff, bandit, radon, pip-audit
  - Java: maven-test, java-lint, java-security, java-complexity
- **Multi-dimensional scoring**: correctness (0.40), quality (0.25), security (0.20), maintainability (0.15)
- **Two-layer diff awareness**: file-level + line-level tracking (`in_diff` tagging)
- **Configurable Docker sandbox**: optional container isolation with resource limits
- **Batch evaluation**: concurrent target processing with progress reporting
- **Structured output**: `evaluation.json` with metrics, issues, scores, and summary

## Installation

```bash
pip install -e .
```

## Usage

### Directory mode

Evaluate a project directory (language auto-detected by markers such as `pyproject.toml` or `pom.xml`):

```bash
code-eval --targets ./my_project
```

### File mode

Evaluate specific files:

```bash
code-eval --targets ./src/auth.py ./src/api.py
```

For Java, file mode also works (project root resolved via `pom.xml`):

```bash
code-eval --targets ./my-java-project/src/main/java/com/example/App.java
```

### Git diff mode

Evaluate only files changed since `main`:

```bash
code-eval --git-diff --base main
```

### Multiple targets

```bash
code-eval --targets ./project_a ./project_b
```

### Save output to file

```bash
code-eval --targets ./my_project --output evaluation.json
```

### Generate markdown summary

```bash
code-eval --targets ./my_project --output evaluation.json --summary summary.md
```

### Custom configuration

```bash
code-eval --targets ./my_project --config .env.production
```

## Configuration

Create a `.env` file (see `.env.example`) to customize behavior:

```env
# Sandbox
SANDBOX_ENABLED=false              # Global toggle (default: false)
SANDBOX_PYTHON_ENABLED=true        # Per-language override
SANDBOX_JAVA_ENABLED=              # Per-language override for Java
SANDBOX_MEMORY_LIMIT=512m          # Docker memory limit
SANDBOX_CPU_LIMIT=1                # Docker CPU limit
SANDBOX_TIMEOUT=300                # Total timeout in seconds
SANDBOX_NETWORK=none               # Docker network mode

# Concurrency
MAX_CONCURRENT=4                   # Max parallel evaluations

# Issue limits
MAX_ISSUES_PER_TARGET=50           # Max issues per target in report

# Scoring weights (auto-normalized if they don't sum to 1.0)
SCORE_WEIGHT_CORRECTNESS=0.40
SCORE_WEIGHT_QUALITY=0.25
SCORE_WEIGHT_SECURITY=0.20
SCORE_WEIGHT_MAINTAINABILITY=0.15

# Java / Maven
JAVA_MVN_PATH=                     # Optional mvn path (fallback: PATH lookup)
JAVA_MVN_SETTINGS=                 # Optional settings.xml
JAVA_MVN_TIMEOUT=300               # Maven timeout in seconds
JAVA_MVN_SKIP_TESTS=false          # Run compile instead of test
JAVA_MVN_THREADS=                  # Optional -T value (e.g. 2C)
```

### Sandbox resolution order

For each language: **per-language override** → **global toggle** → **default (false)**

Example: `SANDBOX_ENABLED=false` + `SANDBOX_PYTHON_ENABLED=true` → Python runs in sandbox, others run directly.

## Output Format

The `evaluation.json` output contains:

```json
{
  "meta": {
    "timestamp": "2025-01-01T00:00:00Z",
    "pipeline_version": "0.1.0",
    "total_targets": 1,
    "total_duration_seconds": 5.2
  },
  "results": [
    {
      "target": "/path/to/project",
      "language": "python",
      "duration_seconds": 5.2,
      "scores": {
        "correctness": { "value": 0.85, "weight": 0.40, "detail": "17/20 tests passed" },
        "quality": { "value": 0.96, "weight": 0.25, "detail": "2 lint issues in diff" },
        "security": { "value": 1.0, "weight": 0.20, "detail": "No security issues" },
        "maintainability": { "value": 0.9, "weight": 0.15, "detail": "Average complexity: 6.2" },
        "overall": 0.91
      },
      "metrics": {
        "tests_total": 20,
        "tests_passed": 17,
        "tests_failed": 3,
        "lint_issues": 2,
        "security_issues": 0,
        "avg_complexity": 6.2,
        "files_evaluated": 8
      },
      "issues": [ ... ]
    }
  ],
  "summary": {
    "avg_overall_score": 0.91,
    "total_issues": 5,
    "critical_issues": 0,
    "targets_passed": 1,
    "targets_failed": 0
  }
}
```

## Scoring Dimensions

| Dimension | Default Weight | Source | Scoring Logic |
|-----------|---------------|--------|---------------|
| Correctness | 0.40 | pytest / maven-test | `tests_passed / tests_total`; no tests → 0.5; compilation failed → 0.0 |
| Quality | 0.25 | ruff / java-lint | `-0.02` per in-diff lint issue; `-0.002` per out-of-diff |
| Security | 0.20 | bandit / java-security | Deductions: critical `-0.30`, high `-0.15`, medium `-0.05`, low `-0.02` |
| Maintainability | 0.15 | radon / java-complexity | CC≤5 → 1.0; CC 5-15 → 1.0-0.5; CC 15-25 → 0.5-0.0 |

## Docker Sandbox

To build the evaluation Docker image:

```bash
docker build -f docker/Dockerfile.python -t code-eval-python .
```

Enable sandbox in `.env`:

```env
SANDBOX_ENABLED=true
```

## Project Structure

```
code_eval/
├── __init__.py
├── cli.py              # Click CLI entry point
├── config.py           # Configuration from .env
├── adapters/           # Language adapter interface + Python/Java implementations
├── core/               # Runner, scheduler, sandbox, models
├── extractors/         # Issue extractors (Python + Java)
├── reporting/          # JSON & markdown report generation
├── resolvers/          # Target resolution & language detection
├── scanners/           # Scanner interface + Python/Java scanner implementations
└── schemas/            # Pydantic data models (Issue, Metrics, EvaluationReport)
```

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v
```
