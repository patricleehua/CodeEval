---
name: code-eval
description: using code-eval tools to evaluate AI-generated code
license: MIT
metadata:
  version: "0.1.1"
---

# Code Eval Tool Guide

Automated evaluation pipeline for AI-generated code. Supports Python and Java (Maven), runs deterministic analysis tools, compresses raw output into structured issues, and produces multi-dimensional scores.

## Installation

```bash
pip install code-eval
```
Or use `uv run code-eval` if working directly in the project directory.

## Capabilities

The tool provides two main evaluation paths depending on the context:

1. **`snippet` mode**: Fast static analysis for single files or inline code blocks.
2. **`eval` mode**: Full project evaluation including tests, dependencies, and complex metrics.

---

## 1. Snippet Mode (code-eval snippet)

Use this mode for quick code reviews, evaluating single functions/classes, or checking files without a full project structure (no `pyproject.toml` or `pom.xml` required).

**Important Characteristics:**
- Runs **static-analysis only**. Test runners (pytest, maven-test) and dependency auditors are skipped.
- Supported languages: Python, Java.
- Output: A compact JSON result with a 0-100 score and issue list.

### Usage Examples

**Inline code evaluation:**
```bash
code-eval snippet -c "import os; os.system('rm -rf /')" --lang python
```

**Single file evaluation:**
```bash
code-eval snippet --file ./utils.py
```
*(Language is auto-detected from extension if not provided. Override with `--lang python` or `--lang java`)*

**With output file:**
```bash
code-eval snippet --file ./utils.py --output result.json
```

---

## 2. Full Evaluation Mode (code-eval eval)

Use this mode to evaluate entire projects, multiple directories, or diffs against a base branch. It runs all configured scanners (linting, testing, security, complexity).

**Important Characteristics:**
- Requires standard project structures containing tests to accurately score "correctness".
- Scoring Dimensions: Correctness (0.40), Quality (0.25), Security (0.20), Maintainability (0.15).

### Usage Examples

**Directory evaluation:**
```bash
code-eval eval --targets ./my_project
```

**Multiple specific files/directories:**
```bash
code-eval eval --targets ./src/auth.py ./src/api.py
```

**Git diff evaluation:**
```bash
code-eval eval --git-diff --base main
```

**Generate reports (JSON and Markdown):**
```bash
code-eval eval --targets ./project --output evaluation.json --summary summary.md
```

---

## How to Analyze the Output

### Snippet Output
When analyzing `SnippetResult` output, look for:
- `score` (0-100): Lower than 80 indicates significant issues.
- `severity_summary`: Quickly identifies if there are `critical` or `high` severity issues.
- `issues`: Read the list of issues for line-by-line actionable feedback.

### Eval Output (`evaluation.json`)
The full evaluation report contains metrics and aggregated scores.
- Check `summary.targets_failed`.
- Read `results[].scores` for dimensional breakdowns.
- The `issues` list contains exact line numbers and severity levels for any fixes you need to make.

---

## Sandbox Configuration

Code execution (tests) can be isolated via Docker. This is controlled via a `.env` file or environment variables:
- `SANDBOX_ENABLED=true`
- `SANDBOX_PYTHON_ENABLED=true`
- `SANDBOX_JAVA_ENABLED=true`

If you are evaluating potentially unsafe or AI-generated project tests, ensure the sandbox is enabled in `.env`.

---

## Guidelines for the AI Agent

When the user asks you to "evaluate the code" or "review this code":

1. **Decide the Mode:** 
   - If it's a single copied/pasted block of text, write it to a temp file and use `code-eval snippet`.
   - If it's a full project repository with tests, use `code-eval eval`.
2. **Execute:** Run the command and capture the JSON output.
3. **Parse & Present:** Do NOT just print the raw JSON to the user.
   - Summarize the **Score**.
   - List the **Issues** clearly with their severity and file/line references.
   - Propose or automatically apply code fixes for any issues detected by `code-eval`.
