# sample-explain-java-maven

Java/Maven test fixtures moved from `tmp/`.

Scenarios:
- `java_ok`: compile + tests pass
- `java_skip`: compile-only style sample
- `java_bad_compile`: intentional compilation failure
- `java_lint_security`: code for lint/security checks

Notes:
- These are lightweight evaluation fixtures, separate from `sample-explain-springboot`.
- Existing `evaluation.json` files are historical outputs and may contain old absolute target paths.
