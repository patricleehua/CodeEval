# sample 使用说明

本目录提供可直接用于 `code-eval` 的测试样例：

- `sample-explain-python`：Python 故障/安全/复杂度综合样例
- `sample-explain-springboot`：Spring Boot Java 样例（包含测试）
- `sample-explain-java-maven`：轻量 Maven 夹具（`java_ok` / `java_skip` / `java_bad_compile` / `java_lint_security`）

## 1) Python 样例

```bash
uv run code-eval --targets sample/sample-explain-python --output sample/sample-explain-python/evaluation.new.json
```

输出效果（示例）：

```text
[1/1] Evaluating: sample/sample-explain-python
Completed in X.XXs
Report saved to sample/sample-explain-python/evaluation.new.json
```

`evaluation.new.json` 关键结果（示例）：

```json
{
  "language": "python",
  "scores": {
    "correctness": { "value": 0.83 },
    "quality": { "value": 0.9 },
    "security": { "value": 0.0 },
    "maintainability": { "value": 1.0 }
  }
}
```

## 2) Spring Boot 样例

```bash
uv run code-eval --targets sample/sample-explain-springboot --output sample/sample-explain-springboot/evaluation.new.json
```

输出效果（示例）：

```text
[1/1] Evaluating: sample/sample-explain-springboot
Completed in X.XXs
Report saved to sample/sample-explain-springboot/evaluation.new.json
```

`evaluation.new.json` 关键结果（示例）：

```json
{
  "language": "java",
  "metrics": {
    "tests_total": 52,
    "tests_passed": 43
  }
}
```

## 3) Maven 轻量夹具（推荐用于快速回归）

这些夹具体积小，适合验证 `maven-test` 行为。

### 3.1 通过场景（java_ok）

```bash
JAVA_MVN_PATH=./tmp/fake_mvn.sh \
uv run code-eval --targets sample/sample-explain-java-maven/java_ok \
  --output sample/sample-explain-java-maven/java_ok/evaluation.new.json
```

输出效果（示例）：

```text
[1/1] Evaluating: sample/sample-explain-java-maven/java_ok
Completed in X.XXs
Report saved to sample/sample-explain-java-maven/java_ok/evaluation.new.json
```

### 3.2 编译失败场景（java_bad_compile）

```bash
JAVA_MVN_PATH=./tmp/fake_mvn.sh \
uv run code-eval --targets sample/sample-explain-java-maven/java_bad_compile \
  --output sample/sample-explain-java-maven/java_bad_compile/evaluation.new.json
```

输出效果（示例）：

```text
[1/1] Evaluating: sample/sample-explain-java-maven/java_bad_compile
Completed in X.XXs
Report saved to sample/sample-explain-java-maven/java_bad_compile/evaluation.new.json
```

`evaluation.new.json` 中可看到类似编译失败问题（示例）：

```json
{
  "issues": [
    {
      "source": "maven-test",
      "rule": "COMPILATION_FAILED",
      "severity": "critical"
    }
  ]
}
```