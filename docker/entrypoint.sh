#!/bin/bash
set -e

# Copy workspace to writable tmpfs
cp -r /workspace /tmp/workspace
cd /tmp/workspace

# Install project dependencies (best-effort)
if [ -f pyproject.toml ] || [ -f setup.py ]; then
    pip install -e . 2>/output/install.log || echo "Install failed" > /output/install_error.txt
elif [ -f requirements.txt ]; then
    pip install -r requirements.txt 2>/output/install.log || echo "Install failed" > /output/install_error.txt
fi

# Run all scanners sequentially, capturing output to /output/

# 1. pytest
python -m pytest --json-report --json-report-file=/output/test_results.json -q 2>/dev/null || true

# 2. ruff
python -m ruff check --output-format json . > /output/ruff_results.json 2>/dev/null || true

# 3. bandit
python -m bandit -r . -f json > /output/bandit_results.json 2>/dev/null || true

# 4. radon
python -m radon cc . -j > /output/radon_results.json 2>/dev/null || true

# 5. pip-audit
python -m pip_audit --format json > /output/pip_audit_results.json 2>/dev/null || true

echo "Evaluation complete" > /output/status.txt
